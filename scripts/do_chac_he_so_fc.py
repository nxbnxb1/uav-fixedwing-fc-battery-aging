"""Kết luận "FC êm rẻ hơn bám tải" còn đúng không khi đổi các hệ số tốc độ già của FC và giá H2 (mo_hinh §8.24).

Các hệ số tốc độ già của FC là phần kém chắc nhất của mô hình (§6.1):
 - tác hại của đổi tải: hai cách quy đổi chênh nhau gần 3 bậc độ lớn;
 - ngưỡng "tải cao" 0,8·P_rated lấy từ [Hu20]; [7] và [8] chỉ đo ở dòng định mức và ở 10 mA/cm², không cho ngưỡng.
   Bám tải bay hành trình ở khoảng 0,79·P_rated, sát ngay ngưỡng này;
 - v_mid không được [7], [8] đo;
 - k_dung phụ thuộc cách đọc [Vi20]: 0,46 nếu coi cả phép thử ở 20 °C, 0,40 nếu áp f_T cho 1000 h ở 30 °C,
   0,27 nếu chỉ tính tới trước lần ngắt khẩn cấp (11 µV/h); 1,0 nếu không tách phần cất giữ.
Script đổi từng hệ số, rồi đổi cùng lúc theo hướng bất lợi nhất và có lợi nhất cho FC êm, và tính lại chi phí biên mỗi chuyến như §8.19.

A = bám tải; E = FC êm, pin gánh 220 W; E* = FC êm, mức gánh tính theo chuyến. Gió đo thật (trung bình RAAVEN mạnh và BLUECAT5 mạnh), hành trình 2 h.
Chi phí biên = H2 + FC già thêm khi chạy (thay ở 120% ngưỡng, 6.000 USD) + pin già thêm do sạc xả (thay ở 20%).
Phần già khi cất kho giống nhau giữa các cách nên không tính. Giả thiết biết đúng mức già.
Giá H2 hoà vốn: giá H2 mà tại đó FC êm và bám tải tốn như nhau; "mọi giá" = FC êm rẻ hơn dù H2 miễn phí.
Tham số: 1 = nguồn mới; 2 = già vừa; 3 = già (các mức già như §8.19). Kết quả: ket_qua/do_chac_he_so_fc_<n>.txt
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
import do_chac as dc  # noqa: E402
from uavsim import Params  # noqa: E402

BIEN = {
    "danh nghĩa": {},
    "đổi tải quy theo kW (đầu dưới)": {"fca.chg_mode": "kW"},
    "ngưỡng tải cao 0,7": {"fca.high_frac": 0.7},
    "ngưỡng tải cao 0,9": {"fca.high_frac": 0.9},
    "không có vùng tải cao": {"fca.high_frac": 9.9},
    "v_mid = 1 µV/h": {"fca.v_mid": 1.0},
    "v_mid = 6 µV/h": {"fca.v_mid": 6.0},
    "k_env = 1,72": {"fca.k_env": 1.72},
    "k_dung = 0,27": {"fca.k_dung": 0.27},
    "k_dung = 0,40": {"fca.k_dung": 0.40},
    "k_dung = 1,0": {"fca.k_dung": 1.0},
    "bất lợi nhất cho FC êm": {"fca.chg_mode": "kW", "fca.high_frac": 9.9, "fca.k_dung": 0.27},
    "có lợi nhất cho FC êm": {"fca.high_frac": 0.7, "fca.v_mid": 1.0, "fca.k_env": 1.72, "fca.k_dung": 1.0},
}
CACH = ("A", "E", "E*")
GIA_FC2 = 8745.0            # 3 × 2.915 USD, giá trọn bộ (§8.15)


def bay(v):
    ten, viec = v
    dc.P = Params().with_(**BIEN[ten])
    usd, h2, fc, soc, vmin, loi, cho = dc.bay(viec)[:7]
    fc_usd = fc / (1.2 * dc.P.fca.dV_EoL) * dc.GIA_FC
    return h2, fc, fc_usd, usd - h2 * dc.GIA_H2 - fc_usd, soc, vmin, loi, cho


def main():
    L = []

    def ra(s=""):
        print(s, flush=True); L.append(s)
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    tt = {"1": "mới", "2": "già vừa", "3": "già"}[phan]
    viec = [(b, (tt, g, c, 220.0, 60.0, 2.0, 0.0)) for b in BIEN for c in CACH for g in dc.GIO]
    with ProcessPoolExecutor() as ex:
        kq = dict(zip([(b, w[1], w[2]) for b, w in viec], ex.map(bay, viec, chunksize=2)))

    def tom(b, c):
        a = [kq[(b, g, c)] for g in dc.GIO]
        m = lambda i: float(np.mean([q[i] for q in a]))
        return m(0), m(1), m(2), m(3), min(q[4] for q in a), min(q[5] for q in a), sorted({n for q in a for n in q[6]}), all(q[7] for q in a)

    def hoa_von(x, a, gia_fc=dc.GIA_FC):
        """Giá H2 (USD/kg) mà cách x tốn bằng bám tải a."""
        k = gia_fc / dc.GIA_FC
        khac = (x[2] - a[2]) * k + (x[3] - a[3])
        if x[0] >= a[0]:
            return "không bao giờ" if khac >= 0 else "khi H2 rẻ"
        g = 1e3 * khac / (a[0] - x[0])
        return "mọi giá" if g <= 0 else f"{g:.0f}"
    ra(f"NGUỒN {tt.upper()}, hành trình 2 h, gió đo thật. Mỗi ô: USD mỗi chuyến (H2 g / FC già thêm µV / phần pin USD). Giá H2 danh nghĩa {dc.GIA_H2 * 1e3:.2f} USD/kg.")
    ra(f"{'hệ số bị đổi':34s} | {'A bám tải':27s} | {'E gánh 220 W':27s} | {'E* gánh theo chuyến':27s} | E so A | E* so A | H2 hoà vốn E / E* (USD/kg) | nếu FC {GIA_FC2:.0f} USD")
    tong = {}
    for b in BIEN:
        q = {c: tom(b, c) for c in CACH}
        usd = {c: q[c][0] * dc.GIA_H2 + q[c][2] + q[c][3] for c in CACH}
        o = []
        for c in CACH:
            x = q[c]
            loi = (" x" + "+".join(x[6]) if x[6] else "") + ("" if x[7] else " [không cho bay]")
            o.append(f"{usd[c]:5.2f} ({x[0]:3.0f}/{x[1]:5.1f}/{x[3]:4.2f}){loi}".ljust(27))
        so = {c: 100 * (usd[c] / usd["A"] - 1) for c in ("E", "E*")}
        tong[b] = so
        ra(f"{b:34s} | " + " | ".join(o) + f" | {so['E']:+5.0f}% | {so['E*']:+6.0f}% | {hoa_von(q['E'], q['A']):>13s} / {hoa_von(q['E*'], q['A']):<11s} | {hoa_von(q['E'], q['A'], GIA_FC2)} / {hoa_von(q['E*'], q['A'], GIA_FC2)}")
    ra()
    ra(f"Khoảng của chênh lệch so với bám tải trên {len(BIEN)} trường hợp: E từ {min(v['E'] for v in tong.values()):+.0f}% tới {max(v['E'] for v in tong.values()):+.0f}%; "
       f"E* từ {min(v['E*'] for v in tong.values()):+.0f}% tới {max(v['E*'] for v in tong.values()):+.0f}%.")
    ra("Dấu x: không đạt (H2 = hết H2, SOC = pin dưới 30%, V = dưới 3,0 V/cell). Số âm = rẻ hơn bám tải.")
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", f"do_chac_he_so_fc_{phan}.txt"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")


if __name__ == "__main__":
    main()
