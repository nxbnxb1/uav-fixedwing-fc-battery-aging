"""NC3. Chừa lại bao nhiêu pin, và tự đo mức già trước chuyến bay đáng giá tới đâu? Mô phỏng ngẫu nhiên nhiều chuyến.

Mỗi chuyến i bốc riêng: mức già FC x ~ U(0,2; 1,4), phần do cất ~ U(0,6; 0,9), pin mất s ~ U(0; 18) %, một chuyến gió đo thật (19 chuyến, đoạn và hướng bay ngẫu nhiên),
sai số cảm biến. Cách bay HS (FC công suất không đổi, chỉnh lại mỗi 10 phút). Cho bay khi: đủ công suất, đủ pin, lượng H2 dự kiến (bay êm, mức già FC suy từ công suất lớn nhất đo được)
không quá 97% bình, và điện áp dự kiến lúc cất và hạ cánh, tính từ điện trở pin (V_du_kien), không dưới ngưỡng V_DU.
Tỉ lệ đạt phụ thuộc cách bốc mức già ở trên, nên in thêm mức mất dung lượng pin lớn nhất mà cách đó còn đạt. Chuyến ĐẠT: SOC lúc bắt đầu hạ cánh ≥ 0,30, còn H2, ≥ 3,0 V/cell.
Phần:
 1 = biên chừa pin theo gió: hụt SOC so với mức chừa khi biết đúng mức già, gió đo thật và Dryden mỗi chuyến một hạt giống;
 2 = biết hay không biết mức già (2 giờ, biên 5%);
 3 = như phần 2 với chuyến 2,5 giờ, khi có chuyến thật sự không bay được: quyết định bay / không bay có đúng không;
 4 = chừa thêm bao nhiêu nếu chuyến kéo dài hơn dự kiến 10% và 20% (gió ngược, phải chờ), và nếu không đo gì;
 5 = có cần đo điện trở pin không, ở 15, 5 và −5 °C: mỗi pin một luật tăng điện trở riêng, bốc trong 3,3–23% cho mỗi 1% dung lượng mất ([DOE], [Tor], [Wg13]).
     Ở phần này công thức dự kiến và pin "thật" dùng cùng một dạng sụt áp;
 6 = như phần 5 nhưng dạng sụt áp của pin thật khác với công thức: bảy hệ số (n, tỉ phần chuyển điện tích, phần dây, năng lượng kích hoạt, k_SOC, hệ số toả nhiệt) bốc riêng cho
     từng pin trong khoảng của chúng, còn quy tắc cho bay chỉ biết giá trị danh nghĩa. So các ngưỡng, và so với cách suy điện trở từ chính lần cất cánh (đúng nhiệt độ, đúng cỡ dòng).
Tham số: <phần> [số chuyến]. Kết quả: ket_qua/nc3_chua_pin_<phần>.txt
"""
import sys
import numpy as np
from chung import H2_du_kien, P_max_fc, P_pin_theo_chuyen, R_pack, V_du_kien, Ghi, Params, chay_song_song, chi_phi_chuyen, dat_nhiem_vu, dieu_khien, he, ho_so, khoang, r_Q, run_mission, x_tu_P_max
from uavsim.do_muc_gia import CAM_BIEN, SAI_R, do_pin
from uavsim.gio import gio_ngau_nhien

P = Params()
H2_MAX = 0.97 * P.fc.H2_mass
V_DU = 3.03                     # V/cell: ngưỡng 3,0 cộng biên cho sai số đo điện trở (±10%); bản thân công thức dự kiến thiên về an toàn (phần 5 in sai số này)


def boc(i):
    r = np.random.default_rng(1000 + i)
    return (float(r.uniform(0.2, 1.4)), float(r.uniform(0.6, 0.9)), float(r.uniform(0.0, 18.0)))


