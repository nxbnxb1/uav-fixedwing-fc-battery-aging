"""NC3. Chừa lại bao nhiêu pin, và tự đo mức già trước chuyến bay đáng giá tới đâu? Mô phỏng ngẫu nhiên nhiều chuyến.

Mỗi chuyến i bốc riêng: mức già FC x ~ U(0,2; 1,4), phần do cất ~ U(0,6; 0,9), pin mất s ~ U(0; 18) %, một chuyến gió đo thật (19 chuyến, đoạn và hướng bay ngẫu nhiên),
sai số cảm biến. Cách bay HS (FC công suất không đổi, chỉnh lại mỗi 30 phút, giữ đều cả khi cất và hạ cánh nếu điện áp dự kiến cho phép),
chừa 35% pin, hoặc nhiều hơn nếu điện áp hạ cánh dự kiến còn dưới ngưỡng (muc_chua). Cho bay khi: đủ công suất, đủ pin, lượng H2 dự kiến
không quá 97% bình, và điện áp dự kiến tính từ điện trở pin (V_du_kien) từ 3,15 V/cell trở lên lúc hạ cánh (V_CHO_BAY), 3,20 lúc cất cánh (V_CHO_CAT).
Tỉ lệ đạt phụ thuộc cách bốc mức già ở trên, nên in thêm mức mất dung lượng pin lớn nhất mà cách đó còn đạt. Chuyến ĐẠT: SOC lúc bắt đầu hạ cánh ≥ 0,30, ≥ 3,0 V/cell ở mọi pha;
phải tắt FC sớm vì gần hết H2 mà pin bay nốt được thì vẫn đạt. Gió chỉ tác động lúc hành trình; cất và hạ cánh tính lặng gió.
Hai ngưỡng này được chọn ở phần 8 trên một bộ chuyến riêng (hạt giống 0–299); mọi phần khác dùng bộ hạt giống mới (HAT).
Phần:
 1 = biên chừa pin theo gió (chuyến 2 giờ): hụt SOC so với mức chừa của chính chuyến đó khi biết đúng mức già, gió đo thật và Dryden mỗi chuyến một hạt giống;
 2 = biết hay không biết mức già (2 giờ, biên 5%);
 3 = như phần 2 với chuyến 2,5 giờ, khi có chuyến thật sự không bay được: quyết định bay / không bay có đúng không;
 4 = chừa thêm bao nhiêu nếu chuyến kéo dài hơn dự kiến 10% và 20% (gió ngược, phải chờ), nếu quá giờ mà không chỉnh tiếp công suất, và nếu không đo gì;
 6 = phải biết điện trở pin bằng cách nào. Máy bay và pin thật khác với công thức: mỗi pin một luật tăng điện trở (bốc đều theo thang log trong 3,3–23% cho mỗi 1% dung lượng mất, [DOE], [Tor], [Wg13]),
     một dạng sụt áp (mo_hinh §5.3), một phần sụt áp hình thành chậm, một hệ số toả nhiệt; công suất treo thật lệch −3 tới +10%. Quy tắc cho bay chỉ biết giá trị danh nghĩa. Dòng cuối: bỏ phép đo fuel cell. Tham số: 6 <số chuyến> <nhiệt độ>;
 7 = bỏ lần lượt từng phép đo trong cùng một điều kiện khó: 5 °C, chuyến 2,5 giờ, máy bay và pin thật như phần 6. Mỗi phép đo chặn kiểu hỏng nào?
 8 = chọn hai ngưỡng điện áp trên bộ chuyến riêng (hạt giống 0–299), cùng cách tính như phần 6. Tham số: 8 <số chuyến> <nhiệt độ>. Không dùng để báo cáo tỉ lệ đạt.
(Phần 5 của bản trước đã gộp vào phần 6.)
Tham số: <phần> [số chuyến]. Kết quả: ket_qua/nc3_chua_pin_<phần>.txt
"""
import sys
import numpy as np
from chung import (KHOANG_CHAM, KHOANG_R, KHOANG_TREO, KHOANG_V, H2_du_kien, P_max_fc, P_pin_theo_chuyen, R_pack, R_tu_cat_canh, V_du_kien, Ghi, Params, can_H2, chay_song_song, chi_phi_chuyen,
                   dat_nhiem_vu, dieu_khien, he, ho_so, khoang, r_Q, run_mission, x_tu_P_max)
