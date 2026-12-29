"""NC11. Hãng không cho kéo stack xuống dưới 24 V và tự ngắt ở 22 V ([Pro300] §3.3, §2.1). Giới hạn này đổi kết luận về nguồn già tới đâu?

So ba mức V_min: 0 (bỏ giới hạn, như mô hình trước 29/12/2026), 22 V (chạy sát mức tự ngắt) và 24 V (đúng hướng dẫn, danh nghĩa của mô hình).
Phần:
 1 = công suất dùng được của ba stack theo mức già; hành trình dài nhất còn đạt, theo mức già × tốc độ, 4 chuyến gió đo thật, HS và A;
 2 = khi nào thay FC và pin, chi phí mỗi năm, theo tốc độ bay. Tham số: 2 <V_min>. HS, 1 chuyến mỗi ngày; thêm 4 chuyến mỗi ngày và A ở 19 m/s.
Kết quả: ket_qua/nc11_gioi_han_ap_<phần>.txt
"""
import sys
import numpy as np
from chung import TT, Ghi, P_max_fc, Params, chay_song_song
from nc2_toc_do_bay import GIO, dai_nhat
from nc5_thay_linh_kien import BaiToan, CanhBay, Gia, ta

MUC = (0.0, 22.0, 24.0)


def kw(V):
    return (("fc.V_min", V),)


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    ra = Ghi("nc11_gioi_han_ap_" + "_".join(sys.argv[1:] or ["1"]))
    if phan == "1":
        X = (0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.7, 2.0, 2.4)
        e = Params().fca.dV_EoL
        ra("CÔNG SUẤT DÙNG ĐƯỢC của ba stack trên bus (W, độ cao 100 m), phần già do cất kho chiếm 80%. x = mức già theo 59,5 mV ở tải trung bình")
        ra("   V_min    " + "".join(f"x={x:<5g}" for x in X))
        for V in MUC:
            p = Params().with_(**dict(kw(V)))
            ra(f"   {V:4.0f} V  " + "".join(f"{P_max_fc(p, x * e, 0.8 * x * e):7.0f}" for x in X))
        ra("\nHÀNH TRÌNH DÀI NHẤT CÒN ĐẠT (giờ; nhỏ nhất trong 4 chuyến gió đo thật; 15 °C; sai số ±0,04 h); 0 = không đạt cả 15 phút")
        VS = (17.0, 18.0, 19.0, 20.0, 21.0)
        viec = [(kw(m), tt, g, c, V) for m in MUC for tt in TT for c in ("HS", "A") for V in VS for g in GIO]
        kq = dict(zip(viec, chay_song_song(dai_nhat, viec, 1)))
        for m in MUC:
            ra(f"  V_min {m:.0f} V        " + "  ".join(f"{V:4.0f} m/s" for V in VS))
            for tt in TT:
                for c in ("HS", "A"):
                    ra(f"    {tt:8s} {c:4s}   " + "  ".join(f"{min(kq[(kw(m), tt, g, c, V)] for g in GIO):8.2f}" for V in VS))
    else:
        m, g0 = float(sys.argv[2]), Gia()
        ra(f"V_min = {m:.0f} V. Nhiệm vụ 2 giờ ở 15 °C, chỉ trong vùng có số đo trừ khi ghi khác")
        viec = [("HS", 1.0, V, True) for V in (17.0, 18.0, 19.0, 20.0, 21.0)] + [("HS", 1.0, V, False) for V in (17.0, 19.0, 21.0)] + [("A", 1.0, 19.0, True), ("HS", 0.25, 19.0, True), ("HS", 7.0, 19.0, True)]
        for c, ngay, V, td in viec:
            bt = BaiToan(CanhBay(c, ngay, kw=kw(m), V=V, trong_do=td))
            ra(f"  {c}, {V:.0f} m/s, mỗi chuyến cách nhau {ngay:g} ngày" + ("" if td else ", bỏ trần số đo"))
            ta(bt, bt.giai(g0)[1], g0, ra)
    ra.luu()


if __name__ == "__main__":
    main()
