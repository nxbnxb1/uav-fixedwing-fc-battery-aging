"""Thử giả thuyết của [Wa19]: FC già chậm dần, nên khi đã già thì chuyển từ "FC êm" sang bám tải có rẻ hơn không (mo_hinh §8.22).

Mức già FC = D0·(phần tuyến tính/D0)^z, D0 = 67 mV. z = 1 là mô hình mặc định. Ước lượng z cho phần cất kho từ hai stack:
[Pa21] 73 mV sau 760 ngày (đo sau ba lần chạy phục hồi); [Zh14] 102 mV (sau phục hồi) hoặc 152 mV (vừa lấy ra) sau 1660 ngày.
Tham số: 96 (mặc định) hoặc 61, như lich_thay_linh_kien.py.
"""
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
import lich_thay_linh_kien as lt  # noqa: E402


def main():
    L = []

    def ra(s=""):
        print(s, flush=True); L.append(s)
    viec = [(c, False, w, x, s, lt.BO) for c in lt.CACH for w in (0.0, 1.0) for x in lt.FCX for s in lt.BX if not (w and x == 0)]
    with ProcessPoolExecutor() as ex:
        kq = dict(zip([(v[0], v[2], v[3], v[4]) for v in viec], ex.map(lt.o, viec, chunksize=3)))
    T = {c: np.array([[[kq[(c, w if x else 0.0, x, s)] for s in lt.BX] for x in lt.FCX] for w in (0.0, 1.0)]) for c in lt.CACH}
    A, E = [T["A"]], [T[c] for c in lt.CACH[1:]]
    ra(f"FC già khi cất {lt.MUC} µV/cell/ngày; không siêu tụ; FC 6.000 USD")
    ra("Số mũ z của phần cất kho suy từ hai stack: "
       + ", ".join(f"{t} {np.log(v / 73) / np.log(1660 / 760):.2f}" for t, v in (("[Zh14] sau phục hồi", 102), ("[Zh14] vừa lấy ra", 152))))
    CB = [("bám tải suốt đời", A, None, None), ("FC êm suốt đời", E, None, None)] + \
         [(f"FC êm, tới {int(100 * d)}% thì bám tải", E, d, A) for d in (0.5, 0.8, 1.0)] + [("bám tải, tới 50% thì FC êm", A, 0.5, E)]
    for ten_v, TF in (("trong vùng có số đo (thay FC ở 120% trở xuống)", (0.5, 0.75, 1.0, 1.2)), ("cho dùng FC tới 200% (ngoại suy)", (1.0, 1.2, 1.5, 2.0))):
        ra(f"\n{ten_v.upper()}: USD mỗi năm, lịch tốt nhất (ngưỡng FC %, pin %)")
        for ngay, tn in ((1.0, "1 chuyến/ngày"), (0.25, "4 chuyến/ngày"), (7.0, "1 chuyến/tuần")):
            for z in (1.0, 0.7, 0.5):
                o = []
                for ten, B, d, B2 in CB:
                    q = [(lt.vong_doi(B, lt.BO, ngay, f, b, 6000.0, z=z, doi=d, B2=B2), f, b) for f, b in itertools.product(TF, (10.0, 15.0, 20.0))]
                    q = min((k for k in q if k[0]), key=lambda k: k[0][0])
                    o.append(f"{ten} {q[0][0]:.0f} ({100 * q[1]:.0f}/{q[2]:.0f})")
                ra(f"  {tn}, z = {z}: " + " | ".join(o))
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", f"fc_gia_cham_dan_{lt.MUC}.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