def biet(kieu, y, i):
    """(Q, P_max, R) mà bộ điều khiển tin, và (sai_Q, lech_I) của SOC đọc được khi bay."""
    Q, Pm, R = y.bat_aging.Q(), P_max_fc(P, y.fc_dV, y.fc_kho), y.bat_aging.R()
    moi = (P.bat.Q0, P_max_fc(P, 0.0, 0.0), P.bat.R0)
    if kieu == "biết đúng":
        return (Q, Pm, R), (1.0, 0.0)
    if kieu == "không đo, coi như mới":
        return moi, (P.bat.Q0 / Q, 0.0)
    if kieu == "không đo, coi như già nhất":                     # luôn lập kế hoạch cho pin mất 20%, FC mất 30%: an toàn mà không cần đo, đổi lại bỏ phí phần pin còn tốt
        z = he(P, (1.7, 0.8, 20.0))
        return (z.bat_aging.Q(), P_max_fc(P, z.fc_dV, z.fc_kho), z.bat_aging.R()), (z.bat_aging.Q() / Q, 0.0)
    cb = CAM_BIEN["shunt" if "Hall" not in kieu else kieu]
    r = np.random.default_rng(5000 + i)
    Qd, k, lech = do_pin(Q, cb, r)
    Pd = Pm * (1 + r.uniform(-1, 1) * cb.P_fc)
    R = R * (1 + np.random.default_rng(7000 + i).uniform(-1, 1) * SAI_R)
    if kieu == "chỉ đo pin":
        Pd = moi[1]
    if kieu == "chỉ đo FC":
        return (P.bat.Q0, Pd, P.bat.R0), (P.bat.Q0 / (k * Q), lech / P.bat.Q0)
    return (Qd, Pd, R), (Qd / (k * Q), lech / Qd)


def mot(v):
    i, gio, T, bien, kieu, keo = v
    tt = boc(i)
    y = he(P, tt)
    ke, h = ho_so(P, None, T), ho_so(P, gio, round(T * keo, 3))
    b, lech = biet(kieu, y, i)
    e, cho = dieu_khien("HS", P, ke, y, bien=bien, biet=b, lech=lech)
    Pp = P_pin_theo_chuyen(P, ke, b[0], b[1], bien=bien, R=b[2])[0]
    H2 = H2_du_kien(P, ke, Pp, (x_tu_P_max(P, b[1]), 0.8))
    cho = cho and H2 <= H2_MAX and min(V_du_kien(P, ke, b[0], b[2], b[1], bien)) >= V_DU
    r = run_mission(y, h, e, record=False)[1]
    return r["SOC_ha"], r["V_bat_min"] / 6, r["H2_g"], chi_phi_chuyen(P, r)["tong"], tuple(dat_nhiem_vu(P, r)), bool(cho), P_max_fc(P, y.fc_dV, y.fc_kho), H2


def mot5(v):
    """Một chuyến ở T_kk °C với pin có luật tăng điện trở riêng. Trả kết quả thật, các điều kiện khác có cho bay không, và điện áp dự kiến (cất, hạ) theo từng cách biết điện trở."""
    i, T_kk = v
    x, w, s = boc(i)
    g = float(np.exp(np.random.default_rng(9000 + i).uniform(np.log(3.3), np.log(23.0))))
    R = R_pack(P, g * s)
    y = he(P, (x, w, s), R=R)
    ke, h = ho_so(P, None, 2.0, T_kk - 15.0), ho_so(P, i, 2.0, T_kk - 15.0)
    b, lech = biet("đo cả hai (shunt)", y, i)
    e, cho = dieu_khien("HS", P, ke, y, biet=b, lech=lech)
    cho = bool(cho and H2_du_kien(P, ke, P_pin_theo_chuyen(P, ke, b[0], b[1], R=b[2])[0], (x_tu_P_max(P, b[1]), 0.8)) <= H2_MAX)
    r = run_mission(y, h, e, record=False)[1]
    do = max(100 * (1 - b[0] / P.bat.Q0), 0.0)
    tin = {"biết đúng điện trở": R, "đo điện trở (±10%)": b[2], "suy từ dung lượng, 7,9% mỗi 1%": R_pack(P, r_Q(P) * do), "suy từ dung lượng, 23% mỗi 1%": R_pack(P, 23.0 * do), "bỏ qua, coi pin như mới": P.bat.R0}
    kho = r["t_bat_infeasible_s"] > 0
    return tuple(dat_nhiem_vu(P, r)), cho, 0.0 if kho else r["V_ha_min"] / 6, 0.0 if kho else r["V_cat_min"] / 6, R, s, {k: V_du_kien(P, ke, b[0], z, b[1]) for k, z in tin.items()}


