"""NC4. Pin đã già thì cất cánh và hạ cánh thẳng đứng còn an toàn không; khi nào phải thay pin; sấy pin và siêu tụ giúp tới đâu.

Tiêu chí: điện áp pin ≥ 3,0 V/cell (ngưỡng của đề tài; thêm ngưỡng cho bay và 3,2) ở mọi pha của chuyến 2 giờ (pin nguội dần khi bay, hạ cánh lúc pin gần cạn). Lặng gió, một lần hạ cánh trừ khi ghi khác,
cách bay HS chừa đúng 35% (phần 5 thử mức chừa khác), FC đã già (x = 1,2) và phát hết sức lúc cất, hạ cánh. Công suất treo 2850 W; thêm trường hợp cao hơn 5 và 10%, và trường hợp phải bỏ lần hạ đầu, vọt lên rồi hạ lần hai.
Giới hạn được phát biểu theo ĐIỆN TRỞ của pack (ở 25 °C, dòng nhỏ, SOC 50%, xung dài cỡ lúc hạ cánh, khoảng 30 s), không theo dung lượng: cùng mất 1% dung lượng, điện trở cell tăng 3,3% ([DOE]),
khoảng 9% ([Tor]), 13% hoặc 23% ([Wg13]), nên mức mất dung lượng cho phép chỉ là số quy đổi theo từng luật.
Siêu tụ: 10S2P đã già hết mức (SoA = 1), kèm DC/DC 0,325 kg, tối đa 1.700 W [42, 2026], nạp đầy lại trong hành trình; giới hạn dòng pin chọn TỐT NHẤT cho đúng điều kiện đó, riêng cho lúc cất và lúc hạ, mịn tới 0,06C (sc_dat).
Phần:
 1 = điện áp thấp nhất lúc cất và lúc hạ cánh; điện trở pack lớn nhất cho phép theo nhiệt độ ngoài trời với từng biện pháp, và mức mất dung lượng tương ứng;
 2 = khoảng bất định của điện trở cho phép khi các hệ số chạy trong khoảng của chúng, hệ số nào quyết định; tham số: 2 <số bộ> <nhiệt độ>;
 3 = số nhánh, khối lượng DC/DC và mức già của siêu tụ;
 4 = giữ ấm pin bằng khí thải của fuel cell: không khí quanh pin ấm hơn ngoài trời 10–30 °C trong suốt chuyến;
 5 = chừa nhiều pin hơn 35% thì điện trở cho phép tăng bao nhiêu, FC mới và đã già, tốn thêm bao nhiêu H2, kể cả khi phải hạ lần hai; và giới hạn của chính quy tắc cho bay khi mức chừa được chọn tự động (muc_chua);
 6, 7 = siêu tụ khi mức chừa pin cũng được chọn tốt nhất, ở ngưỡng cho bay: 6 với FC còn mới (chỗ giới hạn là đỉnh tải 10 s lúc cất cánh), 7 với FC đã già (chỗ giới hạn là lúc hạ cánh);
 8 = so sấy pin với hai nhánh siêu tụ trong CÙNG điều kiện: cùng cách tính, cùng các mức chừa 35–85%. Tham số: 8 <mới|già>.
Kết quả: ket_qua/nc4_cat_ha_canh_<phần>.txt
"""
import re
import sys
import numpy as np
from chung import KHOANG_R, KHOANG_TREO, KHOANG_V, V_CHO_BAY, V_CHO_CAT, Ghi, Params, chay_song_song, dat_R, dieu_khien, he, ho_so, muc_chua, P_max_fc, r_Q, run_mission, tang_tu_R
from uavsim import with_supercap