from uavsim.do_muc_gia import CAM_BIEN, SAI_R, V_CHO_BAY, V_CHO_CAT, do_pin, du_ap
from uavsim.gio import gio_ngau_nhien

P = Params()
H2_MAX = (1 - P.fc.H2_giu) * P.fc.H2_mass
V_DU = (V_CHO_BAY, V_CHO_CAT)   # V/cell: ngưỡng của điện áp dự kiến (lúc hạ, lúc cất)
HAT = 200000                    # hạt giống đầu của bộ chuyến dùng để báo cáo


def chuyen(N):
    return range(HAT, HAT + N)


def boc(i):
    r = np.random.default_rng(1000 + i)
    return (float(r.uniform(0.2, 1.4)), float(r.uniform(0.6, 0.9)), float(r.uniform(0.0, 18.0)))


def biet(kieu, y, i, R=None):
    """(Q, P_max, R) mà bộ điều khiển tin, và (sai_Q, lech_I) của SOC đọc được khi bay. R: điện trở pack mà xung 30 s sẽ đo ra (mặc định bằng điện trở của mô hình)."""
    Q, Pm, R = y.bat_aging.Q(), P_max_fc(P, y.fc_dV, y.fc_kho), y.bat_aging.R() if R is None else R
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
    e, cho = dieu_khien("HS", P, ke, y, bien=bien, biet=b, lech=lech, chinh_tiep="không chỉnh tiếp" not in kieu)
    bc = e.SOC_giu - P.bat.SOC_min                               # biên thật sự chừa
    Pp = P_pin_theo_chuyen(P, ke, b[0], b[1], bien=bc, R=b[2])[0]
    H2 = H2_du_kien(P, ke, Pp, (x_tu_P_max(P, b[1]), 0.8))
    cho = cho and H2 <= H2_MAX and du_ap(V_du_kien(P, ke, b[0], b[2], b[1], bc)) >= 0
    r = run_mission(y, h, e, record=False)[1]
    return r["SOC_ha"], r["V_bat_min"] / 6, r["H2_g"], chi_phi_chuyen(P, r)["tong"], tuple(dat_nhiem_vu(P, r)), bool(cho), P_max_fc(P, y.fc_dV, y.fc_kho), H2, can_H2(r), e.SOC_giu


def pin_rieng(i):
    """(mức già, tham số của máy bay và pin thật, điện trở pack mà xung 30 s đo ra Ω, tỉ số điện trở phần cell ở giây 10 so với giây 30)."""
    tt, r = boc(i), np.random.default_rng(11000 + i)
    g = float(np.exp(np.random.default_rng(9000 + i).uniform(np.log(3.3), np.log(23.0))))
    kw = {k: float(r.uniform(a, b)) for k, (a, b) in {**KHOANG_V, "batt.h": (8.0, 18.0), **KHOANG_TREO, **KHOANG_CHAM}.items()}
    q = P.with_(**kw, **{"batt.f_day": float(r.uniform(*KHOANG_R["R_day"])) / P.bat.R0})
    cham = lambda t: 1 - q.batt.f_cham * np.exp(-t / q.batt.tau_cham)
    return tt, q, R_pack(P, g * tt[2]), float(cham(10.0) / cham(30.0))


def he_that(that, tt, R30):
    """Hệ nguồn thật: đặt điện trở ổn định sao cho xung 30 s đo ra đúng R30."""
    d = that.batt.f_day * that.bat.R0
    return he(that, tt, R=d + max(R30 - d, 0.0) / (1 - that.batt.f_cham * np.exp(-30.0 / that.batt.tau_cham)))