HINH = {"batt.n_bv": (3.0, 5.5), "batt.f_ct": (0.37, 0.79), "batt.f_day": (0.0, 0.4), "batt.E_ct": (56000.0, 69000.0), "batt.E_s": (5000.0, 15000.0), "batt.k_soc": (0.10, 0.27),
        "batt.h": (8.0, 18.0)}                                   # khoảng ở mo_hinh §5.3
SAI_V = 0.010                   # V/cell, sai số đọc điện áp thấp nhất lúc cất cánh, 🔵 giả thiết ([INA226] sai 0,1% tức 4 mV/cell, cộng nhiễu)


def R_tu_cat_canh(ke, Q, P_max, V):
    """Điện trở pack (Ω ở 25 °C) mà với dạng sụt áp danh nghĩa sẽ cho điện áp thấp nhất lúc cất cánh đúng bằng V (V/cell)."""
    a, b = 0.004, 0.150
    for _ in range(12):
        m = 0.5 * (a + b)
        a, b = (m, b) if V_du_kien(P, ke, Q, m, P_max)[0] > V else (a, m)
    return 0.5 * (a + b)


def mot6(v):
    """Như mot5, nhưng pin thật có dạng sụt áp riêng. Trả (lỗi, các điều kiện khác có cho bay không, V hạ thật, V cất thật, (V cất, V hạ dự kiến từ điện trở đo ở 25 °C), V hạ dự kiến từ lần cất cánh, V hạ nếu quay xuống ngay)."""
    i, T_kk = v
    x, w, s = boc(i)
    g = float(np.exp(np.random.default_rng(9000 + i).uniform(np.log(3.3), np.log(23.0))))
    r6 = np.random.default_rng(11000 + i)
    that = P.with_(**{k: float(r6.uniform(a, b)) for k, (a, b) in HINH.items()})
    y = he(that, (x, w, s), R=R_pack(P, g * s))
    ke, h = ho_so(P, None, 2.0, T_kk - 15.0), ho_so(P, i, 2.0, T_kk - 15.0)
    b, lech = biet("đo cả hai (shunt)", y, i)
    e, cho = dieu_khien("HS", P, ke, y, biet=b, lech=lech)
    cho = bool(cho and H2_du_kien(P, ke, P_pin_theo_chuyen(P, ke, b[0], b[1], R=b[2])[0], (x_tu_P_max(P, b[1]), 0.8)) <= H2_MAX)
    r = run_mission(y, h, e, record=False)[1]
    Rc = R_tu_cat_canh(ke, b[0], b[1], r["V_cat_min"] / 6 + r6.uniform(-1, 1) * SAI_V)
    ng = ho_so(P, None, 0.02, T_kk - 15.0)                       # quay xuống ngay: hành trình 72 s
    q = run_mission(y, ng, dieu_khien("HS", P, ng, y, biet=b, lech=lech)[0], record=False)[1]
    return tuple(dat_nhiem_vu(P, r)), cho, 0.0 if r["t_bat_infeasible_s"] > 0 else r["V_ha_min"] / 6, r["V_cat_min"] / 6, V_du_kien(P, ke, b[0], b[2], b[1]), V_du_kien(P, ke, b[0], Rc, b[1])[1], q["V_ha_min"] / 6


