"""Khớp đường OCV và dạng sụt áp của pin từ số đo trên cell LCO dạng túi 4,4 V ([Di18], CALCE), mo_hinh §5.2–5.3.

Đầu vào: ket_qua/dien_ap_pin_calce.csv và dien_ap_pin_lihv.csv (scripts/rut_dien_ap_pin.py). Trả lời ba câu hỏi:
 1. Phần chuyển điện tích có tỉ lệ thuận với dòng như code trước v1.0 không, hay theo Butler–Volmer?
 2. OCV của cell LCO sạc tới 4,35 V, suy từ cell 4,4 V.
 3. OCV và điện trở của cell LiHV cùng loại với pin máy bay, đo trực tiếp.
Kết quả: ket_qua/khop_dien_ap_pin.txt
"""
import csv
import os
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim.params import R_GAS  # noqa: E402
KQ = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
FA, L = 96485.0, []


def ra(s=""):
    print(s); L.append(s)


r = list(csv.reader(open(os.path.join(KQ, "dien_ap_pin_calce.csv"))))
soc = np.array([float(x[6:]) for x in r[0][9:]])
D = np.array([[float(x) for x in y] for y in r[1:]])
D = D[D[:, 2] == 0.025]                                           # sạc no (dòng cắt C/40)
T, I, V0, V120 = D[:, 0], D[:, 5], D[:, 4], D[:, 7]
do = V0 - V120


K_OCV = 0.37       # V/Ah, độ dốc OCV gần lúc đầy của chính cell này (mục B: (4,344 − 4,282) / 0,05 / 3,38 Ah). Đặt trước vì khi E_s = 0 thì không tách được khỏi R_s


def mh(p, bv, n):
    Rs, Es, Rc, Ec = p
    a = 1 / (T + 273.15) - 1 / 298.15
    rs, rc, v = Rs * np.exp(Es * 1e3 / R_GAS * a), Rc * np.exp(Ec * 1e3 / R_GAS * a), n * 2 * R_GAS * (T + 273.15) / FA
    return I * rs + (v * np.arcsinh(I * rc / v) if bv else I * rc) + K_OCV * I * 120 / 3600


ra("A. SỤT ÁP SAU 120 s XẢ TỪ TRẠNG THÁI SẠC NO, cell LCO 3,36 Ah 4,4 V còn mới, trung vị 21–24 lần xả mỗi điều kiện (mV)")
ra("   nhiệt độ, dòng: " + " ".join(f"{t:.0f}°C/{i / 3.26:.1f}C" for t, i in zip(T, I)))
ra("   đo            : " + " ".join(f"{1e3 * x:.0f}" for x in do))
kq = {}
for ten, bv, n in (("tỉ lệ thuận với dòng (trước v1.0)", False, 1), ("Butler–Volmer n = 1", True, 1), ("Butler–Volmer n = 2", True, 2), ("Butler–Volmer n = 4", True, 4)):
    tot = None
    for x0 in ([0.05, 6, 0.03, 60], [0.06, 10, 0.05, 40], [0.04, 3, 0.08, 50]):
        m = least_squares(lambda p: 1e3 * (mh(p, bv, n) - do), x0, bounds=([0, 0, 0, 0], [1, 60, 1, 200]))
        if tot is None or m.cost < tot.cost:
            tot = m
    p, e = tot.x, np.sqrt(np.mean(tot.fun ** 2))
    kq[ten] = e
    ra(f"   {ten:36s}: " + " ".join(f"{1e3 * x:.0f}" for x in mh(p, bv, n)) + f" | RMS {e:.1f} mV | R_s {1e3 * p[0]:.0f} mΩ (E {p[1]:.0f} kJ/mol), R_ct {1e3 * p[2]:.0f} mΩ (E {p[3]:.0f} kJ/mol) ở 25 °C")
ra("   Điện trở biểu kiến giảm khi dòng tăng, rõ nhất khi lạnh; dạng tỉ lệ thuận không tả được. [HP25] đo xung C/2–8C ở 5, 25, 40 °C trên cell khác cũng thấy vậy.")

ra("\nB. OCV THEO SOC: ngoại suy đường xả 0,7C, 1C, 2C về dòng 0 ở 45 và 60 °C (nhiệt độ có sụt áp nhỏ nhất và gần tuyến tính nhất)")
Ah = np.concatenate([np.arange(0.2, 0.5, 0.1), np.arange(0.5, 3.21, 0.125)])
O = {}
for t in (45, 60):
    V = []
    for y in D[D[:, 0] == t]:
        ok = np.isfinite(y[9:])
        V.append(np.interp(1 - Ah / y[6], soc[ok], y[9:][ok], left=np.nan, right=np.nan))
    V, i = np.array(V), I[D[:, 0] == t]
    o = []
    for j in range(len(Ah)):
        g = np.isfinite(V[:, j])
        o.append(np.polyfit(i[g], V[g, j], 1)[1] if g.sum() >= 2 else np.nan)
    O[t] = np.array(o)