def du_H2(ke, b, bien):
    """H2 dự kiến có đủ không, theo (Q, P_max, R) mà bộ điều khiển tin."""
    return H2_du_kien(P, ke, P_pin_theo_chuyen(P, ke, b[0], b[1], bien=bien, R=b[2])[0], (x_tu_P_max(P, b[1]), 0.8)) <= H2_MAX


SAI_V, SAI_TI_SO = 0.010, 0.03  # V/cell, sai số đọc điện áp thấp nhất lúc cất cánh ([INA226] sai 0,1% tức 4 mV/cell, cộng nhiễu), và sai số tương đối của tỉ số điện trở 10 s / 30 s; 🔵 giả thiết


def kiem_lai(i, y, ke, h, b, lech, ti_so, e, r, ng):
    """Sau khi cất cánh: suy điện trở từ điện áp thấp nhất vừa đo, rồi lập lại kế hoạch với điện trở đó (chừa nhiều pin hơn nếu cần, FC phát hết sức lúc hạ nếu cần). Đã cất xong nên chỉ còn xét ngưỡng lúc hạ.

    Trả (bộ điều khiển mới, điện trở suy ra, kết quả chuyến bay, có bay tiếp được không).
    """
    V = r["V_cat_min"] / 6 + np.random.default_rng(13000 + i).uniform(-1, 1) * SAI_V
    Rc = R_tu_cat_canh(P, ke, b[0], b[1], V, deu_ca_vtol=e.deu_ca_vtol, ti_so=ti_so * (1 + np.random.default_rng(15000 + i).uniform(-1, 1) * SAI_TI_SO))
    q = (b[0], b[1], Rc)
    m, cho = dieu_khien("HS", P, ke, y, biet=q, lech=lech, nguong=(ng[0], 0.0))
    bc = m.SOC_giu - P.bat.SOC_min
    tiep = bool(cho and du_H2(ke, q, bc) and V_du_kien(P, ke, q[0], q[2], q[1], bc)[1] >= ng[0])
    if e.deu_ca_vtol and not m.deu_ca_vtol:                      # lúc cất đã giữ đều rồi: chỉ đổi cách phát lúc hạ
        m.deu_ca_vtol = m.het_suc_ha = True
    elif not e.deu_ca_vtol:
        m.deu_ca_vtol = False
    return m, Rc, run_mission(y, h, m, record=False)[1], tiep


CACH6 = {0: "không đo, coi pin như mới", 1: f"suy từ dung lượng, {r_Q(P):.1f}% mỗi 1%", 2: "suy từ dung lượng, 23% mỗi 1%", 3: "đo trước chuyến, luôn chừa 35%", 4: "đo trước chuyến, chừa theo điện trở",
         5: "như trên, tính lại sau khi cất cánh", 6: "chỉ đo pin, coi fuel cell như mới"}


def mot6(v):
    """Một chuyến với máy bay và pin thật. Trả (lỗi, có cho cất cánh, có bay hết chuyến, V cất thật, V hạ thật, V hạ dự kiến cùng chế độ FC, V hạ nếu quay xuống ngay, tắt FC sớm, mức chừa, H2)."""
    i, T_kk, cach, ng = v
    tt, that, R30, ti_so = pin_rieng(i)
    y = he_that(that, tt, R30)
    ke, h = ho_so(P, None, 2.0, T_kk - 15.0), ho_so(that, i, 2.0, T_kk - 15.0)
    b, lech = biet("đo cả hai (shunt)", y, i, R30)
    if cach < 3:
        mat = max(100 * (1 - b[0] / P.bat.Q0), 0.0)
        b = (b[0], b[1], (P.bat.R0, R_pack(P, r_Q(P) * mat), R_pack(P, 23.0 * mat))[cach])
    if cach == 6:
        b = (b[0], P_max_fc(P, 0.0, 0.0), b[2])
    e, cho = dieu_khien("HS", P, ke, y, biet=b, lech=lech, nguong=ng, tu_chua=cach != 3)
    bc = e.SOC_giu - P.bat.SOC_min
    cat = bool(cho and du_H2(ke, b, bc) and du_ap(V_du_kien(P, ke, b[0], b[2], b[1], bc), ng) >= 0)
    r = run_mission(y, h, e, record=False)[1]
    tiep, V_ngay, R, V_cat = cat, np.nan, b[2], r["V_cat_min"] / 6
    if cach == 5:
        e, R, r, ok = kiem_lai(i, y, ke, h, b, lech, ti_so, e, r, ng)
        tiep = cat and ok
        if cat and not tiep:                                     # quay xuống ngay: hành trình 72 s, FC phát hết sức
            e2 = dieu_khien("HS", P, ho_so(P, None, 0.02, T_kk - 15.0), y, biet=b, lech=lech, deu_ca_vtol=False, tu_chua=False)[0]
            V_ngay = run_mission(y, ho_so(that, None, 0.02, T_kk - 15.0), e2, record=False)[1]["V_ha_min"] / 6
    dk = V_du_kien(P, ke, b[0], R, b[1], e.SOC_giu - P.bat.SOC_min, deu_ca_vtol=e.deu_ca_vtol and not e.het_suc_ha)[1]
    return tuple(dat_nhiem_vu(P, r)), cat, tiep, V_cat, 0.0 if r["t_bat_infeasible_s"] > 0 else r["V_ha_min"] / 6, dk, V_ngay, can_H2(r), e.SOC_giu, r["H2_g"]