BP = ("bay luôn", "sấy tới 25 °C", "sấy + bọc cách nhiệt", "siêu tụ")
KHO = ("bay luôn, treo nặng +5%", "bay luôn, treo nặng +10%", "bay luôn, phải hạ lần hai", "bay luôn, h = 18")          # các điều kiện khó hơn, chỉ cho bảng điện trở
R_CAO = 0.10                                          # Ω, trần dò
LUOI_C = (3.5, 3.75, 4.0, 4.25, 4.5, 5.0)             # giới hạn dòng pin dò cho bảng điện áp ở phần 1, C
SC = (0.325, 1.0, 2)                                   # (kg DC/DC, mức già SoA, số nhánh)
LUAT = ((3.3, "[DOE]"), (round(r_Q(Params()), 1), "[Tor], danh nghĩa"), (13.0, "[Wg13] cell B"), (23.0, "[Wg13] cell C"))


def V(v):
    """(V/cell thấp nhất lúc cất, lúc hạ, SOC lúc hạ, H2 g). R = None: điện trở tăng theo dung lượng mất s bằng luật danh nghĩa. bp là tên biện pháp; "chừa 55%", "FC mới" trong tên thì đổi theo."""
    kw, T, s, R, bp, sc = v
    p = Params().with_(**dict(kw))
    if bp.startswith("sấy"):
        p = p.with_(**{"batt.dT0": max(25.0 - T, 0.0), **({"batt.h": 2.0} if "bọc" in bp else {})})
    if "treo nặng" in bp:
        p = p.with_(**{"aero.P_hover": p.aero.P_hover * (1.10 if "10%" in bp else 1.05)})
    if "h = 18" in bp:
        p = p.with_(**{"batt.h": 18.0})
    if bp.startswith("siêu tụ"):
        C, m, soa, n = sc
        p = with_supercap(p.with_(**{"sc.m_dcdc": m}), n, C_lim=C)
    y = he(p, (0.0 if "FC mới" in bp else 1.2, 0.8, s), soa=sc[2] if sc else 0.0, R=R)
    chua = re.search(r"chừa (\d+)%", bp)
    h = ho_so(p, None, 2.0, T - 15.0, ha="lai" if "lần hai" in bp else "thuc")
    r = run_mission(y, h, dieu_khien("HS", p, h, y, bien=int(chua[1]) / 100 - p.bat.SOC_min if chua else 0.05, deu_ca_vtol=False, tu_chua=False)[0], record=False)[1]
    return (0.0, 0.0, r["SOC_ha"], r["H2_g"]) if r["t_bat_infeasible_s"] > 0 else (r["V_cat_min"] / 6, r["V_ha_min"] / 6, r["SOC_ha"], r["H2_g"])


def dat_ap(x, V0):
    """x = (V cất, V hạ, ...) có đạt V0 không. V0 = V_CHO_BAY nghĩa là ngưỡng cho bay: lúc hạ ≥ 3,15, lúc cất ≥ 3,20."""
    return x[0] >= (V_CHO_CAT if V0 == V_CHO_BAY else V0) and x[1] >= V0


def sc_dat(kw, T, s, R, bp, sc, V0, goi):
    """Siêu tụ có giữ được V0 ở cả lúc cất lẫn lúc hạ không, khi giới hạn dòng pin được chọn tốt nhất cho từng lúc (hai lúc độc lập vì siêu tụ được nạp đầy lại khi hành trình).

    Dò từng nấc 0,5C quanh mức gợi ý, rồi chia đôi ba lần quanh chỗ tốt nhất của lúc còn thiếu. Trả mức tốt nhất cho lúc hạ (gợi ý cho lần sau) hoặc None.
    """
    nguong, f = (V_CHO_CAT if V0 == V_CHO_BAY else V0, V0), {}
    thieu = lambda: [k for k in (0, 1) if max(x[k] for x in f.values()) < nguong[k]]

    def thu(C):
        C = round(min(max(C, 1.5), 7.0), 4)
        if C not in f:
            f[C] = V((kw, T, s, R, bp, (C, *sc)))[:2]
        return not thieu()

    tot = lambda k: max(f, key=lambda C: f[C][k])
    if any(thu(goi + d) for d in (0.0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5)):
        return tot(1)
    for b in (0.25, 0.125, 0.0625):
        for k in thieu():
            C = tot(k)
            if thu(C + b) or thu(C - b):
                return tot(1)
    return None


