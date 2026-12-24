"""§5.5, §8.8: tự đo mức già của pin và fuel cell trước mỗi chuyến, rồi đặt mức gánh của pin và mức pin chừa lại, và đoán điện áp pin lúc hạ cánh.

Pin: dung lượng = điện lượng đã xả của chuyến trước / độ giảm SOC đọc từ điện áp nghỉ; điện trở = sụt áp / dòng của một xung khoảng 30 s, 1–2C, pack ở 20–30 °C (dùng trong V_du_kien, R_cho_phep).
Fuel cell: chạy tải cao dưới đất rồi đọc công suất net lớn nhất. Phải giữ tải ít nhất 1–2 phút: sau một bậc tải lớn, stack hở catốt 40 cell của [Gu24] cần 30–62 s
để điện áp ổn định, lúc đầu thấp hơn mức ổn định tới 22%; đọc sớm sẽ tưởng stack già hơn thực tế.
Sai số cảm biến dòng: Hall [ACS758] (−200…200 A), hoặc điện trở shunt 75 mV/200 A với [INA226].
Ngưỡng SOC 0,30 là mức lúc BẮT ĐẦU hạ cánh. [Ku18] đặt mức này để đủ hai lần bay lại cho máy bay hạ cánh đường băng; với hạ cánh thẳng đứng, điện áp mới là thứ quyết định (nc4 có thêm trường hợp phải hạ lần hai).
"""
from dataclasses import dataclass
import numpy as np
from .atmosphere import isa
from .battery import BatteryPack, v_oc_cell
from .ems import RATE_FRAC, VTOL
from .fuelcell import FuelCellStack


@dataclass(frozen=True)
class CamBien:
    """Biên sai số, lấy phân bố đều trong ± biên."""
    lech_I: float            # A, lệch điểm 0 của dòng pin
    he_so_I: float           # tương đối, sai hệ số đo dòng pin
    P_fc: float              # tương đối, sai số đo công suất FC cộng lệch do thời tiết khác điểm chuẩn
    V_ocv: float = 0.010     # V/cell, sai số của SOC suy từ điện áp nghỉ (đường OCV đổi theo tuổi, nghỉ chưa đủ), 🔵 0,005–0,020


CAM_BIEN = {
    # [ACS758] X200B: 10 mV/A; lệch điểm 0 ±25 mV khi lạnh hoặc trôi theo tuổi; sai số tổng điển hình 1,2%.
    # P_fc: bản ±50 A sai điển hình 2% của 50 A = 1 A trên 12 A, cộng 3% do nhiệt độ, độ ẩm khác điểm chuẩn (k_amb 0,97–1,02, §5.1).
    # Lệch do thời tiết và do cách thử: [Gu24] cùng một stack hở catốt, cùng 40 A, điện áp 21,3–23,0 V tuỳ tải trước đó và thời gian giữ (±3,7%), tới 23,4 V nếu đọc ở phút đầu (±4,7%); lấy ±5%
    "Hall, không chỉnh 0": CamBien(2.5, 0.012, 0.11),
    # chỉnh 0 dưới đất lúc chưa có dòng: còn lệch từ dư 0,23 A ([ACS758]) và trôi nhiệt khi bay, 🔵 0,25–1,0
    "Hall, chỉnh 0 trước bay": CamBien(0.5, 0.012, 0.11),
    # [INA226]: 10 µV trên shunt 0,375 mΩ = 0,027 A; sai hệ số 0,1% cộng dung sai shunt 0,5% 🔵
    "shunt": CamBien(0.027, 0.006, 0.05),
}


def do_pin(Q_that, cb, rng, SOC_cuoi=0.35, gio=2.0, tuong_quan=1.0):
    """Trả (Q đo được, hệ số dòng, lệch dòng của chuyến này). Chuyến trước xả từ đầy tới SOC_cuoi trong `gio` giờ.

    tuong_quan: phần lệch điểm 0 giống nhau ở hai chuyến liên tiếp (nguyên nhân là lạnh và trôi theo tuổi nên gần 1); 0 = độc lập.
    """
    k = 1 + rng.uniform(-1, 1) * cb.he_so_I
    a, b = rng.uniform(-1, 1, 2) * cb.lech_I
    lech_truoc, lech_nay = a, tuong_quan * a + (1 - tuong_quan) * b
    doc = (v_oc_cell(SOC_cuoi + 0.02) - v_oc_cell(SOC_cuoi - 0.02)) / 0.04
    dSOC = 1 - SOC_cuoi - rng.uniform(-1, 1) * cb.V_ocv / doc
    return (k * (1 - SOC_cuoi) * Q_that + lech_truoc * gio) / dSOC, k, lech_nay


def P_max_fc(p, fc_dV, fc_kho, z=100.0):
    """Công suất net lớn nhất của cả cụm FC trên bus (W)."""
    s = FuelCellStack(p)
    s.dV_cell_uV, s.dV_kho_uV = fc_dV, fc_kho
    return p.fc.eta_dc * p.fc.n_stack * s.build_table(isa(z)[1])