def dem_loi(q):
    """Đếm lý do hỏng của các chuyến trong q (phần tử 0 là danh sách lý do)."""
    L = [z for x in q for z in x[0]]
    return " ".join(f"{z} {L.count(z)}" for z in sorted(set(L)))


def phan6(ra, N, chon=False):
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
    ra.ten += f"_{T:.0f}C"
    CA = [(4, (a, b)) for a in (3.05, 3.10, 3.15) for b in (3.10, 3.20, 3.30)] if chon else [(c, V_DU) for c in CACH6]
    chuyen = (lambda N: range(N)) if chon else globals()["chuyen"]
    if chon:
        ra("CHỌN NGƯỠNG trên bộ chuyến riêng (hạt giống 0–299), chừa pin theo điện trở.")
    viec = [(i, T, c, n) for i in chuyen(N) for c, n in CA]
    kq = dict(zip(viec, chay_song_song(mot6, viec, len(CA))))
    ra(f"{T:.0f} °C, chuyến 2 giờ, gió đo thật khi hành trình, lặng gió khi cất và hạ cánh. Mọi cách đều đo dung lượng pin và công suất fuel cell, chỉ khác cách biết điện trở pin" + ("." if chon else "; riêng dòng cuối đo pin mà không đo fuel cell."))
    ra("Máy bay và pin thật khác công thức ở: " + "; ".join(f"{k} {a:g}–{b:g}" for k, (a, b) in {**KHOANG_V, "batt.h": (8.0, 18.0), **KHOANG_TREO, **KHOANG_CHAM, **KHOANG_R}.items() if k != "R_cell") + "; điện trở cell tăng 3,3–23% cho mỗi 1% dung lượng mất (đều theo thang log)")
    ra(f"Đo trước chuyến: xung 30 s ở 25 °C, sai số ±{100 * SAI_R:.0f}%. Cho cất cánh khi điện áp dự kiến lúc cất và lúc hạ đều từ ngưỡng trở lên. Chừa theo điện trở: SOC lúc hạ nâng từ 35% lên tới mức điện áp hạ dự kiến đạt ngưỡng, trong giới hạn công suất FC và lượng H2.")
    ra(f"Tính lại: suy điện trở từ điện áp thấp nhất lúc cất (±{1e3 * SAI_V:.0f} mV/cell), chia phần cell cho tỉ số điện trở 10 s / 30 s đo dưới đất (±{100 * SAI_TI_SO:.0f}%); lập lại kế hoạch với điện trở đó, không mức chừa nào đủ thì quay xuống ngay.")
    a = [kq[(i, T, *CA[0])] for i in chuyen(N)]                   # chuyến bay giống nhau dù có được phép hay không
    if not chon:
        ra(f"Nếu cứ bay hết {N} chuyến theo kế hoạch của cách không đo: đạt {sum(not x[0] for x in a)}; điện áp dưới 3,0 V/cell lúc cất {sum(x[3] < 3.0 for x in a)}, lúc hạ {sum(x[4] < 3.0 for x in a)}; lúc cất thấp hơn lúc hạ {sum(x[3] < x[4] for x in a)}")
    ra("  cách biết điện trở pin                      ngưỡng hạ / cất | cất cánh | bay hết | trong đó ĐẠT               hỏng vì        | lúc cất dưới 3,0 V/cell, trên mọi lần cất | quay xuống ngay, trong đó hạ dưới 3,0 | không bay hết vì quy tắc, trong đó thật ra bay được | điện áp hạ thật trừ dự kiến, phân vị 1 / 5 / 50 / 95% (bỏ các chuyến pin không đủ công suất) | mức chừa trung bình, lớn nhất; H2 trung bình của các chuyến bay hết")
    for c, n in CA:
        q = [kq[(i, T, c, n)] for i in chuyen(N)]
        t, cat = [x for x in q if x[2]], [x for x in q if x[1]]
        dat = sum(not x[0] for x in t); lo, hi = khoang(dat, max(len(t), 1))
        d = np.array([x[4] - x[5] for x in q if x[4] > 0 and x[5] > 0])
        xuong = [x for x in cat if not x[2]]
        ra(f"  {CACH6[c]:44s} {n[0]:.2f} / {n[1]:.2f} | {len(cat):4d}/{N} | {len(t):4d}/{N} | {dat}/{len(t)} = {100 * dat / max(len(t), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {dem_loi(t):14s} | {sum(x[3] < 3.0 for x in cat)}/{len(cat)} | {len(xuong)}, {sum(x[6] < 3.0 for x in xuong)}"
           f" | {N - len(t)}, {sum(not x[0] for x in q if not x[2])} | " + " / ".join(f"{np.quantile(d, z):+.3f}" for z in (.01, .05, .5, .95)) + f" ({N - len(d)})"
           + (f" | {100 * np.mean([x[8] for x in t]):.0f}%, {100 * max(x[8] for x in t):.0f}%; {np.mean([x[9] for x in t]):.1f} g" if t else " | –"))