def R_max(v):
    """Ω lớn nhất của cả pack (25 °C, dòng nhỏ) mà mọi pha vẫn ≥ V0; 0 nếu không mức nào đạt. Pin mất s = 15% dung lượng (đổi s từ 0 tới 25% thì lệch khoảng ±10% ở −10 °C, vài % từ 0 °C trở lên, xem phần 1)."""
    kw, T, bp, V0, sc, s = v
    p = Params().with_(**dict(kw))
    goi = [4.0 if sc and sc[2] <= 2 else 3.25]

    def ok(R):
        if not bp.startswith("siêu tụ"):
            return dat_ap(V((kw, T, s, R, bp, None)), V0)
        C = sc_dat(kw, T, s, R, bp, sc, V0, goi[0])
        goi[0] = C or goi[0]
        return C is not None

    a, b = p.batt.f_day * p.bat.R0 + 1e-4, R_CAO
    if not ok(a):
        return 0.0
    if ok(b):
        return b
    for _ in range(9):
        m = 0.5 * (a + b)
        a, b = (m, b) if ok(m) else (a, m)
    return a


def R_tu_chua(v):
    """(Ω lớn nhất của cả pack mà quy tắc cho bay còn tìm được mức chừa đủ, mức chừa SOC lúc sát giới hạn). Pin mất 15% dung lượng, chuyến 2 giờ."""
    kw, T, x = v
    p = Params().with_(**dict(kw))
    h, y = ho_so(p, None, 2.0, T - 15.0), he(p, (x, 0.8, 15.0))
    Q, Pm = y.bat_aging.Q(), P_max_fc(p, y.fc_dV, y.fc_kho)
    a, b = p.batt.f_day * p.bat.R0 + 1e-4, R_CAO
    if not muc_chua(p, h, Q, Pm, a)[2]:
        return 0.0, 0.0
    for _ in range(9):
        m = 0.5 * (a + b)
        a, b = (m, b) if muc_chua(p, h, Q, Pm, m)[2] else (a, m)
    return a, p.bat.SOC_min + muc_chua(p, h, Q, Pm, a)[0]


def mO(R):
    return "không" if R <= 0 else f"≥ {1e3 * R_CAO:.0f}" if R >= R_CAO else f"{1e3 * R:.0f}"


def mat(p, R, g, phi=None):
    """% dung lượng đã mất khi pack lên tới R nếu điện trở cell tăng g % cho mỗi 1%; −1 nếu pack mới đã quá R.

    phi(s): điện trở cho phép khi pin mất s % chia cho trị số ở 15%; có thì giải lặp cho tự khớp.
    """
    s = 15.0
    for _ in range(12 if phi else 1):
        x = R * phi(s) if phi else R
        if x < p.bat.R0:
            return -1.0
        s = tang_tu_R(p, x) / g
    return s