def phan6(ra, N):
    TS = (15.0, 5.0, -5.0)
    viec = [(i, T) for T in TS for i in range(N)]
    kq = dict(zip(viec, chay_song_song(mot6, viec, 6)))
    ra("Chuyến 2 giờ, gió đo thật; đo dung lượng pin và công suất fuel cell như phần 5. Pin thật khác công thức ở: " + "; ".join(f"{k} {a:g}–{b:g}" for k, (a, b) in HINH.items()))
    ra("Cách 1: đo điện trở ở 25 °C (±10%), cho bay khi điện áp dự kiến lúc cất và hạ cánh đều từ ngưỡng trở lên.")
    ra(f"Cách 2: cất cánh nếu điện áp cất dự kiến ≥ {V_DU:.2f}; rồi suy điện trở từ điện áp thấp nhất đo được lúc cất (±{1e3 * SAI_V:.0f} mV/cell), bay tiếp nếu điện áp hạ cánh dự kiến từ ngưỡng trở lên, không thì quay xuống ngay.")
    for T in TS:
        q = [kq[(i, T)] for i in range(N)]
        ra(f"\n{T:.0f} °C: đạt ≥ 3,0 V/cell ở {sum('V' not in x[0] for x in q)}/{N} chuyến nếu cứ bay")
        ra("  cách, ngưỡng V/cell | bay hết chuyến | trong đó ĐẠT               hỏng vì            | không bay (tiếp) vì điện áp, trong đó thật ra bay được")
        for cach, nguong in ((1, V_DU), (1, 3.10), (1, 3.20), (1, 3.30), (2, V_DU), (2, 3.10), (2, 3.20)):
            duoc = [x for x in q if x[1]]
            len_ = [x for x in duoc if x[4][0] >= (nguong if cach == 1 else V_DU)]
            c = [x for x in len_ if (x[4][1] if cach == 1 else x[5]) >= nguong]
            ko = [x for x in duoc if not any(x is z for z in c)]
            dat = sum(not x[0] for x in c); lo, hi = khoang(dat, max(len(c), 1)); loi = [n for x in c for n in x[0]]
            them = ""
            if cach == 2:
                xuong = [x for x in len_ if x[5] < nguong]
                them = f" | quay xuống ngay {len(xuong)}, hạ được với ≥ 3,0 V/cell {sum(min(x[6], x[3]) >= 3.0 for x in xuong)}"
            ra(f"  cách {cach}, {nguong:.2f}        | {len(c):4d}/{N}       | {dat}/{len(c)} = {100 * dat / max(len(c), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {' '.join(f'{n} {loi.count(n)}' for n in sorted(set(loi))):14s} | {len(ko)}, {sum(not x[0] for x in ko)}{them}")
        for ten, f in (("cách 1", lambda x: x[4][1]), ("cách 2", lambda x: x[5])):
            d = np.array([x[2] - f(x) for x in q if x[2] > 0 and f(x) > 0])
            ra(f"  điện áp hạ cánh thật trừ dự kiến, {ten}, {len(d)} chuyến: trung bình {d.mean():+.3f}, phân vị 1 / 5 / 95%: {np.quantile(d, .01):+.3f} / {np.quantile(d, .05):+.3f} / {np.quantile(d, .95):+.3f} V/cell")


