"""Khớp đường OCV và dạng sụt áp của pin từ số đo trên bốn loại cell dạng túi, mo_hinh §5.2–5.3.

Đầu vào: ket_qua/dien_ap_pin_calce.csv và dien_ap_pin_lihv.csv (scripts/rut_dien_ap_pin.py), dien_tro_pin_wg13.csv (scripts/rut_dien_tro_wg13.py). Trả lời sáu câu hỏi:
 1. Phần chuyển điện tích có tỉ lệ thuận với dòng như code trước v1.0 không, hay theo Butler–Volmer, và với n bằng bao nhiêu?
 2. OCV của cell LCO sạc tới 4,35 V, suy từ cell 4,4 V.
 3. OCV và điện trở của cell LiHV cùng loại với pin máy bay, đo trực tiếp.
 4. Công thức đó có đúng ở 0–10 °C, tới 4,25C, trên cell mới và cell đã già không ([Wg13]; dạng công thức có từ trước, n thì chọn một phần theo bài này)?
 5. Pin già thì điện trở tăng bao nhiêu cho mỗi 1% dung lượng mất, và tăng thế nào khi pin gần cạn?
 6. Đo điện trở bằng xung ngắn, hoặc ở nhiệt độ khác 25 °C rồi quy đổi, thì sai bao nhiêu?
Kết quả: ket_qua/khop_dien_ap_pin.txt
"""
import csv
import os
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim.params import Params, R_GAS  # noqa: E402
P_ = Params()
KQ = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
FA, L = 96485.0, []


def ra(s=""):
    print(s); L.append(s)


r = list(csv.reader(open(os.path.join(KQ, "dien_ap_pin_calce.csv"))))
soc = np.array([float(x[6:]) for x in r[0][9:]])
D = np.array([[float(x) for x in y] for y in r[1:]])
D = D[D[:, 2] == 0.025]                                           # sạc no (dòng cắt C/40)
T, I, V0, V120 = D[:, 0], D[:, 5], D[:, 4], D[:, 7]
do = V0 - V120


E_CT = 65.0        # kJ/mol
K_OCV = 0.37       # V/Ah, độ dốc OCV gần lúc đầy của chính cell này (mục B: (4,344 − 4,282) / 0,05 / 3,38 Ah). Đặt trước vì khi E_s = 0 thì không tách được khỏi R_s


def mh(p, bv, n):
    Rs, Es, Rc, Ec = p
    a = 1 / (T + 273.15) - 1 / 298.15
    rs, rc, v = Rs * np.exp(Es * 1e3 / R_GAS * a), Rc * np.exp(Ec * 1e3 / R_GAS * a), n * 2 * R_GAS * (T + 273.15) / FA
    return I * rs + (v * np.arcsinh(I * rc / v) if bv else I * rc) + K_OCV * I * 120 / 3600


ra("A. SỤT ÁP SAU 120 s XẢ TỪ TRẠNG THÁI SẠC NO, cell LCO 3,36 Ah 4,4 V còn mới, trung vị 21–24 lần xả mỗi điều kiện (mV)")
ra("   nhiệt độ, dòng: " + " ".join(f"{t:.0f}°C/{i / 3.26:.1f}C" for t, i in zip(T, I)))
ra("   đo            : " + " ".join(f"{1e3 * x:.0f}" for x in do))
kq = {}
for ten, bv, n in (("tỉ lệ thuận với dòng (trước v1.0)", False, 1), ("Butler–Volmer n = 1", True, 1), ("Butler–Volmer n = 2", True, 2), ("Butler–Volmer n = 4", True, 4)):
    tot = None
    for x0 in ([0.05, 6, 0.03, 60], [0.06, 10, 0.05, 40], [0.04, 3, 0.08, 50]):
        m = least_squares(lambda p: 1e3 * (mh(p, bv, n) - do), x0, bounds=([0, 0, 0, 0], [1, 60, 1, 200]))
        if tot is None or m.cost < tot.cost:
            tot = m
    p, e = tot.x, np.sqrt(np.mean(tot.fun ** 2))
    kq[ten] = e
    ra(f"   {ten:36s}: " + " ".join(f"{1e3 * x:.0f}" for x in mh(p, bv, n)) + f" | RMS {e:.1f} mV | R_s {1e3 * p[0]:.0f} mΩ (E {p[1]:.0f} kJ/mol), R_ct {1e3 * p[2]:.0f} mΩ (E {p[3]:.0f} kJ/mol) ở 25 °C")