DO7 = {"đo cả ba, tính lại sau khi cất": (1, 1, 1), "đo cả ba": (1, 1, 1), "đo cả ba, luôn chừa 35%": (1, 1, 1), "bỏ dung lượng pin": (0, 1, 1), "bỏ điện trở pin": (1, 0, 1), "bỏ công suất fuel cell": (1, 1, 0), "không đo gì": (0, 0, 0)}


def mot7(v):
    i, T_kk, gio, k = v
    tt, that, R30, ti_so = pin_rieng(i)
    y = he_that(that, tt, R30)
    ke, h = ho_so(P, None, gio, T_kk - 15.0), ho_so(that, i, gio, T_kk - 15.0)
    (Q, Pm, Rd), (sQ, lI) = biet("đo cả hai (shunt)", y, i, R30)
    dQ, dR, dP = DO7[k]
    if not dQ:                                                   # tin pin còn mới: SOC đọc theo dung lượng mới
        Q, sQ, lI = P.bat.Q0, sQ * P.bat.Q0 / Q, lI * Q / P.bat.Q0
    b = (Q, Pm if dP else P_max_fc(P, 0.0, 0.0), Rd if dR else P.bat.R0)
    e, cho = dieu_khien("HS", P, ke, y, biet=b, lech=(sQ, lI), tu_chua="luôn chừa" not in k)
    bc = e.SOC_giu - P.bat.SOC_min
    cat = bool(cho and du_H2(ke, b, bc) and du_ap(V_du_kien(P, ke, b[0], b[2], b[1], bc)) >= 0)
    r, tiep = run_mission(y, h, e, record=False)[1], cat
    V_cat = r["V_cat_min"] / 6
    if "tính lại" in k:
        e, _, r, ok = kiem_lai(i, y, ke, h, b, (sQ, lI), ti_so, e, r, V_DU)
        tiep = cat and ok
    return tuple(dat_nhiem_vu(P, r)), cat, tiep, V_cat, can_H2(r)


