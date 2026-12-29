"""NC9. Kết luận về cách chia tải có đổi không nếu bỏ phần gió giật có bước sóng quá ngắn so với máy bay?

Mô phỏng coi máy bay là một chất điểm: cả máy bay cùng chịu một trị số gió. Gió giật ngắn hơn kích thước máy bay thật ra đã bị trung bình bớt trên cánh và đuôi.
[Ma18] §IV.D (dẫn Etkin 1972 và Barr 1974): khi chỉ đưa gió thẳng vào mô hình chất điểm, để sai số đáp ứng khoảng 10% thì chỉ nên giữ bước sóng dọc
 ≥ 60 c̄ với máy bay gọn, ≥ 120 l_T với máy bay có đuôi (l_T: khoảng cách cánh tới đuôi).
Các kết quả khác trong đề tài đưa vào toàn bộ gió đo được (mẫu mỗi 2,1 m, tức bước sóng từ 4,2 m). Ở đây lọc bỏ phần ngắn hơn hai mốc đó rồi so lại, trên đúng sáu chuyến gió của nc1.
c̄ = 0,29 m (3,5 m / AR 12,25). l_T = 1,25 m là giả định (⚪, không có bản vẽ máy bay), cho mốc 150 m.
Kết quả: ket_qua/nc9_tan_so_gio.txt
"""
import functools
import numpy as np
from scipy.signal import butter, sosfiltfilt
from chung import TT, V_BAY, Ghi, Params, Scenario, build_profile, chay_song_song, chi_phi_chuyen, dat_nhiem_vu, dieu_khien, gio_ngau_nhien, he, ho_so, quy_soc, run_mission

GIO = (3, 4, 8, 11, 17, 23)                                        # như nc1
LOC = (("giữ hết gió đo được (như các kết quả khác)", 0.0), ("chỉ giữ bước sóng từ 17 m (60 c̄)", 17.4), ("chỉ giữ bước sóng từ 150 m (120 l_T)", 150.0))
CACH = (("A", "bám tải"), ("A60", "bám tải có lọc 60 s"), ("E", "gánh 220 W + lọc"), ("HS", "FC công suất không đổi"))


@functools.lru_cache(maxsize=18)
def ho_so_loc(p, g, lam):
    """Hồ sơ tải chuyến 2 giờ với gió đo của hạt giống g, đã bỏ các bước sóng ngắn hơn lam (m) bằng bộ lọc Butterworth bậc 4 chạy hai chiều (không lệch pha)."""
    u, w = gio_ngau_nhien(g, int(2.0 * 36000) + 30)[0]
    if lam > 0:
        s = butter(4, 4.2 / lam, output="sos")                     # mẫu mỗi 2,1 m nên bước sóng ngắn nhất là 4,2 m
        u, w = sosfiltfilt(s, u), sosfiltfilt(s, w)
    return build_profile(p, Scenario(t_cruise=7200.0, h_cruise=100.0, V_a=V_BAY, gio=(u, w)))


def mot(v):
    tt, g, lam, cach = v
    p = Params()
    y, h, ke = he(p, tt), ho_so_loc(p, g, lam), ho_so(p, None, 2.0)
    e, _ = dieu_khien(cach, p, ke, y)
    r = run_mission(y, h, e, record=False)[1]
    P = h["P_load"][h["phase"] == "hanh_trinh"]
    return (chi_phi_chuyen(p, r)["tong"] + quy_soc(p, r) * (cach not in ("A", "A60")), r["H2_g"], r["fc_dV_uV"], r["fc_breakdown_uV"]["chuyen_tai"], float(P.std()), float(P.mean()),
            float(bool(dat_nhiem_vu(p, r))))                       # dat_nhiem_vu trả danh sách điều kiện bị hỏng; rỗng là đạt


def main():
    ra = Ghi("nc9_tan_so_gio")
    ra(f"Chuyến 2 giờ, {V_BAY:.0f} m/s, 15 °C, sáu chuyến gió đo thật; hại do đổi tải danh nghĩa. USD mỗi chuyến, trung bình sáu chuyến.")
    viec = [(tt, g, lam, c) for _, lam in LOC for tt in TT for c, _ in CACH for g in GIO]
    kq = dict(zip(viec, chay_song_song(mot, viec, 3)))
    for ten, lam in LOC:
        ra(f"\n{ten}")
        for tt in TT:
            q = {c: np.mean([kq[tt, g, lam, c] for g in GIO], axis=0) for c, _ in CACH}
            ra(f"  nguồn {tt.upper()}; công suất trên bus khi hành trình {q['A'][5]:.0f} W, độ lệch chuẩn {q['A'][4]:.0f} W")
            for c, mo in CACH:
                ra(f"   {c:4s} {mo:24s} {q[c][0]:5.2f} USD | H2 {q[c][1]:5.1f} g | FC già {q[c][2]:4.1f} µV (đổi tải {q[c][3]:4.1f}) | đạt {len(GIO) - sum(kq[tt, g, lam, c][6] for g in GIO):.0f}/{len(GIO)}"
                   + (f" | HS rẻ hơn {100 * (1 - q['HS'][0] / q[c][0]):.0f}%" if c != "HS" else ""))
    ra.luu()


if __name__ == "__main__":
    main()