def pt(x):
    return "không" if x < 0 else "> 40" if x > 40 else f"{x:.0f}"


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    ra = Ghi(f"nc4_cat_ha_canh_{phan}")
    TT = (-10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 25.0, 35.0)
    cot = "Cột: nhiệt độ ngoài trời " + ", ".join(f"{T:.0f}" for T in TT) + " °C"
    p0 = Params()
    if phan == "1":
        S = (0.0, 10.0, 20.0)
        viec = [((), T, s, None, b, None) for b in BP[:3] for s in S for T in TT] + [((), T, s, None, BP[3], (C, *SC)) for s in S for T in TT for C in LUOI_C]
        kq = dict(zip(viec, chay_song_song(V, viec, 4)))
        ra("V/cell thấp nhất lúc cất cánh / lúc hạ cánh, chuyến 2 giờ, điện trở cell tăng " + f"{r_Q(p0):.1f}% cho mỗi 1% dung lượng mất. " + cot)
        for b in BP:
            ra(f" {b}")
            for s in S:
                q = [kq[((), T, s, None, b, None)] if b != BP[3] else max((kq[((), T, s, None, b, (C, *SC))] for C in LUOI_C), key=lambda x: min(x[:2])) for T in TT]
                ra(f"   pin mất {s:2.0f}% (pack {1e3 * he(p0, (0.0, 0.0, s)).bat_aging.R():.0f} mΩ): " + "  ".join(f"{x[0]:.2f}/{x[1]:.2f}" for x in q))
        viec = [((), T, b, V0, SC if b == BP[3] else None, 15.0) for V0 in (3.0, V_CHO_BAY, 3.2) for b in BP for T in TT] + [((), T, BP[0], 3.0, None, s) for s in (0.0, 25.0) for T in TT] + [((), T, b, V0, None, 15.0) for V0 in (3.0, V_CHO_BAY) for b in KHO for T in TT]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 1)))
        ra(f"\nNgưỡng {V_CHO_BAY} V/cell ở các bảng dưới là ngưỡng cho bay: lúc hạ cánh ≥ {V_CHO_BAY:.2f}, lúc cất cánh ≥ {V_CHO_CAT:.2f} V/cell. Các ngưỡng khác áp cho cả hai lúc.")
        for V0 in (3.0, V_CHO_BAY, 3.2):
            ra(f"\nĐiện trở lớn nhất của cả pack (mΩ, ở 25 °C, SOC 50%, dòng nhỏ, xung dài cỡ lúc hạ cánh, khoảng 30 s) mà mọi pha còn ≥ {V0} V/cell; pack mới danh nghĩa {1e3 * p0.bat.R0:.0f} mΩ. " + cot)
            for b in BP:
                ra(f"   {b:22s} " + "  ".join(f"{mO(kq[((), T, b, V0, SC if b == BP[3] else None, 15.0)]):>6s}" for T in TT))
        ra("\nĐiều kiện khó hơn, bay luôn: điện trở pack lớn nhất, mΩ. " + cot)
        for V0 in (3.0, V_CHO_BAY):
            for b in KHO:
                ra(f"   ≥ {V0} V/cell, {b.replace('bay luôn, ', ''):24s} " + "  ".join(f"{mO(kq[((), T, b, V0, None, 15.0)]):>6s}" for T in TT))
        for s in (0.0, 25.0):
            ra(f"   bay luôn, 3.0 V/cell, nếu pin mất {s:.0f}% thay vì 15%: " + "  ".join(f"{mO(kq[((), T, BP[0], 3.0, None, s)]):>6s}" for T in TT))
        phi = {T: (lambda s, y=[kq[((), T, BP[0], 3.0, None, x)] for x in (0.0, 15.0, 25.0)]: float(np.interp(s, (0.0, 15.0, 25.0), np.array(y) / y[1])) if y[1] > 0 else 1.0) for T in TT}
        for V0 in (3.0, V_CHO_BAY, 3.2):
            ra(f"\nQuy ra % dung lượng mất khi pack lên tới điện trở đó (≥ {V0} V/cell), theo luật tăng điện trở. " + cot)
            for b in BP:
                for g, ten in LUAT:
                    ra(f"   {b:22s} {g:4.1f}% mỗi 1% {ten:18s} " + "  ".join(f"{pt(mat(p0, kq[((), T, b, V0, SC if b == BP[3] else None, 15.0)], g, phi[T])):>6s}" for T in TT))
    elif phan == "2":
        from scipy.stats import qmc, spearmanr
        K = {**KHOANG_R, **KHOANG_V, "bata.he_so_r": (1.0, 7.0), "batt.h": (8.0, 18.0), **KHOANG_TREO}
        N, T = int(sys.argv[2]) if len(sys.argv) > 2 else 100, float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
        X = qmc.scale(qmc.LatinHypercube(len(K), seed=1).random(N), *zip(*K.values()))
        ra.ten += f"_{T:.0f}C"
        ra(f"{T:.0f} °C, {N} bộ hệ số (siêu khối Latin): " + "; ".join(f"{k} {a:g}–{b:g}" for k, (a, b) in K.items()))
        KW = [tuple(dat_R(zip(K, map(float, x))).items()) for x in X]
        viec = [(k, T, b, 3.0, SC if b == "siêu tụ" else None, 15.0) for k in KW for b in (BP[0], BP[1], BP[3])]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 3)))
        Z = {b: np.array([kq[(k, T, b, 3.0, SC if b == "siêu tụ" else None, 15.0)] for k in KW]) for b in (BP[0], BP[1], BP[3])}
        for b, z in Z.items():
            c = [i for i, k in enumerate(K) if k != "bata.he_so_r"]                          # luật tăng điện trở không ảnh hưởng tới điện trở cho phép
            rk = sorted(((abs(spearmanr(X[:, j], z)[0]), spearmanr(X[:, j], z)[0], list(K)[j]) for j in c), reverse=True)
            q = np.quantile(z, (0.1, 0.5, 0.9))
            ra(f"   {b:16s}: điện trở pack cho phép, phân vị 10 / 50 / 90%: {mO(q[0])} / {mO(q[1])} / {mO(q[2])} mΩ | quyết định nhất: " + ", ".join(f"{k} ({r:+.2f})" for _, r, k in rk[:4]))
            m = np.array([mat(Params().with_(**dict(k)), R, 3.3 * dict(k)["bata.he_so_r"]) for k, R in zip(KW, z)])
            q = np.quantile(m, (0.1, 0.5, 0.9))
            ra(f"   {'':16s}  quy ra % dung lượng mất (cả điện trở lúc mới lẫn luật tăng đều chạy trong khoảng): {pt(q[0])} / {pt(q[1])} / {pt(q[2])}% | pack mới đã không đạt ở {100 * (m < 0).mean():.0f}% số bộ, chạm giới hạn trước khi mất 20% ở {100 * (m < 20).mean():.0f}%")
        d = 1e3 * (Z["siêu tụ"] - Z["bay luôn"])
        ra(f"   siêu tụ so với bay luôn, cùng bộ hệ số: điện trở cho phép thêm {np.quantile(d, .1):+.1f} / {np.median(d):+.1f} / {np.quantile(d, .9):+.1f} mΩ (phân vị 10 / 50 / 90%); cao hơn từ 1 mΩ ở {100 * (d > 1).mean():.0f}% số bộ, thấp hơn từ 1 mΩ ở {100 * (d < -1).mean():.0f}%")
    elif phan == "5":
        TT, CH = TT[:6], (35, 45, 55, 65, 75)
        ten = [f"bay luôn, FC {f}, chừa {c}%" for f in ("mới", "già") for c in CH] + [f"sấy tới 25 °C, FC già, chừa {c}%" for c in (35, 65)]
        LAI = [f"bay luôn, hạ lần hai, FC {f}, chừa {c}%" for f in ("mới", "già") for c in (35, 55, 75)]
        viec = [((), T, b, V0, None, 15.0) for V0 in (3.0, V_CHO_BAY) for b in ten + LAI for T in TT]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 1)))
        ra("Điện trở pack lớn nhất cho phép (mΩ ở 25 °C) khi chừa nhiều pin hơn lúc bắt đầu hạ cánh, h = 8, bay luôn trừ các dòng ghi có sấy pin trước; \"hạ lần hai\": bỏ lần hạ đầu, vọt lên rồi hạ lại, mức chừa tính ở lần hạ đầu. Cột: " + ", ".join(f"{T:.0f}" for T in TT) + " °C. FC già (mất 24% công suất) không giữ nổi mức chừa quá cao: xem SOC thật ở dưới")
        for V0 in (3.0, V_CHO_BAY):
            ra(f" ≥ {V0} V/cell" + (f" lúc hạ, {V_CHO_CAT} lúc cất (ngưỡng cho bay)" if V0 == V_CHO_BAY else ""))
            for b in ten + LAI:
                ra(f"   {b.replace('bay luôn, ', ''):33s} " + "  ".join(f"{mO(kq[((), T, b, V0, None, 15.0)]):>5s}" for T in TT))
        ra(f" Giới hạn của quy tắc cho bay (≥ {V_CHO_BAY} lúc hạ, {V_CHO_CAT} lúc cất), mức chừa tự chọn từ 35% tới 85%; trong ngoặc: mức chừa khi sát giới hạn")
        for tt, x in (("FC mới", 0.0), ("FC già", 1.2)):
            for say in (False, True):
                q = chay_song_song(R_tu_chua, [((("batt.dT0", max(25.0 - T, 0.0)),) if say else (), T, x) for T in TT], 1)
                ra(f"   {tt + (', sấy tới 25 °C' if say else ''):33s} " + "  ".join(f"{mO(a):>3s} ({100 * c:.0f}%)" for a, c in q))
        viec = [((), 5.0, 15.0, 0.020, b, None) for b in ten]
        ra(" SOC thật lúc bắt đầu hạ cánh và H2 của chuyến 2 giờ, 5 °C, pack 20 mΩ, pin mất 15% dung lượng: " + "; ".join(f"{b.replace('bay luôn, ', '')} {x[2]:.2f}, {x[3]:.1f} g" for (_, _, _, _, b, _), x in zip(viec, chay_song_song(V, viec, 1))))
    elif phan == "4":
        TT = TT[:6]
        ra("Điện trở pack lớn nhất cho phép (mΩ ở 25 °C) để giữ ≥ 3,0 V/cell khi không khí quanh pin ấm hơn ngoài trời ΔT suốt lúc fuel cell chạy; lúc cất cánh pin vẫn lạnh bằng ngoài trời, trừ dòng có sấy. Cột: " + ", ".join(f"{T:.0f}" for T in TT) + " °C")
        viec = [(tuple({"batt.dT_quanh": d, "batt.h": h}.items()), T, b, 3.0, None, 15.0) for h in (8.0, 18.0) for b in BP[:2] for d in (0.0, 10.0, 20.0, 30.0) for T in TT]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 1)))
        for h in (8.0, 18.0):
            for b in BP[:2]:
                for d in (0.0, 10.0, 20.0, 30.0):
                    q = [kq[(tuple({"batt.dT_quanh": d, "batt.h": h}.items()), T, b, 3.0, None, 15.0)] for T in TT]
                    ra(f"   {b:14s} h = {h:2.0f} W/m²K, ΔT = {d:2.0f} °C (pin nhận tối đa {h * p0.batt.A * d:3.0f} W): " + "  ".join(f"{mO(x):>5s}" for x in q))
        ke = ho_so(p0, None, 2.0)
        r = run_mission(he(p0, (1.2, 0.8, 15.0)), ke, dieu_khien("HS", p0, ke, he(p0, (1.2, 0.8, 15.0)))[0])[0]
        ht = ke["phase"] == "hanh_trinh"
        h2 = np.diff(r["h2"][ht]).mean()                                                      # g/s
        ra(f"   nhiệt thải của cả ba stack khi hành trình: H2 {60 * h2:.2f} g/phút × 120 kJ/g (nhiệt trị thấp) − {r['P_fc'][ht].mean():.0f} W điện = khoảng {120e3 * h2 - r['P_fc'][ht].mean():.0f} W")
    elif phan == "8":
        TT, tt, CH = TT[:6], sys.argv[2], (35, 45, 55, 65, 75, 85)
        ra.ten += "_moi" if tt == "mới" else "_gia"
        cau = (("bay luôn", None, "không sấy, không siêu tụ"), ("sấy tới 25 °C", None, "sấy pin tới 25 °C"), ("siêu tụ", (0.325, 0.0, 2), "siêu tụ 2 nhánh, mới"), ("siêu tụ", (0.325, 1.0, 2), "siêu tụ 2 nhánh, cuối tuổi thọ"))
        viec = [((), T, f"{b}, FC {tt}, chừa {L}%", V_CHO_BAY, c, 15.0) for b, c, _ in cau for L in CH for T in TT]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 1)))
        ra(f"FC {tt}, ngưỡng cho bay (≥ {V_CHO_BAY} V/cell lúc hạ, {V_CHO_CAT} lúc cất), chuyến 2 giờ, lặng gió, pin mất 15% dung lượng: điện trở pack lớn nhất cho phép, mΩ ở 25 °C. Cột: " + ", ".join(f"{T:.0f}" for T in TT) + " °C")
        for b, c, ten in cau:
            q = [[kq[((), T, f"{b}, FC {tt}, chừa {L}%", V_CHO_BAY, c, 15.0)] for T in TT] for L in CH]
            for L, z in zip(CH, q):
                ra(f"   {ten:32s} chừa {L}%: " + "  ".join(f"{1e3 * x:5.1f}" for x in z))
            ra(f"   {ten:32s} tốt nhất : " + "  ".join(f"{1e3 * max(q[i][j] for i in range(len(CH))):5.1f} ({max(range(len(CH)), key=lambda i: (q[i][j], -CH[i])) * 10 + 35}%)" for j in range(len(TT))))
    elif phan in ("6", "7"):
        TT, tt, CH = TT[:6], "mới" if phan == "6" else "già", (55, 65, 75) if phan == "6" else (35, 55, 75)
        ra(f"FC {tt}, ngưỡng cho bay (≥ {V_CHO_BAY} V/cell lúc hạ, {V_CHO_CAT} lúc cất): điện trở pack lớn nhất cho phép, mΩ ở 25 °C, khi mức chừa pin chọn tốt nhất trong " + ", ".join(f"{c}" for c in CH) + "% (trong ngoặc) và giới hạn dòng pin của siêu tụ chọn tốt nhất riêng cho lúc cất và lúc hạ. Siêu tụ 10S kèm DC/DC 0,325 kg. Cột: " + ", ".join(f"{T:.0f}" for T in TT) + " °C")
        cau = [None] + [(0.325, soa, n) for n in (1, 2, 3, 4) for soa in (0.0, 1.0)]
        bp = lambda c, L: f"{'siêu tụ' if c else 'bay luôn'}, FC {tt}, chừa {L}%"
        viec = [((), T, bp(c, L), V_CHO_BAY, c, 15.0) for c in cau for L in CH for T in TT]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 1)))
        for c in cau:
            q = [max((kq[((), T, bp(c, L), V_CHO_BAY, c, 15.0)], -L) for L in CH) for T in TT]
            ra(f"   {f'{c[2]}P, ' + ('mới' if c[1] == 0 else 'già hết mức') if c else 'không siêu tụ'}:".ljust(24) + "  ".join(f"{1e3 * a:5.1f} ({-L}%)" for a, L in q))
        viec = [((), 5.0, 15.0, 0.020, bp(c, 65), (4.0, *c) if c else None) for c in cau if not c or c[1] == 0]
        ra(f" H2 của chuyến 2 giờ, 5 °C, pack 20 mΩ, đặt mức chừa 65%: " + "; ".join(f"{f'{v[5][3]}P' if v[5] else 'không siêu tụ'} {x[3]:.1f} g (SOC thật {x[2]:.2f})" for v, x in zip(viec, chay_song_song(V, viec, 1))))
    else:
        TT = TT[:6]
        ra("Siêu tụ 10S, giới hạn dòng pin chọn tốt nhất cho từng ô, riêng cho lúc cất và lúc hạ, mịn tới 0,06C; FC già, chừa 35%: điện trở pack lớn nhất cho phép, mΩ ở 25 °C, để giữ ≥ 3,0 V/cell. Cột: " + ", ".join(f"{T:.0f}" for T in TT) + " °C")
        ra("   bay luôn, không siêu tụ                         " + "  ".join(f"{1e3 * x:5.1f}" for x in chay_song_song(R_max, [((), T, BP[0], 3.0, None, 15.0) for T in TT], 1)))
        cau = [(m, soa, n) for n in (1, 2, 3, 4) for m, soa in ((0.0, 0.0), (0.325, 0.0), (0.325, 1.0))]
        viec = [((), T, BP[3], 3.0, c, 15.0) for c in cau for T in TT]
        kq = dict(zip(viec, chay_song_song(R_max, viec, 1)))
        for c in cau:
            ra(f"   {c[2]}P, DC/DC {c[0]:.2f} kg, {'mới' if c[1] == 0 else 'già hết mức'}: ".ljust(52) + "  ".join(f"{1e3 * kq[((), T, BP[3], 3.0, c, 15.0)]:5.1f}" for T in TT))
    ra.luu()


if __name__ == "__main__":
    main()