for n in (1, 2, 3, 4.5, 6):                                      # đặt trước năng lượng kích hoạt đo bằng EIS ([Tr14] 65; [Wg13] 56–69 kJ/mol), chỉ còn R_s, E_s, R_ct tự do
    m = least_squares(lambda q: 1e3 * (mh((q[0], q[1], q[2], E_CT), True, n) - do), [0.05, 6, 0.03], bounds=([0, 0, 0], [1, 60, 1]))
    ra(f"   đặt E_ct = {E_CT:.0f} kJ/mol, n = {n:<3g}: RMS {np.sqrt(np.mean(m.fun ** 2)):4.1f} mV | R_s {1e3 * m.x[0]:.0f} mΩ (E {m.x[1]:.0f} kJ/mol), R_ct {1e3 * m.x[2]:.0f} mΩ, tỉ phần chuyển điện tích {m.x[2] / (m.x[0] + m.x[2]):.2f}")
ra("   Điện trở biểu kiến giảm khi dòng tăng, rõ nhất khi lạnh; dạng tỉ lệ thuận không tả được. [HP25] đo xung C/2–8C ở 5, 25, 40 °C trên cell khác cũng thấy vậy.")

ra("\nB. OCV THEO SOC: ngoại suy đường xả 0,7C, 1C, 2C về dòng 0 ở 45 và 60 °C (nhiệt độ có sụt áp nhỏ nhất và gần tuyến tính nhất)")
Ah = np.concatenate([np.arange(0.2, 0.5, 0.1), np.arange(0.5, 3.21, 0.125)])
O = {}
for t in (45, 60):
    V = []
    for y in D[D[:, 0] == t]:
        ok = np.isfinite(y[9:])
        V.append(np.interp(1 - Ah / y[6], soc[ok], y[9:][ok], left=np.nan, right=np.nan))
    V, i = np.array(V), I[D[:, 0] == t]
    o = []
    for j in range(len(Ah)):
        g = np.isfinite(V[:, j])
        o.append(np.polyfit(i[g], V[g, j], 1)[1] if g.sum() >= 2 else np.nan)
    O[t] = np.array(o)
tb = np.nanmean([O[45], O[60]], 0)
ra(f"   lệch giữa 45 và 60 °C: trung bình {1e3 * np.nanmean(O[60] - O[45]):+.0f} mV, lớn nhất {1e3 * np.nanmax(np.abs(O[60] - O[45])):.0f} mV")
g = np.isfinite(tb)
xAh, yV = np.concatenate([[0.0], Ah[g]]), np.concatenate([[V0[T >= 45].mean()], tb[g]])
Qd = D[(T == 60) & (I < 2.5)][0, 6]                               # dung lượng xả tới 3,0 V ở dòng nhỏ nhất, 60 °C
V_day = 4.35 - (4.40 - yV[0])                                     # điện áp nghỉ sau khi sạc tới 4,35 V, cùng độ hồi như khi sạc 4,40 V
Ah0 = np.interp(-V_day, -yV, xAh)
S = np.linspace(0, 1, 21)
q = Ah0 + (1 - S) * (Qd - Ah0)
v = np.interp(q, np.append(xAh, Qd), np.append(yV, 3.30))         # cuối dải lấy 3,30 V: ngoài vùng bay (SOC ≥ 0,2)
ra(f"   sạc 4,40 V nghỉ còn {yV[0]:.3f} V; sạc 4,35 V ước còn {V_day:.3f} V, ứng với {Ah0:.2f} Ah dưới mức đầy 4,40 V; dung lượng tới 3,0 V {Qd:.2f} Ah")
ra("   SOC : " + " ".join(f"{x:.2f}" for x in S))
ra("   OCV : " + " ".join(f"{x:.3f}" for x in v))
ra(f"   điện áp trung bình SOC 0,3–1: {np.trapezoid(v[6:], S[6:]) / 0.7:.3f} V (đường [CR06] trước v1.0: 3,884 V; tối đa 4,10 V)")
from uavsim.battery import OCV_LIHV  # noqa: E402
OD = np.array(OCV_LIHV)
ra(f"   lệch so với đường OCV đang dùng ([Me25], mục C), SOC 0,1–1: trung bình {1e3 * np.mean(v[2:] - OD[2:]):+.0f} mV, lớn nhất {1e3 * np.max(np.abs(v[2:] - OD[2:])):.0f} mV")

