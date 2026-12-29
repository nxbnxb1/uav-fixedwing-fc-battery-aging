"""So mô hình lão hoá FC và siêu tụ với số đo trên đúng loại linh kiện (mo_hinh §5.4, §6.1).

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
from uavsim.fuelcell import FCDegradation, FuelCellStack  # noqa: E402
from uavsim.params import FC_SETS  # noqa: E402
from uavsim.supercap import rate_SoA  # noqa: E402

L = []


def ra(s=""):
    print(s); L.append(s)


def sut(p, ca, n=40):
    """mV/cell mô hình cho ở ĐÚNG mức tải của phép đo. ca = (số lần khởi động, giờ chạy ở 20 °C, giờ ở 30 °C, ngày lịch, lần đổi tải đầy, I/I_max khi đo)."""
    n_ss, h20, h30, ngay, n_chg, x = ca
    d = FCDegradation(p)
    tong = 0.0
    for h, T in ((h20, 20.0), (h30, 30.0)):
        if h:
            d.reset_counters(); d.T_amb_C = T
            f = h / (h20 + h30)
            d.N_ss = n_ss * f; d.sum_dP = 2 * p.fc.P_rated * n_chg * f
            d.t_high = h
            tong += d.dV()
    if not (h20 + h30):
        d.N_ss = n_ss; tong += d.dV()
    s = FuelCellStack(p)
    kho = p.fca.v_ngay * ngay
    s.dV_cell_uV, s.dV_kho_uV = tong + kho, kho
    I = x * p.fc.I_max
    return float(s.V0(I) - s.V(I)) / n * 1e3


ra("A. FUEL CELL: sụt điện áp mỗi cell (mV), tính ở đúng mức tải của từng phép đo (I/I_max trong ngoặc vuông)")
ra("   Quy đổi mức tải: theo dòng / dòng lớn nhất; [Vi20] không cho dòng lớn nhất nên lấy theo điện áp cell 0,70 V, [Pa21] theo cả hai cách ra 0,87–0,88")
SETS = [k for k in FC_SETS if k != "cu"]
ra(f"{'phép thử':74s} {'đo':>12s} " + " ".join(f"{k:>15s}" for k in SETS))
CA = [("[Vi20] 1291 lần × 4 h ở định mức, 1000 h ở 30 °C, khoảng 365 ngày (dùng để khớp) [0,49]", "67 (54)", (1291, 4165, 1000, 365, 1291, 0.49)),
      ("[Zh14] cất 24 °C 1660 ngày, vừa lấy ra, trung bình 3–5 A (dùng để khớp) [0,57]", "152", (0, 0, 0, 1660, 0, 4 / 7)),
      ("[Zh14] như trên, sau 6 tuần chạy phục hồi (dùng để khớp) [0,57]", "102", (0, 0, 0, 1660, 0, 4 / 7)),
      ("[Pa21] cất 20 °C 2 năm, đo sau 3 lần chạy phục hồi (KHÔNG dùng để khớp) [0,87]", "73", (0, 0, 0, 745, 0, 65 / 75)),
      ("[HNEI10] chạy đều 317 h, stack UAV làm mát nước [0,6]", "không thấy", (1, 317, 0, 14, 1, 0.6)),
      ("[Lu20] trên 74,6 h, trên 107 lần bật/tắt, quá tải, thiếu khí [1]", "118", (107, 74.6, 0, 0, 107, 1.0))]
for ten, do, ca in CA:
    ra(f"{ten:74s} {do:>12s} " + " ".join(f"{sut(Params().with_(**FC_SETS[k]), ca):15.1f}" for k in SETS))
ra("  [Vi20]: 67 = 13 µV/h × 5165 h (gồm cả cú sụt do ngắt khẩn cấp); 54 = 11 µV/h × khoảng 4950 h, trước cú ngắt.")
ra("  Bộ chuẩn đoán đúng [Pa21] (stack Ballard khác hãng, không dùng để khớp) khi so cùng mức tải và cùng trạng thái đã phục hồi. Bộ vua_ra_kho đoán cao gấp đôi.")
G = {"vừa lấy ra": (98, 126, 198, 198, 228, 296, 459, 871), "sau phục hồi": (68, 48, 110, 123, 168, 193, 228, 419)}
ra("  [Zh14] Table 1 (µV/h của CẢ STACK 63 cell; tóm tắt của bài ghi nhầm là mỗi cell) × 39840 h / 63, mV/cell ở 0–7 A: " + "; ".join(f"{k} " + ", ".join(f"{a * 39840 / 63e3:.0f}" for a in v) for k, v in G.items()))
g = np.interp(65 / 75 * 7, range(8), G["sau phục hồi"]) * 39840 / 63e3
ra(f"  Cùng mức tải 0,87: [Pa21] 73 mV sau 745 ngày, [Zh14] {g:.0f} mV sau 1660 ngày → số mũ theo thời gian {np.log(g / 73.4) / np.log(1660 / 745):.2f}, tức gần tuyến tính.")
ra("  Công suất cực đại mất đi sau 1660 ngày cất (đo [Zh14]: vừa lấy ra 42%, sau phục hồi 29%):")
for ten, bo in (("vừa lấy ra", "vua_ra_kho"), ("sau phục hồi", "chuan")):
    kq = []
    for co_g in (True, False):
        p = Params().with_(**{**FC_SETS[bo], "fc.P_aux": 0.0, "fc.V_min": 0.0, **({} if co_g else {"fca.g_kho": ()})})
        s_ = FuelCellStack(p); P0_ = s_.build_table()
        s_.dV_cell_uV = s_.dV_kho_uV = 1660 * p.fca.v_ngay
        kq.append(100 * (1 - s_.build_table() / P0_))
    ra(f"    {ten}: mô hình sụt theo dòng {kq[0]:.0f}%, trừ đều mọi dòng {kq[1]:.0f}%")
ra("  Tắt máy không kiểm soát, [Yo24] Fig. 1 (đọc trên hình, sai số khoảng ±10 mV), µV mỗi lần bật/tắt:")
for ten, dV, n in (("tải không đổi, lần 200 tới 1600", 115.0, 1400), ("tải không đổi, lần 200 tới 1800", 197.0, 1600), ("tải đổi kiểu bay drone, lần 200 tới 1000", 77.0, 800)):
    ra(f"    {ten}: {1e3 * dV / n:.0f}")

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
# Phần chữ của [Ko10] (mục 3 và kết luận) ghi khoảng 1600 h cho 2,5 V, 70 °C, khác điểm khoảng 2500 h trên Fig. 9 của chính bài đó: tính cả hai
X[(X[:, 0] == 2.5) & (X[:, 1] == 70), 2] = 1600
s = least_squares(f, [7, 10, 0.1])
b = [np.exp(s.x[0] - (T - 65) / s.x[1] * np.log(2) - (2.52 - 2.7) / s.x[2] * np.log(2)) / 8766 for T in (25, 40)]
ra(f"  Nếu lấy 1600 h (phần chữ của bài) cho 2,5 V, 70 °C: ở điều kiện đó [Kv15] lệch {1 / rate_SoA(sc, 2.5, 70) / 1600:.2f} lần; khớp lại 8 điểm thì tuổi thọ khi giữ 2,52 V còn {b[0]:.1f} năm ở 25 °C, {b[1]:.1f} năm ở 40 °C")
open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "kiem_lao_hoa_fc_sieu_tu.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