def phan5(ra, N):
    TS = (15.0, 5.0, -5.0)
    viec = [(i, T) for T in TS for i in range(N)]
    kq = dict(zip(viec, chay_song_song(mot5, viec, 6)))
    ra(f"Chuyến 2 giờ, gió đo thật. Mọi cách đều đo dung lượng pin và công suất fuel cell, chỉ khác cách biết điện trở pin; cho bay khi điện áp dự kiến lúc cất và hạ cánh ≥ {V_DU:.2f} V/cell.")
    for T in TS:
        q = [kq[(i, T)] for i in range(N)]
        ra(f"\n{T:.0f} °C: pin đạt ≥ 3,0 V/cell ở {sum('V' not in x[0] for x in q)}/{N} chuyến nếu cứ bay; điện trở pack {1e3 * min(x[4] for x in q):.0f}–{1e3 * max(x[4] for x in q):.0f} mΩ")
        ra("  cách biết điện trở pin            | cho bay | trong đó ĐẠT               hỏng vì            | không cho bay vì điện áp, trong đó thật ra bay được")
        for k in q[0][6]:
            c = [x for x in q if x[1] and min(x[6][k]) >= V_DU]
            ko = [x for x in q if x[1] and min(x[6][k]) < V_DU]
            dat = sum(not x[0] for x in c); lo, hi = khoang(dat, max(len(c), 1)); loi = [n for x in c for n in x[0]]
            ra(f"  {k:33s} | {len(c):4d}/{N} | {dat}/{len(c)} = {100 * dat / max(len(c), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {' '.join(f'{n} {loi.count(n)}' for n in sorted(set(loi))):14s} | {len(ko)}, {sum(not x[0] for x in ko)}")
        for ten, j, m in (("cất cánh", 3, 0), ("hạ cánh", 2, 1)):
            d = np.array([x[j] - x[6]["biết đúng điện trở"][m] for x in q if x[j] > 0 and min(x[6]["biết đúng điện trở"]) > 0 and x[j] < 3.4])
            if len(d) >= 20:
                ra(f"  điện áp {ten} thật trừ dự kiến khi biết đúng điện trở, {len(d)} chuyến xuống dưới 3,4 V/cell: trung bình {d.mean():+.3f}, phân vị 1 / 5 / 95%: {np.quantile(d, .01):+.3f} / {np.quantile(d, .05):+.3f} / {np.quantile(d, .95):+.3f} V/cell")
        ra(f"  cất cánh thấp hơn hạ cánh ở {sum(x[3] < x[2] for x in q)}/{N} chuyến")