ra("\nC. CELL LiHV CÙNG LOẠI VỚI PIN MÁY BAY: Melasta SLPBA842124HV, LCO/graphite dạng túi 6,5 Ah, 4,35 V, xả 0,1C–9C, buồng khoảng 26 °C, cell mới ([Me25])")
r = list(csv.reader(open(os.path.join(KQ, "dien_ap_pin_lihv.csv"))))
M = np.array([[float(x) if x else np.nan for x in y[:11]] for y in r[1:]])
ra("   OCV theo SOC 0; 0,05; …; 1 (đường xả 0,1C): " + " ".join(f"{x:.3f}" for x in OD))
doc = (OD[-1] - OD[-3]) / 0.10 / 7.28                              # V mỗi Ah ở gần đầy
Ix, V0x, V10 = M[1:, 0], M[1:, 2], M[1:, 7]
R10 = (V0x - V10) / Ix - doc * 10 / 3600                           # trừ phần OCV giảm do xả 10 s
ra("   điện trở sau 10 s xả từ đầy, đã trừ phần OCV giảm: " + ", ".join(f"{i / 6.5:.1f}C {1e3 * x:.2f} mΩ" for i, x in zip(Ix, R10)))
R30 = (V0x - M[1:, 8]) / Ix - doc * 30 / 3600
ra("   sau 30 s, cùng cách tính: " + ", ".join(f"{i / 6.5:.1f}C {1e3 * x:.2f} mΩ" for i, x in zip(Ix, R30)) + "; tỉ số giây 10 / giây 30: " + ", ".join(f"{a / b:.2f}" for a, b in zip(R10, R30)) + " (ở 5C và 9C cell đã tự ấm lên)")
ra(f"   quy về cell 32 Ah theo tỉ lệ dung lượng rồi nhân 6: {6e3 * R10[0] * 6.5 / 32:.1f} mΩ ở 1C, {6e3 * R10[-1] * 6.5 / 32:.1f} mΩ ở 9C, chưa kể dây, mối hàn, đầu nối")
MC = 0.12e3         # J/K, 🟡 nhiệt dung cell: 8,4 × 42 × 124 mm × khoảng 2,5 g/cm³ × 1,1 J/(g·K); chỉ để ước phần cell tự ấm lên trong 10 s
for am in (False, True):
    dT = Ix ** 2 * R10 * 10 / MC if am else 0 * Ix
    for n in (1, 2, 3, 4.5, 6):
        T_ = 299.5 + dT
        vt, k_ = n * 2 * R_GAS * T_ / FA, np.exp(E_CT * 1e3 / R_GAS * (1 / T_ - 1 / 299.5))
        m = least_squares(lambda p: 1e3 * (p[0] + vt / Ix * np.arcsinh(Ix * p[1] * k_ / vt) - R10), [3e-3, 3e-3], bounds=(0, 0.02), x_scale=1e-3)
        ra(f"   Butler–Volmer n = {n:<3g}{', trừ phần cell tự ấm lên' if am else ''}: R_s {1e3 * m.x[0]:.2f} mΩ, R_ct {1e3 * m.x[1]:.2f} mΩ, tỉ phần chuyển điện tích {m.x[1] / m.x.sum():.2f}, lệch lớn nhất {np.max(np.abs(m.fun)):.2f} mΩ")
Vq, qAh = np.array([[float(x) if x else np.nan for x in y[11:]] for y in r[1:]]), np.arange(0, 1.0001, 0.02) * 7.2
RL = []
for i in (1, 2):                                                  # xả liên tục, SOC 30–40%: gần mức ổn định, dài hơn một lần hạ cánh
    s_ = 1 - qAh / 7.28
    g = (s_ > 0.29) & (s_ < 0.41) & np.isfinite(Vq[i])
    Rl = np.median((np.interp(s_[g], np.linspace(0, 1, 21), OD) - Vq[i][g]) / M[i, 0])
    t_, b_ = 0.25 * (M[i, 3] + 3 * M[i, 4]) + 273.15, P_.batt        # nhiệt độ giữa khoảng đo; quy về 25 °C, SOC 50% bằng công thức của mô hình
    a_ = 1 / t_ - 1 / 298.15
    qd = (1 - b_.f_ct) * np.exp(b_.E_s / R_GAS * a_) + b_.f_ct * np.exp(b_.E_ct / R_GAS * a_) * (1 + b_.k_soc * (0.15 / 0.2) ** 2)
    ra(f"   xả liên tục {M[i, 0] / 6.5:.0f}C, SOC 30–40%, cell khoảng {0.5 * (M[i, 3] + M[i, 4]):.0f}–{M[i, 4]:.0f} °C: {1e3 * Rl:.2f} mΩ, tức {6e3 * Rl * 6.5 / 32:.1f} mΩ cho sáu cell 32 Ah; quy về 25 °C, SOC 50%: {6e3 * Rl / qd * 6.5 / 32:.1f} mΩ")
    RL.append(6e3 * Rl / qd * 6.5 / 32)