def nang_luong_pin(p, Q, s1, s2, P, R=None):
    """Wh pin giao ra bus ở công suất P (W) khi SOC đi từ s1 xuống s2 (🟡 tích phân đường OCV trừ sụt áp I·R)."""
    if s1 <= s2:
        return 0.0
    s = np.linspace(s2, s1, 41)
    V = p.bat.n_series * v_oc_cell(s, p.bat.ocv)
    V = V - (1.5 * p.bat.R0 if R is None else R) * P / V
    return Q * float(np.sum(0.5 * (V[1:] + V[:-1])) * (s[1] - s[0]))


def _ke_hoach(p, profile, Q, P_max):
    """(SOC lúc vào hành trình, tải hành trình trung bình W, giờ hành trình)."""
    P, ph, dt = profile["P_load"], profile["phase"], profile["dt"]
    ht = ph == "hanh_trinh"
    truoc = np.arange(len(P)) < np.argmax(ht)
    Wh = np.maximum(P[truoc] - P_max, 0).sum() * dt / 3600
    S1 = 1 - Wh / (Q * p.bat.n_series * float(v_oc_cell(0.97, p.bat.ocv)))
    return S1, float(P[ht].mean()), ht.sum() * dt / 3600


def du_tru(p, profile, Q, P_max, P_pin=220.0, bien=0.05, R=None):
    """Mức SOC chừa lại nhỏ nhất cho "FC êm" gánh đều P_pin, và có nên bay hay không (🟡 cân bằng năng lượng).

    Pin gánh P_pin tới khi SOC = S, sau đó FC phải tự gánh hết. Nếu P_max < tải hành trình thì pin tiếp tục hụt d = P_ht − P_max tới hết chuyến,
    nên S phải thoả: E(S → L) ≥ d·(T − E(S1 → S)/P_pin), với L = SOC_min + biên là mức cần có lúc bắt đầu hạ cánh.
    """
    S1, tb, T = _ke_hoach(p, profile, Q, P_max)
    L, d = p.bat.SOC_min + bien, max(tb - P_max, 0.0)
    if S1 <= L:
        return 1.0, False
    if d >= P_pin:
        return 1.0, nang_luong_pin(p, Q, S1, L, d, R) >= d * T      # FC chạy hết sức suốt chuyến
    con = lambda S: nang_luong_pin(p, Q, S, L, max(d, 1.0), R) - d * (T - nang_luong_pin(p, Q, S1, S, P_pin, R) / P_pin)
    if con(L) >= 0:
        return L, True
    if con(S1) < 0:
        return 1.0, False
    a, b = L, S1
    for _ in range(30):
        m = 0.5 * (a + b)
        a, b = (m, b) if con(m) < 0 else (a, m)
    return b, True


def P_pin_theo_chuyen(p, profile, Q, P_max, bien=0.05, tran=0.6, R=None):
    """Mức gánh đều của pin để vừa chạm mức chừa đúng lúc hết hành trình.

    Trả (P_pin W, mức chừa, có nên bay, Wh cho mỗi đơn vị SOC). tran: pin gánh không quá phần này của tải hành trình, để FC không chạy gần không tải.
    """
    S1, tb, T = _ke_hoach(p, profile, Q, P_max)
    L = p.bat.SOC_min + bien
    if S1 <= L:
        return 0.0, L, False, 1.0
    P_co = 200.0
    for _ in range(4):
        E = max(nang_luong_pin(p, Q, S1, L, P_co, R), 0.0)
        P_co = min(E / T, tran * tb)
    return P_co, L, tb - P_max <= P_co, E / (S1 - L)


SAI_R = 0.10     # 🔵 sai số tương đối khi đo điện trở pin: chỉ riêng thời gian nghỉ khác nhau (8 so với 40 giờ, 25 °C, SOC 50%) đã làm điện trở lệch 5% (cell mới) tới 10% (cell già), 🟢 [Wg13] §3.2; nghỉ dưới 8 giờ thì bài không đo


# Ngưỡng của điện áp DỰ KIẾN, V/cell. Cao hơn mức 3,0 phải giữ để chừa chỗ cho sai số đo điện trở (±10% cần 0,06), công suất treo và dạng sụt áp chưa biết đúng.
# Chọn ở nc3 phần 8 trên một bộ chuyến riêng: cặp lỏng nhất mà không chuyến nào hỏng ở −5, 5 và 15 °C.
V_CHO_BAY = 3.15   # lúc HẠ cánh; không đủ thì chừa nhiều pin hơn (scripts/chung.muc_chua)
V_CHO_CAT = 3.20   # lúc CẤT cánh: pin lạnh bằng ngoài trời nên dạng sụt áp chưa biết đúng gây sai nhiều nhất, và chừa thêm pin không giúp được


def du_ap(V, nguong=(V_CHO_BAY, V_CHO_CAT)):
    """Phần dư (V/cell) của cặp điện áp dự kiến (lúc cất, lúc hạ) so với ngưỡng (lúc hạ, lúc cất); âm là không được bay."""
    return min(V[0] - nguong[1], V[1] - nguong[0])