def main():
    phan, N = sys.argv[1] if len(sys.argv) > 1 else "1", int(sys.argv[2]) if len(sys.argv) > 2 else 300
    ra = Ghi(f"nc3_chua_pin_{phan}")
    ra(f"{N} chuyến mỗi dòng, mỗi chuyến một mức già và một chuỗi gió riêng; khoảng tin cậy 95% Clopper–Pearson.")
    if phan in ("5", "6"):
        (phan5 if phan == "5" else phan6)(ra, N)
    elif phan == "1":
        nguon = {"gió đo thật": lambda i: i, **{f"Dryden u20 {k} kt": (lambda k: lambda i: ("Dryden", float(k), i))(k) for k in (10, 15, 20, 30)}}
        viec = [(i, f(i), 2.0, 0.05, "biết đúng", 1.0) for f in nguon.values() for i in range(N)]
        kq = dict(zip(viec, chay_song_song(mot, viec, 4)))
        ra("Hụt = mức chừa 0,35 trừ SOC thật lúc bắt đầu hạ cánh (dương là bay lố). Chỉ các chuyến công thức cho bay.")
        ra("  gió                 cho bay  hụt trung bình  phân vị 95%  phân vị 99%  lớn nhất   đạt")
        G, H = [], []
        for ten, f in nguon.items():
            q = [kq[(i, f(i), 2.0, 0.05, "biết đúng", 1.0)] for i in range(N)]
            c = [j for j, x in enumerate(q) if x[5]]
            hut = np.array([0.35 - q[j][0] for j in c])
            dat = sum(not q[j][4] for j in c)
            a, b = khoang(dat, len(c))
            ra(f"  {ten:18s} {len(c):4d}/{N}   {hut.mean():+.3f}          {np.quantile(hut, .95):+.3f}       {np.quantile(hut, .99):+.3f}       {hut.max():+.3f}   {dat}/{len(c)} ({100 * a:.0f}–{100 * b:.0f}%)")
            for j in c:
                g = f(j)
                w = gio_ngau_nhien(g, 72010)[0][1].std() if not isinstance(g, tuple) else 0.1 * g[1] * 0.5144
                G.append(w); H.append(0.35 - q[j][0])
        G, H = np.array(G), np.array(H)
        ra("\n  Theo độ mạnh gió đứng σ_w (gộp mọi nguồn gió): phân vị 95% của phần hụt")
        for a, b in ((0, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.2), (1.2, 2.0)):
            m = (G >= a) & (G < b)
            if m.sum() >= 20:
                ra(f"    σ_w {a:.1f}–{b:.1f} m/s: n = {m.sum():4d}, trung bình {H[m].mean():+.3f}, 95% {np.quantile(H[m], .95):+.3f}, 99% {np.quantile(H[m], .99):+.3f}")
    else:
        T, B = {"2": (2.0, (0.05,)), "3": (2.5, (0.05,)), "4": (2.0, (0.05, 0.10, 0.15))}[phan]
        K = ("biết đúng", "đo cả hai (shunt)", "chỉ đo pin", "chỉ đo FC", "không đo, coi như mới", "không đo, coi như già nhất", "Hall, chỉnh 0 trước bay", "Hall, không chỉnh 0") if phan != "4" else ("đo cả hai (shunt)", "không đo, coi như mới")
        KEO = (1.0,) if phan != "4" else (1.0, 1.1, 1.2)
        viec = [(i, i, T, b, k, m) for i in range(N) for m in KEO for b in B for k in K]
        kq = dict(zip(viec, chay_song_song(mot, viec, len(KEO) * len(B) * len(K))))
        ra(f"Hành trình dự kiến {T} giờ, gió đo thật.")
        ra("  cách biết mức già            biên  kéo dài | cho bay | trong đó ĐẠT              hỏng vì      | SOC hạ cánh p1 / p5 | H2 g  USD (trên các chuyến mọi cách đều cho bay) | không cho bay, trong đó thật ra bay được")
        # phần tốn kém chỉ so trên các chuyến mà mọi cách (trừ cách luôn coi là già nhất, có thể từ chối hết) đều cho bay
        chung = [i for i in range(N) if all(kq[(i, i, T, b, k, m)][5] for m in KEO for b in B for k in K if k != "không đo, coi như già nhất")]
        for k in K:
            for b in B:
                for m in KEO:
                    q = [kq[(i, i, T, b, k, m)] for i in range(N)]
                    c = [x for x in q if x[5]]
                    dat = sum(not x[4] for x in c)
                    lo, hi = khoang(dat, max(len(c), 1))
                    loi = [n for x in c for n in x[4]]
                    s = np.array([x[0] for x in c]) if c else np.array([np.nan])
                    g = [q[i] for i in chung] or [(np.nan,) * 8]
                    hong = [boc(j)[2] for j, x in enumerate(q) if x[5] and "SOC" in x[4]]
                    ko = [x for x in q if not x[5]]
                    ra(f"  {k:28s} {100 * b:3.0f}%  {100 * (m - 1):4.0f}%   | {len(c):4d}/{N} | {dat}/{len(c)} = {100 * dat / max(len(c), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {' '.join(f'{n} {loi.count(n)}' for n in sorted(set(loi))):14s} |"
                       f" {np.quantile(s, .01):.2f} / {np.quantile(s, .05):.2f} | {np.mean([x[2] for x in g]):5.1f}  {np.mean([x[3] for x in g]):.2f} | {len(ko)}, {sum(not x[4] for x in ko)}" + (f" | hỏng vì SOC từ khi pin mất {min(hong):.0f}%" if hong else ""))
        d = np.array([q[2] - q[7] for q in (kq[(i, i, T, B[0], "biết đúng" if phan != "4" else "đo cả hai (shunt)", 1.0)] for i in range(N)) if q[2] < 103.9])
        ra(f"  H2 thật trừ H2 dự kiến khi biết (hoặc đo) đúng, các chuyến chưa hết H2: trung bình {d.mean():+.1f} g, phân vị 5 / 95%: {np.quantile(d, .05):+.1f} / {np.quantile(d, .95):+.1f} g")
    ra.luu()


if __name__ == "__main__":
    main()