def quy_doi(T_K, soc_, k_cao, b=P_.batt):
    """Điện trở dòng nhỏ của cell ở (T_K, soc_) chia cho ở 25 °C, SOC 50%, theo công thức §5.3."""
    a = 1 / T_K - 1 / 298.15
    return (1 - b.f_ct) * np.exp(b.E_s / R_GAS * a) + b.f_ct * np.exp(b.E_ct / R_GAS * a) * (1 + b.k_soc * (max(0.5 - soc_, 0) / 0.2) ** 2 + k_cao * (max(soc_ - 0.7, 0) / 0.3) ** 2)


X10 = [6e3 * R10[0] * 6.5 / 32 / quy_doi(299.5, 1.0, k) for k in (P_.batt.k_cao, 0.0)]
ra(f"   xung 10 s so với mức gần ổn định, cùng quy về 25 °C, SOC 50%, 1C: {X10[0]:.1f} mΩ (k_cao = {P_.batt.k_cao:g}) hoặc {X10[1]:.1f} mΩ (k_cao = 0) so với {RL[0]:.1f}, tức {X10[0] / RL[0]:.2f} hoặc {X10[1] / RL[0]:.2f} lần")
ra("\nD. KIỂM TRA TRÊN CELL KHÁC: Kokam 40 Ah, catốt NMC, A mới (42,5 Ah), B còn 40,0 và C còn 38,0 trên 42,4 Ah ([Wg13], số đo lấy từ hình vector)")
ra("   DCR của bài kéo điện áp về đầu xung nên không gồm khuếch tán. R_ct và E_ct khớp lại cho từng cell; n danh nghĩa của mô hình chọn một phần theo chính bài này.")
W = [z for z in csv.DictReader(open(os.path.join(KQ, "dien_tro_pin_wg13.csv"), encoding="utf-8"))]


def lay(h, cell, **k):
    z = [(float(w["T_C"]), float(w["SOC"]), float(w["I_A"] or 0), float(w["gia_tri"])) for w in W if w["hinh"] == h and w["cell"] == cell]
    return np.array([x for x in z if all(x[("T", "SOC").index(a)] == v for a, v in k.items())])


arr = lambda x: 1 / (np.asarray(x) + 273.15) - 1 / 298.15
for ten, h, soc in (("R_s (r0, 50% SOC)", "8", 50), ("R_ct (70% SOC)", "10", 70), ("R_ct (10% SOC)", "10", 10)):
    E = []
    for c in "ABC":
        z = lay(h, c, SOC=soc); z = z[z[:, 0] < 30]
        E.append(np.polyfit(arr(z[:, 0]), np.log(z[:, 3]), 1)[0] * R_GAS / 1e3)
    ra(f"   năng lượng kích hoạt, −10…25 °C, {ten:18s}: A {E[0]:.0f}, B {E[1]:.0f}, C {E[2]:.0f} kJ/mol")
Es0, Ec0 = P_.batt.E_s / 1e3, P_.batt.E_ct / 1e3                   # của mô hình: đo trên cell LiPo khác ([Tr14])
for c in "ABC":
    z = lay("9", c, SOC=70); f0 = 1 - lay("8", c, SOC=50, T=25.0)[0, 3] / z[z[:, 0] == 25, 3][0]       # tỉ phần chuyển điện tích của chính cell đó theo EIS ở 25 °C
    ra(f"   điện trở dòng nhỏ so với 25 °C, cell {c}, −10 / 0 / 10 °C: đo " + " / ".join(f"{z[z[:, 0] == t, 3][0] / z[z[:, 0] == 25, 3][0]:.1f}" for t in (-10, 0, 10)) +
       f"; R(T) của mô hình (E_s {Es0:.1f}, E_ct {Ec0:.1f} kJ/mol của [Tr14], tỉ phần {f0:.2f} của cell này): " + " / ".join(f"{(1 - f0) * np.exp(Es0 * 1e3 / R_GAS * arr(t)) + f0 * np.exp(Ec0 * 1e3 / R_GAS * arr(t)):.1f}" for t in (-10, 0, 10)))


