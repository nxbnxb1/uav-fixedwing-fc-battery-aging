"""So mô hình lão hoá FC và siêu tụ với số đo trên đúng loại linh kiện (mo_hinh §8.9).

FC: [Vi20] hệ hở catốt 1 kW, 5165 h; [Pa21] Ballard hở catốt, cất kho 2 năm; [Zh14] Horizon H-300 63 cell hở catốt, cất kho 4,5 năm; [Yo24] Horizon 12 W hở catốt, bật/tắt không purge;
    [Lu20] stack làm mát khí 40 cell, dùng quá mức; [HNEI10] stack UAV Ion Tiger (làm mát nước).
Siêu tụ: [Ko10] Fig. 9, BCAP0350, thời gian tới khi mất 20% điện dung.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np  # noqa: E402
from scipy.optimize import least_squares  # noqa: E402
from uavsim import Params  # noqa: E402
from uavsim.fuelcell import FCDegradation  # noqa: E402
from uavsim.params import FC_SETS  # noqa: E402
from uavsim.supercap import rate_SoA  # noqa: E402

L = []


def ra(s=""):
    print(s); L.append(s)


def fc(p, n_ss, gio, ngay, P=300.0, n_chg=0.0):
    d = FCDegradation(p)
    d.N_ss = n_ss
    d.step(P, 0.0, gio * 3600)
    d.sum_dP = 2 * 300.0 * n_chg
    return (d.dV() + p.fca.v_ngay * ngay) / 1e3


ra("A. FUEL CELL: sụt điện áp mỗi cell (mV) tại dòng định mức")
ra(f"{'phép thử':62s} {'đo':>10s} " + " ".join(f"{k:>14s}" for k in FC_SETS))
CA = [("[Vi20] 1291 lần × 4 h ở định mức, khoảng 365 ngày", "67 (55)", (1291, 5165, 365, 300.0, 1291)),
      ("[Pa21] cất ở 20 °C hai năm (khoảng 760 ngày), không chạy", "73", (0, 0, 760, 0.0, 0)),
      ("[Zh14] cất ở 24 °C 1660 ngày, vừa lấy ra, trung bình 3–5 A", "152", (0, 0, 1660, 0.0, 0)),
      ("[Zh14] như trên, sau 6 tuần chạy phục hồi", "102", (0, 0, 1660, 0.0, 0)),
      ("[HNEI10] chạy đều 317 h, stack UAV làm mát nước", "không thấy", (1, 317, 14, 200.0, 1)),
      ("[Lu20] 74,6 h, 107 lần bật/tắt, quá tải, thiếu khí", "118", (107, 74.6, 0, 300.0, 107)),
      ("[Yo24] CC: từ lần 200 tới 1600, 0,18 A/cm², không purge", "115", (1400, 117, 12, 300.0, 1400)),
      ("[Yo24] CC: từ lần 200 tới 1800", "197", (1600, 133, 14, 300.0, 1600)),
      ("[Yo24] LC (kiểu bay drone): từ lần 200 tới 1000", "77", (800, 16, 3, 200.0, 800 * 18))]
for ten, do, a in CA:
    ra(f"{ten:62s} {do:>10s} " + " ".join(f"{fc(Params().with_(**s), *a):14.1f}" for s in FC_SETS.values()))
ra("  [Vi20]: 67 = 13 µV/h × 5165 h; 55 = 11 µV/h × 4950 h, trước khi hệ bị ngắt khẩn cấp.")
ra("  [Zh14]: Table 1 (µV/h của CẢ STACK 63 cell; tóm tắt của bài ghi nhầm là mỗi cell) × 39840 h / 63. Từng dòng, mV/cell:")
ra("    " + ", ".join(f"{i} A: {a * 39840 / 63e3:.0f}/{b * 39840 / 63e3:.0f}" for i, (a, b) in enumerate(zip((98, 126, 198, 198, 228, 296, 459, 871), (68, 48, 110, 123, 168, 193, 228, 419)))) + "  (vừa lấy ra / sau phục hồi)")
from uavsim.fuelcell import FuelCellStack  # noqa: E402
ra("  Công suất cực đại sau 1660 ngày cất, so với lúc mới (đo [Zh14]: vừa lấy ra −42%, sau phục hồi −29%):")
for ten, bo in (("vừa lấy ra", "co_cat_giu"), ("sau phục hồi", "cat_giu_phuc_hoi")):
    kq = []
    for g in (True, False):
        p = Params().with_(**{**FC_SETS[bo], "fc.P_aux": 0.0, **({} if g else {"fca.g_kho": ()})})
        s = FuelCellStack(p); P0_ = s.build_table()
        s.dV_cell_uV = s.dV_kho_uV = 1660 * p.fca.v_ngay
        kq.append(100 * (s.build_table() / P0_ - 1))
    ra(f"    {ten}: mô hình sụt theo dòng {kq[0]:.0f}%, mô hình trừ đều (trước v0.12) {kq[1]:.0f}%")
ra("  [Lu20]: (25,071 − 20,355) V / 40 cell. [Yo24]: đọc trên Fig. 1, sai số đọc khoảng ±10 mV.")
ra("  Mô hình khớp hệ được điều khiển đúng; thấp hơn nhiều khi bật/tắt không kiểm soát:")
for ten, dV, n in (("[Yo24] CC tới lần 1600", 115.0, 1400), ("[Yo24] CC tới lần 1800", 197.0, 1600), ("[Yo24] LC tới lần 1000", 77.0, 800)):
    ra(f"    {ten}: {1e3 * dV / n:.0f} µV mỗi lần bật/tắt")

ra("\nB. SIÊU TỤ BCAP0350 ([Ko10] Fig. 9, giờ tới khi mất 20% điện dung)")
D = [(2.5, 30, 1e5, True), (3.3, 30, 180, False), (3.5, 30, 100, False), (2.8, 50, 2000, False), (3.0, 50, 500, False),
     (3.2, 50, 100, False), (2.5, 70, 2500, False), (3.0, 70, 150, False), (2.5, 85, 400, False)]
sc = Params().sc
r = []
for V, T, h, ng in D:
    m = 1 / rate_SoA(sc, V, T)
    if not ng:
        r.append(m / h)
    ra(f"  {V:.1f} V, {T} °C: đo {h:7.0f} h{' (tác giả ngoại suy)' if ng else ''} | [Kv15] {m:8.0f} h | tỉ số {m / h:.2f}")
ra(f"  Trung bình nhân của tỉ số (không tính điểm ngoại suy): {np.exp(np.mean(np.log(r))):.2f}")
X = np.array([d[:3] for d in D if not d[3]], float)
f = lambda p: p[0] - (X[:, 1] - 65) / p[1] * np.log(2) - (X[:, 0] - 2.7) / p[2] * np.log(2) - np.log(X[:, 2])
s = least_squares(f, [7, 10, 0.1])
ra(f"  Khớp riêng cho 8 điểm đo: T_ref = {np.exp(s.x[0]):.0f} h (2,7 V, 65 °C), θ0 = {s.x[1]:.1f} K, V0 = {1e3 * s.x[2]:.0f} mV, lệch trung bình {np.exp(np.sqrt(np.mean(s.fun**2))):.2f} lần")
for V, T in ((2.52, 25), (2.52, 40), (2.3, 25)):
    b = np.exp(s.x[0] - (T - 65) / s.x[1] * np.log(2) - (V - 2.7) / s.x[2] * np.log(2)) / 8766
    ra(f"  Tuổi thọ khi giữ {V:.2f} V, {T} °C: [Kv15] {1 / rate_SoA(sc, V, T) / 8766:5.1f} năm | khớp [Ko10] {b:5.1f} năm")
open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "kiem_lao_hoa_fc_sieu_tu.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
