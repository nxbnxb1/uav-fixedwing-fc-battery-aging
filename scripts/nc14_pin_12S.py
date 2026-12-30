"""NC14. Đổi pack 6S 32 Ah thành 12S 16 Ah (cùng 729,6 Wh) có làm đổi kết quả đã có không? Và nếu lấy điện trở pack tính ngược từ bảng điện áp trong luận văn thì sao?

Lý do đổi: động cơ đẩy AT7215 KV200 được hãng ghi 10–12S [46], luận văn của Quintana Hernández ghi máy bay này chạy ở 46–50 V [39, Bảng 6.5], tức hai pack 6S nối tiếp. Một pack 6S nối thẳng không hợp với bộ động cơ này.
Cùng loại cell, cùng năng lượng: số cell nối tiếp gấp đôi, dung lượng một nửa thì điện trở pack gấp bốn; dòng tính theo C và điện áp mỗi cell phải giữ nguyên.
Điện trở suy từ [39] Bảng 6.5 (12S, 32 Ah): hiệu điện áp giữa hành trình (50 V, 12 A), bay lên (49 V, 33 A) và cất cánh (47 V, 85 A). Điện áp trong bảng làm tròn 1 V nên chỉ là ước lượng.
Kết quả: ket_qua/nc14_pin_12S.txt
"""
from chung import Ghi, Params, chay_song_song, dieu_khien, he, ho_so, run_mission

CAU = {"6S 32 Ah, 12 mΩ (đang dùng)": {}, "12S 16 Ah, 48 mΩ (cùng cell)": {"bat.n_series": 12, "bat.Q0": 16.0, "bat.R0": 0.048},
       "12S 16 Ah, 80 mΩ (theo [39], ứng với 20 mΩ của 6S 32 Ah)": {"bat.n_series": 12, "bat.Q0": 16.0, "bat.R0": 0.080}}


def mot(v):
    kw, tt, g = v
    p = Params().with_(**kw)
    y, ke = he(p, tt), ho_so(p, None, 2.0)
    e, bay = dieu_khien("HS", p, ke, y)
    s = run_mission(y, ke if g is None else ho_so(p, g, 2.0), e, record=False)[1]
    n = p.bat.n_series
    return s["H2_g"], s["fc_dV_uV"], 100 * s["SOC_ha"], s["V_cat_min"] / n, s["V_ha_min"] / n, s["Ah_throughput"] / p.bat.Q0, float(bay), 100 * e.SOC_giu


if __name__ == "__main__":
    ra = Ghi("nc14_pin_12S")
    TT, G = ("mới", "già vừa", "già"), (None, 3, 11, 17)
    viec = [(kw, t, g) for kw in CAU.values() for t in TT for g in G]
    K = dict(zip([(c, t, g) for c in CAU for t in TT for g in G], chay_song_song(mot, viec, 2)))
    ra("Chuyến 2 giờ, 19 m/s, 15 °C, cách bay HS. Mỗi dòng: trung bình bốn chuyến (êm và ba chuyến gió đo thật); điện áp là mức thấp nhất trong bốn chuyến.")
    ra(f"{'cấu hình':58s} nguồn    | H2 g | FC già µV | SOC lúc hạ % | V/cell cất | V/cell hạ | số lần xoay vòng | chừa % | cho bay")
    for c in CAU:
        for t in TT:
            z = [K[(c, t, g)] for g in G]; tb = lambda j: sum(q[j] for q in z) / len(z)
            ra(f"{c:58s} {t:8s} | {tb(0):4.1f} | {tb(1):8.2f}  | {tb(2):8.1f}     | {min(q[3] for q in z):8.3f}   | {min(q[4] for q in z):7.3f}   | {tb(5):10.3f}       | {tb(7):5.0f}  | {'có' if z[0][6] else 'KHÔNG'}")
    a, b = list(CAU)[:2]
    lech = max(abs(x - y) / max(abs(x), 1e-9) for t in TT for g in G for x, y in zip(K[(a, t, g)], K[(b, t, g)]))
    ra(f"Lệch lớn nhất giữa hai cấu hình cùng cell, mọi đại lượng: {100 * lech:.4f}%")
    ra("\nĐiện trở suy từ [39] Bảng 6.5, mΩ của 12S 32 Ah → quy về 6S 32 Ah (chia 2); khoảng: mỗi điện áp sai tới 0,5 V")
    for ten, (V1, I1), (V2, I2) in (("hành trình – cất cánh", (50, 12), (47, 85)), ("bay lên – cất cánh", (49, 33), (47, 85)), ("hành trình – bay lên", (50, 12), (49, 33))):
        r = [1e3 * (V1 - V2 + d) / (I2 - I1) for d in (0, -1, 1)]
        ra(f"  {ten}: {r[0]:.0f} ({r[1]:.0f}–{r[2]:.0f}) → {r[0] / 2:.0f} ({r[1] / 2:.0f}–{r[2] / 2:.0f})")
    ra.luu()