def bv(I, rs, rc, n, T):
    v = n * 2 * R_GAS * (T + 273.15) / FA * 1e3
    return rs + v / I * np.arcsinh(I * rc / v)


for c, h, ten in (("A", "17", "mới"), ("C", "18", "già")):
    D_ = lay(h, c); D_ = D_[D_[:, 2] > 0]                           # chỉ lấy chiều xả
    Td, Id, Rd = D_[:, 0], D_[:, 2], D_[:, 3]
    r0 = {t: lay("8", c, SOC=50, T=t)[0, 3] for t in (0.0, 10.0, 25.0)}
    rs = np.array([r0[t] for t in Td])
    ra(f"   cell {c} ({ten}), 50% SOC, 0 / 10 / 25 °C, xả 0,25–4,25C, {len(Rd)} điểm; R_s lấy từ EIS, khớp R_ct ở 25 °C và E_ct:")
    for n in (1, 2, 3, 4, 4.5, 5, 6, None):
        f = lambda q: bv(Id, rs, q[0] * np.exp(q[1] * 1e3 / R_GAS * arr(Td)), n or q[2], Td) / Rd - 1
        m = least_squares(f, [0.6 if c == "A" else 2.0, 60.0] + ([] if n else [4.0]), bounds=([0.01, 10] + ([] if n else [0.5]), [20, 150] + ([] if n else [20])))
        dT0 = Td == 0
        ra(f"      n = {f'{n:g}' if n else f'{m.x[2]:.1f} (tự do)':12s}: lệch RMS {100 * np.sqrt(np.mean(m.fun ** 2)):4.1f}%, ở dòng lớn nhất lúc 0 °C {100 * m.fun[dT0][np.argmax(Id[dT0])]:+4.0f}% | R_ct {m.x[0]:.2f} mΩ, E_ct {m.x[1]:.0f} kJ/mol, tỉ phần chuyển điện tích {m.x[0] / (m.x[0] + r0[25.0]):.2f}")
    for n in (2, 4, 4.5):                                           # chỉ biết điện trở ở dòng nhỏ nhất rồi ngoại suy lên dòng lớn nhất, như khi dùng số EIS
        o = []
        for t in (0.0, 10.0, 25.0):
            k = Td == t; a, b = np.argmin(Id[k]), np.argmax(Id[k])
            rc = least_squares(lambda q: bv(Id[k][a], r0[t], q[0], n, t) - Rd[k][a], [1.0], bounds=(0, 100)).x[0]
            o.append(f"{t:.0f} °C {Id[k][b] / 40:.2f}C {100 * (bv(Id[k][b], r0[t], rc, n, t) / Rd[k][b] - 1):+.0f}%")
        ra(f"      từ điện trở ở 0,25C đoán ở dòng lớn nhất, n = {n:g}: " + "; ".join(o))
ra("   thử ngoài mẫu, 10 °C, SOC 100 / 70 / 30 / 10%: từ 0,25C đoán ở dòng lớn nhất, lệch với n = 2 / 4 / 4,5")
for c, h in (("A", "19"), ("C", "20")):
    o = []
    for soc in (100.0, 70.0, 30.0, 10.0):
        z = lay(h, c, SOC=soc); z = z[z[:, 2] > 0]
        a, b = np.argmin(z[:, 2]), np.argmax(z[:, 2]); r0 = lay("8", c, SOC=50, T=10.0)[0, 3]
        q = [least_squares(lambda q: bv(z[a, 2], r0, q[0], n, 10.0) - z[a, 3], [1.0], bounds=(0, 100)).x[0] for n in (2, 4, 4.5)]
        o.append(f"{z[b, 2] / 40:.2f}C " + " / ".join(f"{100 * (bv(z[b, 2], r0, rc, n, 10.0) / z[b, 3] - 1):+.0f}%" for n, rc in zip((2, 4, 4.5), q)))
    ra(f"      cell {c}: " + "; ".join(o))