def phan7(ra, N):
    T, gio = 5.0, 2.5
    viec = [(i, T, gio, k) for i in chuyen(N) for k in DO7]
    kq = dict(zip(viec, chay_song_song(mot7, viec, len(DO7))))
    ra(f"{T:.0f} °C, chuyến {gio:g} giờ, gió đo thật khi hành trình, ngưỡng {V_DU[0]:.2f} V/cell lúc hạ, {V_DU[1]:.2f} lúc cất; máy bay và pin thật khác công thức như phần 6. Phép đo nào bị bỏ thì coi linh kiện đó còn mới.")
    ra("  phép đo                         | bay hết | trong đó ĐẠT               hỏng vì (một chuyến có thể hỏng nhiều kiểu) | gần hết H2 phải tắt FC sớm | lúc cất dưới 3,0 V/cell, trên mọi lần cất | không bay hoặc quay xuống ngay, trong đó thật ra bay được")
    for k in DO7:
        q = [kq[(i, T, gio, k)] for i in chuyen(N)]
        c, cat = [x for x in q if x[2]], [x for x in q if x[1]]
        dat = sum(not x[0] for x in c); lo, hi = khoang(dat, max(len(c), 1))
        ra(f"  {k:31s} | {len(c):4d}/{N} | {dat}/{len(c)} = {100 * dat / max(len(c), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {dem_loi(c):24s} | {sum(x[4] for x in c)} | {sum(x[3] < 3.0 for x in cat)}/{len(cat)} | {N - len(c)}, {sum(not x[0] for x in q if not x[2])}")


