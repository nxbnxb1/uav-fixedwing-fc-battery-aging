"""So mô hình lão hoá pin của mình (mo_hinh §6.3) với mô hình của chính tác giả bộ dữ liệu [DOE]: [Di19b] Diao, Saxena, Pecht 2019, Eq. 6 và Table 3.

Chỉ cần ket_qua/du_lieu_pin_calce.csv (bảng rút gọn đã lưu), không tải gì thêm.
[Di19b]: mất dung lượng = K1·N^b1 + K2·N^b2, xả 0,7C, sạc tới khi dòng còn C/40. Table 3 in b1 = 0,774; Fig. 7(b) của bài (K1·N^b1 ở N = 1000) và số đo ứng với khoảng 0,714.
K2, b2 in trong Table 3 cũng không cho lại Fig. 7(c) của chính bài, nên mức mất 20% của [Di19b] đọc thẳng từ đường khớp ở Fig. 7(a), không tính từ bảng.
Mô hình của mình khớp với điều kiện sạc tới C/5; sạc tới C/40 thì nhân 1,22 (khop_lao_hoa_pin.txt mục B).
"""
import csv
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np  # noqa: E402
from uavsim import Params  # noqa: E402
from chung import KQ, Ghi  # noqa: E402

K1 = {10: 7.25e-4, 25: 1.0e-3, 45: 1.6e-3, 60: 2.3e-3}                   # 🟢 [Di19b] Table 3
K2 = {10: 4.98e-59, 25: 2.68e-44, 45: 1.17e-24, 60: 7.78e-15}
B2 = {10: 18.14, 25: 13.83, 45: 8.09, 60: 3.78}
B1_BANG, B1_HINH = 0.774, 0.714                                          # số in trong Table 3; số suy từ Fig. 7(b)
MUC20_HINH = {10: 1210, 25: 1030, 45: 615, 60: 150}                      # 🟢 chu kỳ mà đường khớp ở Fig. 7(a) cắt mức 0,8; sai số đọc khoảng ±15
KEM_C40 = 1.22                                                           # khop_lao_hoa_pin.txt mục B
CAP = {10: (1, 2), 25: (7, 8), 45: (13, 14), 60: (19, 20)}               # điều kiện 0,7C: (sạc tới C/5, sạc tới C/40), Table 2 của bài


def bai_goc(T, N, b1):
    return 100 * (K1[T] * N ** b1 + K2[T] * N ** B2[T])


def cua_minh(a, T, N, he=1.0):
    q = he * float(np.interp(T, a.T_cyc, a.k_cyc)) * (N / 100) ** a.z_cyc
    return q + (a.m_knee - 1) * np.maximum(q - a.q_knee, 0.0)


def doc():
    D = {}
    for r in csv.DictReader(open(os.path.join(KQ, "du_lieu_pin_calce.csv"), encoding="utf-8")):
        D.setdefault(int(r["dieu_kien"]), {}).setdefault(int(r["cell"]), {})[int(r["chu_ky"])] = float(r["Q_Ah"])
    ra = {}
    for dk, cac_cell in D.items():
        z = {}
        for v in cac_cell.values():
            if 0 not in v:                                               # vài cell không có lần đo ban đầu
                continue
            for n, q in v.items():
                if n > 0:
                    z.setdefault(n, []).append(100 * (1 - q / v[0]))
        ra[dk] = {n: float(np.median(z[n])) for n in sorted(z)}
    return ra


def main():
    ra = Ghi("doi_chieu_bai_goc_pin")
    a, M = Params().bata, doc()
    ra("Mất dung lượng (%), cell LCO/graphite dạng túi 3,36 Ah, 4,4 V, xả 0,7C, sạc tới C/40. Đo = trung vị các cell của từng điều kiện")
    for T, (_, dk) in CAP.items():
        ra(f"\n{T} °C (điều kiện {dk})")
        for n in (100, 200, 300, 400, 500, 550):
            if n in M[dk]:
                ra(f"   chu kỳ {n}: đo {M[dk][n]:5.1f} | [Di19b] với b1 = 0,714: {bai_goc(T, n, B1_HINH):5.1f}, với b1 = 0,774 như in trong Table 3: {bai_goc(T, n, B1_BANG):5.1f}"
                   f" | của mình × 1,22: {cua_minh(a, T, n, KEM_C40):5.1f}")
    ra("   (Ở 60 °C số hạng hai tính theo K2, b2 của Table 3 gần bằng 0, trong khi Fig. 7(c) cho khoảng 0,14 ở chu kỳ 150: cột [Di19b] ở 60 °C không dùng được.)")
    ra("\nSố chu kỳ tới khi mất 20% dung lượng (sau 550–750 chu kỳ là ngoại suy, trừ 45 và 60 °C)")
    N = np.arange(50, 4000)

    def toi(y, muc):
        return int(N[np.argmax(y >= muc)])
    for T in CAP:
        b, m40, m5 = bai_goc(T, N, B1_HINH), cua_minh(a, T, N, KEM_C40), cua_minh(a, T, N)
        ra(f"   {T} °C: [Di19b] đọc từ Fig. 7(a): khoảng {MUC20_HINH[T]} (nếu tính bằng K2, b2 in trong Table 3 thì ra {toi(b, 20)}) | của mình, sạc tới C/40: {toi(m40, 20)}; sạc tới C/5: {toi(m5, 20)}")
    ra("\nSạc tới C/40 mất nhiều hơn sạc tới C/5, ở chu kỳ 500 (điểm %, xả 0,7C)")
    for T in (10, 25, 45):
        d5, d40 = CAP[T]
        ra(f"   {T} °C: {M[d40][500] - M[d5][500]:.2f}")
    ra.luu()


if __name__ == "__main__":
    main()