ra("   điện trở tăng theo tuổi, 25 °C, cho mỗi 1% dung lượng mất (so với cell A; bài không cho điện trở lúc mới của B và C, nên gồm cả chênh lệch giữa các cell):")
for c, mat in (("B", 100 * (1 - 40 / 42.4)), ("C", 100 * (1 - 38 / 42.4))):
    x = {k: lay(h, c, SOC=s, T=25.0)[0, 3] / lay(h, "A", SOC=s, T=25.0)[0, 3] for k, h, s in (("R_s", "8", 50), ("R_ct", "10", 70), ("tổng, dòng nhỏ", "9", 70))}
    if c == "C":
        y, z = (dict(lay(h, c_, T=25.0)[:, 2:4]) for h, c_ in (("18", "C"), ("17", "A")))
        x.update({f"xung, SOC 50%, xả {i / 40:g}C": y[i] / z[i] for i in (30.0, 170.0)})
    ra(f"      cell {c}, mất {mat:.1f}%: " + "; ".join(f"{k} gấp {v:.2f} ({100 * (v - 1) / mat:.0f}% mỗi 1%)" for k, v in x.items()))
ra("      so sánh: LCO 4,4 V [DOE] 3,3% mỗi 1% (120 s); LiPo LCO 22 Ah [Tor] trung vị 9,2% mỗi 1% (9 s), xem khop_lao_hoa_pin.txt mục E")
o = []
for c in "ABC":
    for t, soc in ((25.0, 70), (-10.0, 70)):
        z = lay("11", c, T=t); rd50 = lay("9", c, SOC=70, T=t)[0, 3] / z[z[:, 1] == 70, 3][0]
        r0 = lay("8", c, SOC=50, T=t)[0, 3]
        o.append((rd50 * z[z[:, 1] == 30, 3][0] - r0) / (rd50 - r0) - 1)
for soc in (100, 90, 20, 10):                                     # công thức chỉ dùng tỉ số ở 30%; các mức khác để biết nó sai tới đâu
    q = []
    for c in "ABC":
        for t in (25.0, -10.0):
            z = dict(lay("11", c, T=t)[:, [1, 3]]); r0 = lay("8", c, SOC=50, T=t)[0, 3]; rd50 = lay("9", c, SOC=70, T=t)[0, 3] / z[70.0]
            q.append(f"{c} {t:.0f} °C {100 * ((rd50 * z[float(soc)] - r0) / (rd50 - r0) - 1):+.0f}%")
    ra(f"   R_ct ở {soc}% SOC so với 50%: " + ", ".join(q) + f"; mô hình: {100 * (P_.batt.k_soc * (max(0.5 - soc / 100, 0) / 0.2) ** 2 + P_.batt.k_cao * (max(soc / 100 - 0.7, 0) / 0.3) ** 2):+.0f}%")
ra("   R_ct ở 30% SOC so với 50%: " + ", ".join(f"{c} {t} °C {100 * x:+.0f}%" for (c, t), x in zip([(c, t) for c in "ABC" for t in (25, -10)], o)) + f"; trung bình {100 * np.mean(o):+.0f}%")
ra("\nE. ĐO ĐIỆN TRỞ Ở NHIỆT ĐỘ KHÁC RỒI QUY VỀ 25 °C BẰNG CÔNG THỨC DANH NGHĨA: điện trở thật ở 25 °C lệch bao nhiêu so với số quy đổi (dương là thật cao hơn, tức phía nguy hiểm)")
ra("   1000 bộ hệ số dạng sụt áp chạy trong khoảng ở §5.3 (KHOANG_V của scripts/chung.py), xung 1,5C, SOC 60%, pack 30 mΩ")
sys.path.insert(0, os.path.dirname(__file__))
from chung import KHOANG_V  # noqa: E402
from uavsim.battery import BatteryPack  # noqa: E402


def dien_tro(p, R, T_C, I_=48.0):
    b = BatteryPack(p, T_amb=T_C + 273.15)
    b.soc, b.R25 = 0.60, R
    return b.sut_ap(I_) / I_


rng = np.random.default_rng(0)
BO = [P_.with_(**{k: float(rng.uniform(a, b)) for k, (a, b) in KHOANG_V.items()}) for _ in range(1000)]
for t in (25.0, 20.0, 10.0, 0.0):
    luoi = np.linspace(0.010, 0.080, 281)
    dn = np.array([dien_tro(P_, x, t) for x in luoi])               # công thức danh nghĩa: điện trở đọc được theo điện trở ở 25 °C
    e = np.array([0.030 / np.interp(dien_tro(q, 0.030, t), dn, luoi) - 1 for q in BO])
    ra(f"   đo ở {t:.0f} °C: phân vị 5 / 95% {100 * np.quantile(e, .05):+.0f} / {100 * np.quantile(e, .95):+.0f}%, lớn nhất {100 * e.min():+.0f} / {100 * e.max():+.0f}%")
open(os.path.join(KQ, "khop_dien_ap_pin.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