def main():
    phan, N = sys.argv[1] if len(sys.argv) > 1 else "1", int(sys.argv[2]) if len(sys.argv) > 2 else 300
    ra = Ghi(f"nc3_chua_pin_{phan}")
    ra(f"{N} chuyến mỗi dòng, mỗi chuyến một mức già và một chuỗi gió riêng; khoảng tin cậy 95% Clopper–Pearson.")
    if phan in ("6", "7", "8"):
        {"6": phan6, "7": phan7, "8": lambda ra, N: phan6(ra, N, True)}[phan](ra, N)
    elif phan == "1":
        nguon = {"gió đo thật": lambda i: i, **{f"Dryden u20 {k} kt": (lambda k: lambda i: ("Dryden", float(k), i))(k) for k in (10, 15, 20, 30)}}
        viec = [(i, f(i), 2.0, 0.05, "biết đúng", 1.0) for f in nguon.values() for i in chuyen(N)]
        kq = dict(zip(viec, chay_song_song(mot, viec, 4)))
        ra("Hụt = mức chừa của chính chuyến đó (0,35, hoặc hơn khi pack già) trừ SOC thật lúc bắt đầu hạ cánh (dương là bay lố). Chỉ các chuyến công thức cho bay.")
        ra("  gió                 cho bay  hụt trung bình  phân vị 95%  phân vị 99%  lớn nhất   đạt")
        G, H = [], []
        for ten, f in nguon.items():
            q = [kq[(i, f(i), 2.0, 0.05, "biết đúng", 1.0)] for i in chuyen(N)]
            c = [j for j, x in enumerate(q) if x[5]]
            hut = np.array([q[j][9] - q[j][0] for j in c])
            dat = sum(not q[j][4] for j in c)
            a, b = khoang(dat, len(c))
            ra(f"  {ten:18s} {len(c):4d}/{N}   {hut.mean():+.3f}          {np.quantile(hut, .95):+.3f}       {np.quantile(hut, .99):+.3f}       {hut.max():+.3f}   {dat}/{len(c)} ({100 * a:.0f}–{100 * b:.0f}%)")
            for j in c:
                g = f(HAT + j)
                w = gio_ngau_nhien(g, 72010)[0][1].std() if not isinstance(g, tuple) else 0.1 * g[1] * 0.5144
                G.append(w); H.append(q[j][9] - q[j][0])
        G, H = np.array(G), np.array(H)
        ra("\n  Theo độ mạnh gió đứng σ_w (gộp mọi nguồn gió): phân vị 95% của phần hụt")
        for a, b in ((0, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.2), (1.2, 2.0)):
            m = (G >= a) & (G < b)
            if m.sum() >= 20:
                ra(f"    σ_w {a:.1f}–{b:.1f} m/s: n = {m.sum():4d}, trung bình {H[m].mean():+.3f}, 95% {np.quantile(H[m], .95):+.3f}, 99% {np.quantile(H[m], .99):+.3f}")
    else:
        T, B = {"2": (2.0, (0.05,)), "3": (2.5, (0.05,)), "4": (2.0, (0.05, 0.10, 0.15))}[phan]
        K = ("biết đúng", "đo cả hai (shunt)", "chỉ đo pin", "chỉ đo FC", "không đo, coi như mới", "không đo, coi như già nhất", "Hall, chỉnh 0 trước bay", "Hall, không chỉnh 0") if phan != "4" else ("đo cả hai (shunt)", "đo cả hai, không chỉnh tiếp", "không đo, coi như mới")
        KEO = (1.0,) if phan != "4" else (1.0, 1.1, 1.2)
        viec = [(i, i, T, b, k, m) for i in chuyen(N) for m in KEO for b in B for k in K]
        kq = dict(zip(viec, chay_song_song(mot, viec, len(KEO) * len(B) * len(K))))
        ra(f"Hành trình dự kiến {T} giờ, gió đo thật.")
        ra("  cách biết mức già            biên  kéo dài | cho bay | trong đó ĐẠT              hỏng vì      | SOC hạ cánh p1 / p5 | H2 g  USD (trên các chuyến mọi cách đều cho bay) | không cho bay, trong đó thật ra bay được | gần hết H2 phải tắt FC sớm")
        # phần tốn kém chỉ so trên các chuyến mà mọi cách (trừ cách luôn coi là già nhất, có thể từ chối hết) đều cho bay
        chung = [i - HAT for i in chuyen(N) if all(kq[(i, i, T, b, k, m)][5] for m in KEO for b in B for k in K if k != "không đo, coi như già nhất")]
        for k in K:
            for b in B:
                for m in KEO:
                    q = [kq[(i, i, T, b, k, m)] for i in chuyen(N)]
                    c = [x for x in q if x[5]]
                    dat = sum(not x[4] for x in c)
                    lo, hi = khoang(dat, max(len(c), 1))
                    loi = [n for x in c for n in x[4]]
                    s = np.array([x[0] for x in c]) if c else np.array([np.nan])
                    g = [q[i] for i in chung] or [(np.nan,) * 9]
                    hong = [boc(HAT + j)[2] for j, x in enumerate(q) if x[5] and "SOC" in x[4]]
                    ko = [x for x in q if not x[5]]
                    ra(f"  {k:28s} {100 * b:3.0f}%  {100 * (m - 1):4.0f}%   | {len(c):4d}/{N} | {dat}/{len(c)} = {100 * dat / max(len(c), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {' '.join(f'{n} {loi.count(n)}' for n in sorted(set(loi))):14s} |"
                       f" {np.quantile(s, .01):.2f} / {np.quantile(s, .05):.2f} | {np.mean([x[2] for x in g]):5.1f}  {np.mean([x[3] for x in g]):.2f} | {len(ko)}, {sum(not x[4] for x in ko)} | {sum(x[8] for x in c)}" + (f" | hỏng vì SOC từ khi pin mất {min(hong):.0f}%" if hong else ""))
        d = np.array([q[2] - q[7] for q in (kq[(i, i, T, B[0], "biết đúng" if phan != "4" else "đo cả hai (shunt)", 1.0)] for i in chuyen(N)) if not q[8]])
        ra(f"  H2 thật trừ H2 dự kiến khi biết (hoặc đo) đúng, các chuyến không phải tắt FC sớm: trung bình {d.mean():+.1f} g, phân vị 5 / 95%: {np.quantile(d, .05):+.1f} / {np.quantile(d, .95):+.1f} g")
    ra.luu()


if __name__ == "__main__":
    main()