def V_du_kien(p, ke, Q, R25, P_max, bien=0.05, deu_ca_vtol=False, toc_do=RATE_FRAC):
    """(V/cell thấp nhất lúc cất cánh, lúc hạ cánh) dự kiến khi bay êm; pin có dung lượng Q (Ah), điện trở R25 (Ω, 25 °C, dòng nhỏ), FC phát tối đa P_max (W trên bus).

    Tính lại dòng và nhiệt độ pin theo hồ sơ dự kiến với cách bay HS: hành trình từng phút, các pha khác từng giây; bắt đầu hạ cánh ở SOC_min + bien.
    deu_ca_vtol: FC giữ nguyên mức hành trình trong các pha thẳng đứng; mặc định FC phát hết sức ở các pha đó. toc_do: phần công suất định mức FC đổi được mỗi giây.
    Lúc hạ cánh thì thiên về an toàn vì gió giật khi hành trình làm pin nóng thêm. Trả 0 cho pha mà pin không đủ công suất.
    """
    ph, dt, n = ke["phase"], ke["dt"], len(ke["phase"])
    P_pin = P_pin_theo_chuyen(p, ke, Q, P_max, bien=bien, R=R25)[0]
    P_deu = min(max(float(ke["P_load"][ph == "hanh_trinh"].mean()) - P_pin, 0.0), P_max)       # cách bay HS: FC giữ mức này từ lúc leo tới hết lúc hạ độ cao
    khi = {z: isa(z, ke.get("dT", 0.0))[0] for z in np.unique(ke["z_msl"])}
    b = BatteryPack(p, T_amb=khi[ke["z_msl"][0]])
    b.Q, b.R25 = Q, R25
    doc, P_fc, V, ve = toc_do * p.fc.n_stack * p.fc.P_rated * p.fc.eta_dc, 0.0, {"cat": np.inf, "ha": np.inf}, False
    i = 0
    while i < n:
        P, T_kk = float(ke["P_load"][i]), khi[ke["z_msl"][i]] + p.batt.dT_quanh
        if ph[i] == "hanh_trinh":
            k = min(int(round(60 / dt)), n - i)
            k = k if ph[i + k - 1] == "hanh_trinh" else int(np.argmax(ph[i:i + k] != "hanh_trinh"))
            I = b.current_for(P_pin)[0]
            b.step(I, k * dt); b.step_thermal(I, T_kk, k * dt)
            P_fc, i = P_deu, i + k
            continue
        if ph[i] == "chuyen_ve" and not ve:
            b.soc, ve = p.bat.SOC_min + bien, True
        dich = P if ph[i] in VTOL and not deu_ca_vtol else P_deu
        P_fc = min(max(dich, P_fc - doc * dt), P_fc + doc * dt, P_max)
        I, ok = b.current_for(P - P_fc)
        if ph[i] in VTOL:                                      # leo và hạ độ cao tải nhẹ, không phải chỗ nguy hiểm
            pha = "ha" if ve else "cat"
            V[pha] = min(V[pha], b.V_term(I) if ok else 0.0)
        b.step(I, dt); b.step_thermal(I, T_kk, dt)
        i += 1
    return V["cat"] / p.bat.n_series, V["ha"] / p.bat.n_series


def R_cho_phep(p, ke, Q, P_max, V0=3.0, bien=0.05):
    """Điện trở pack lớn nhất (Ω, đo ở 25 °C, dòng nhỏ) mà điện áp dự kiến lúc cất và hạ cánh còn ≥ V0 V/cell; 0 nếu không mức nào đạt."""
    a, b = 0.0, 0.15
    if min(V_du_kien(p, ke, Q, 1e-4, P_max, bien)) < V0:
        return 0.0
    for _ in range(12):
        m = 0.5 * (a + b)
        a, b = (m, b) if min(V_du_kien(p, ke, Q, m, P_max, bien)) >= V0 else (a, m)
    return a


def R_tu_cat_canh(p, ke, Q, P_max, V, deu_ca_vtol=False, ti_so=1.0):
    """Điện trở pack (Ω ở 25 °C) suy từ điện áp thấp nhất V (V/cell) đo được trong chính lần cất cánh, để tính lại điện áp lúc hạ cánh (§5.5).

    Tìm R25 mà với dạng sụt áp danh nghĩa thì điện áp cất cánh dự kiến đúng bằng V. Đỉnh tải lúc cất chỉ dài 10 s, còn hạ cánh dài khoảng 35 s nên điện trở lúc hạ lớn hơn:
    phần cell được chia cho ti_so = điện trở ở giây 10 / ở giây 30, đọc từ chính xung 30 s thử dưới đất.
    Công suất treo cao hơn dự kiến cũng làm V thấp đi, nên được tính luôn vào R suy ra.
    """
    a, b = 0.004, 0.200
    for _ in range(12):
        m = 0.5 * (a + b)
        a, b = (m, b) if V_du_kien(p, ke, Q, m, P_max, deu_ca_vtol=deu_ca_vtol)[0] > V else (a, m)
    d = p.batt.f_day * p.bat.R0
    return d + max(0.5 * (a + b) - d, 0.0) / ti_so