tb = np.nanmean([O[45], O[60]], 0)
ra(f"   lệch giữa 45 và 60 °C: trung bình {1e3 * np.nanmean(O[60] - O[45]):+.0f} mV, lớn nhất {1e3 * np.nanmax(np.abs(O[60] - O[45])):.0f} mV")
g = np.isfinite(tb)
xAh, yV = np.concatenate([[0.0], Ah[g]]), np.concatenate([[V0[T >= 45].mean()], tb[g]])
Qd = D[(T == 60) & (I < 2.5)][0, 6]                               # dung lượng xả tới 3,0 V ở dòng nhỏ nhất, 60 °C
V_day = 4.35 - (4.40 - yV[0])                                     # điện áp nghỉ sau khi sạc tới 4,35 V, cùng độ hồi như khi sạc 4,40 V
Ah0 = np.interp(-V_day, -yV, xAh)
S = np.linspace(0, 1, 21)
q = Ah0 + (1 - S) * (Qd - Ah0)
v = np.interp(q, np.append(xAh, Qd), np.append(yV, 3.30))         # cuối dải lấy 3,30 V: ngoài vùng bay (SOC ≥ 0,2)
ra(f"   sạc 4,40 V nghỉ còn {yV[0]:.3f} V; sạc 4,35 V ước còn {V_day:.3f} V, ứng với {Ah0:.2f} Ah dưới mức đầy 4,40 V; dung lượng tới 3,0 V {Qd:.2f} Ah")
ra("   SOC : " + " ".join(f"{x:.2f}" for x in S))
ra("   OCV : " + " ".join(f"{x:.3f}" for x in v))
ra(f"   điện áp trung bình SOC 0,3–1: {np.trapezoid(v[6:], S[6:]) / 0.7:.3f} V (đường [CR06] trước v1.0: 3,884 V; tối đa 4,10 V)")
from uavsim.battery import OCV_LIHV  # noqa: E402
OD = np.array(OCV_LIHV)
ra(f"   lệch so với đường OCV đang dùng ([Me25], mục C), SOC 0,1–1: trung bình {1e3 * np.mean(v[2:] - OD[2:]):+.0f} mV, lớn nhất {1e3 * np.max(np.abs(v[2:] - OD[2:])):.0f} mV")

ra("\nC. CELL LiHV CÙNG LOẠI VỚI PIN MÁY BAY: Melasta SLPBA842124HV, LCO/graphite dạng túi 6,5 Ah, 4,35 V, xả 0,1C–9C, buồng khoảng 26 °C, cell mới ([Me25])")
r = list(csv.reader(open(os.path.join(KQ, "dien_ap_pin_lihv.csv"))))
M = np.array([[float(x) if x else np.nan for x in y[:11]] for y in r[1:]])
ra("   OCV theo SOC 0; 0,05; …; 1 (đường xả 0,1C): " + " ".join(f"{x:.3f}" for x in OD))
doc = (OD[-1] - OD[-3]) / 0.10 / 7.28                              # V mỗi Ah ở gần đầy
Ix, V0x, V10 = M[1:, 0], M[1:, 2], M[1:, 7]
R10 = (V0x - V10) / Ix - doc * 10 / 3600                           # trừ phần OCV giảm do xả 10 s
ra("   điện trở sau 10 s xả từ đầy, đã trừ phần OCV giảm: " + ", ".join(f"{i / 6.5:.1f}C {1e3 * x:.2f} mΩ" for i, x in zip(Ix, R10)))
ra(f"   quy về cell 32 Ah theo tỉ lệ dung lượng rồi nhân 6: {6e3 * R10[0] * 6.5 / 32:.1f} mΩ ở 1C, {6e3 * R10[-1] * 6.5 / 32:.1f} mΩ ở 9C, chưa kể dây, mối hàn, đầu nối")
for n in (1, 2, 4):
    vt = n * 2 * R_GAS * 299.5 / FA
    m = least_squares(lambda p: 1e3 * (p[0] + vt / Ix * np.arcsinh(Ix * p[1] / vt) - R10), [3e-3, 3e-3], bounds=(0, 0.02), x_scale=1e-3)
    ra(f"   Butler–Volmer n = {n}: R_s {1e3 * m.x[0]:.2f} mΩ, R_ct {1e3 * m.x[1]:.2f} mΩ, tỉ phần chuyển điện tích f_ct = {m.x[1] / m.x.sum():.2f}, lệch lớn nhất {np.max(np.abs(m.fun)):.2f} mΩ (ở 9C pin đã ấm lên một ít nên f_ct thật nhỏ hơn)")
open(os.path.join(KQ, "khop_dien_ap_pin.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
