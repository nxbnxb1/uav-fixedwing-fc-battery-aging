"""Khớp mô hình lão hoá pin LCO/graphite dạng túi với dữ liệu mở (mo_hinh §6.3).

Dữ liệu: ket_qua/du_lieu_pin_*.csv (rút bằng scripts/rut_du_lieu_pin.py).
  A. Cất kho (CALCE PLN, 1,5 Ah, 4,2 V): q_cal = kc·exp(−E/R·(1/T−1/298,15))·exp(b·(SOC−0,5))·t^z   (t: ngày, q: %)
  B. Chu kỳ đầy (CALCE DOE, 3,36 Ah, 4,4 V): q_cyc = k(T)·C^g·h^(cắt C/40)·N^z trước điểm gãy; k(T) cho từng nhiệt độ,
     KHÔNG ép theo Arrhenius vì Diao 2018 cho thấy nó không khớp trên 10–60 °C
  C. Sạc xả nông (CALCE PL, 1,5 Ah): so với chu kỳ đầy ở cùng số chu kỳ đầy tương đương (EFC), sau khi trừ phần cất kho
  D. Điện trở theo mức mất dung lượng
  E. Kiểm tra độc lập: cell LiPo 22 Ah (Politecnico di Torino), KHÔNG dùng để khớp
"""
import csv, datetime as dt, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import least_squares

G = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
RG = 8.314462618
L = []


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s); L.append(s)


def doc(t):
    with open(os.path.join(G, t), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fnum(x):
    try:
        return float(x)
    except ValueError:
        return np.nan


# ---------- A. cất kho ----------
rows = []
for r in doc("du_lieu_pin_calce_cat_kho.csv"):
    q0 = fnum(r["Q0_bang"])
    if r["loai"] != "Q" or r["lo_do"] == "0" or not q0 > 1.3:
        continue
    d = (dt.date.fromisoformat(r["ngay"]) - dt.date(2014, 10, 30)).days      # đo ban đầu 21/10–07/11/2014 (sai số ±9 ngày)
    q = 100 * (1 - float(r["gia_tri"]) / q0)
    rows.append((float(r["T_C"]), float(r["SOC"]) / 100, d, q, r["chu_ky_do"]))
A = np.array([x[:4] for x in rows])
ok = (np.abs(A[:, 3]) < 60) & (A[:, 1] > 0) & (A[:, 0] >= 25) & ~((A[:, 0] == 50) & (A[:, 1] == 1) & (A[:, 2] > 60))
B = A[ok]


def cal(p, T, soc, t):
    return p[0] * np.exp(-p[1] * 1e3 / RG * (1 / (T + 273.15) - 1 / 298.15)) * np.exp(p[2] * (soc - 0.5)) * (t / 100) ** p[3]


def khop(f, x0, **k):
    s = least_squares(f, x0, loss="soft_l1", **k)
    cov = np.linalg.pinv(s.jac.T @ s.jac) * 2 * s.cost / max(len(s.fun) - len(s.x), 1)
    return s.x, np.sqrt(np.diag(cov))


pc, ec = khop(lambda p: cal(p, B[:, 0], B[:, 1], B[:, 2]) + p[4] - B[:, 3], [2, 30, 0.5, 0.7, 0])
res = cal(pc, B[:, 0], B[:, 1], B[:, 2]) + pc[4] - B[:, 3]
P("A. CẤT KHO (PLN,", len(B), "điểm, 25 và 50 °C, SOC 50 và 100%)")
P(f"   kc = {pc[0]:.3f} ± {ec[0]:.3f} % sau 100 ngày ở 25 °C, SOC 50%;  E_a = {pc[1]:.1f} ± {ec[1]:.1f} kJ/mol;  b = {pc[2]:.2f} ± {ec[2]:.2f};"
  f"  z = {pc[3]:.2f} ± {ec[3]:.2f};  bù gốc = {pc[4]:.2f} %;  RMSE = {np.sqrt(np.mean(res**2)):.2f} %")
for T in (25, 50):
    for s in (0.5, 1.0):
        m = (A[:, 0] == T) & (A[:, 1] == s)
        P(f"   {T} °C, SOC {s:.0%}: đo " + ", ".join(f"{int(t)}d {np.median(A[m & (np.abs(A[:, 2] - t) < 12), 3]):.1f}" for t in (50, 95, 120, 160, 215, 250) if (m & (np.abs(A[:, 2] - t) < 12)).any())
          + " | mô hình 250d " + f"{cal(pc, T, s, 250) + pc[4]:.1f}")
m = (A[:, 1] == 0) & (A[:, 0] == 25)
P(f"   25 °C, SOC 0%: thay đổi {np.median(A[m, 3]):.1f}% (dung lượng gần như không giảm; không dùng để khớp)")
for z in (0.5, 0.75, 1.0):
    q, _ = khop(lambda p: cal([p[0], p[1], p[2], z], B[:, 0], B[:, 1], B[:, 2]) + p[3] - B[:, 3], [2, 30, 0.5, 0])
    rr = cal([*q[:3], z], B[:, 0], B[:, 1], B[:, 2]) + q[3] - B[:, 3]
    n = lambda s: (max(20 - 0, 0) / cal([*q[:3], z], 25, s, 100)) ** (1 / z) * 100 / 365
    P(f"   nếu ép z = {z}: kc = {q[0]:.3f}, E_a = {q[1]:.1f} kJ/mol, b = {q[2]:.2f}, bù gốc {q[3]:.2f}%; RMSE {np.sqrt(np.mean(rr**2)):.2f}%; mất 20% ở 25 °C sau {n(0.5):.1f} năm (SOC 50%), {n(1.0):.1f} năm (SOC 100%) [NGOẠI SUY từ 8 tháng]")

# ---------- B. chu kỳ đầy ----------
D = {}
RD = {}
for r in doc("du_lieu_pin_calce.csv"):
    k = (int(r["dieu_kien"]), int(r["cell"]))
    D.setdefault(k, {})[int(r["chu_ky"])] = float(r["Q_Ah"])
    RD.setdefault(k, {})[int(r["chu_ky"])] = fnum(r["R_120s_mOhm"])
TT, CC, HH = (lambda d: (10, 25, 45, 60)[(d - 1) // 6]), (lambda d: (0.7, 1, 2)[((d - 1) % 6) // 2]), (lambda d: (d - 1) % 2)
Q0 = np.median([v[0] for v in D.values() if 0 in v])
pts = []
for (dk, c), v in D.items():
    q0 = v.get(0, Q0)
    for n, q in v.items():
        if n > 0 and not (dk == 21 and n == 450):          # điều kiện 21, chu kỳ 450: file gốc ghi nhầm (dung lượng tăng vọt)
            pts.append((dk, n, 100 * (1 - q / q0)))
E = np.array(pts)
Q_KHOP = 10.0
tr = (E[:, 2] < Q_KHOP) & (E[:, 2] > -1)
F = E[tr]
iT = np.searchsorted([10, 25, 45, 60], [TT(int(d)) for d in F[:, 0]])
lC = np.log([CC(int(d)) for d in F[:, 0]]); hh = np.array([HH(int(d)) for d in F[:, 0]])


def cyc(p, i, lc, h, N):
    return p[i] * np.exp(p[4] * lc) * p[5] ** h * (N / 100) ** p[6]


pb, eb = khop(lambda p: cyc(np.asarray(p), iT, lC, hh, F[:, 1]) - F[:, 2], [2, 2, 3, 6, 0, 1.2, 0.6])
rs = cyc(pb, iT, lC, hh, F[:, 1]) - F[:, 2]
P(f"\nB. CHU KỲ ĐẦY (DOE, {len(F)} điểm của {len(D)} cell, chỉ phần mất < {Q_KHOP:.0f}%), Q0 = {Q0:.3f} Ah")
P("   k(T) sau 100 chu kỳ, 1C, cắt C/5: " + ", ".join(f"{T} °C {pb[i]:.2f} ± {eb[i]:.2f}%" for i, T in enumerate((10, 25, 45, 60))))
P(f"   mũ theo tốc độ xả g = {pb[4]:.2f} ± {eb[4]:.2f};  hệ số khi sạc tới C/40 thay vì C/5: {pb[5]:.2f} ± {eb[5]:.2f};  z = {pb[6]:.2f} ± {eb[6]:.2f};  RMSE = {np.sqrt(np.mean(rs**2)):.2f}%")
P("   Điểm gãy: mức mất dung lượng (trung vị) khi đo được cao hơn mô hình 1,5 lần:")
qk = []
for dk in range(1, 25):
    ns = sorted({int(n) for d, n, _ in E if d == dk})
    med = [(n, np.median(E[(E[:, 0] == dk) & (E[:, 1] == n), 2])) for n in ns]
    pre = [cyc(pb, (dk - 1) // 6, np.log(CC(dk)), HH(dk), n) for n in ns]
    g = [i for i in range(len(ns)) if med[i][1] > 1.5 * pre[i] and med[i][1] > 5]
    if g and g[0] > 0:
        i = g[0]
        s1 = (med[i][1] - med[i - 1][1]) / (med[i][0] - med[i - 1][0])
        s0 = (pre[i] - pre[i - 1]) / (med[i][0] - med[i - 1][0])
        qk.append(med[i - 1][1])
        P(f"     điều kiện {dk:2d} ({TT(dk)} °C, {CC(dk)}C): gãy giữa chu kỳ {med[i-1][0]} ({med[i-1][1]:.1f}%) và {med[i][0]} ({med[i][1]:.1f}%), sau đó nhanh gấp {s1/s0:.0f} lần")
P(f"   Mức mất ngay trước điểm gãy: trung vị {np.median(qk):.1f}%, từ {min(qk):.1f}% đến {max(qk):.1f}%. Ở 10 và 25 °C chưa gãy trong 700 chu kỳ.")

# ---------- C. sạc xả nông ----------
P("\nC. SẠC XẢ NÔNG (PL, 25 °C, 1,5 Ah, 4,2 V)")
cells = {}
for r in doc("du_lieu_pin_calce_xa_nong.csv"):
    q = fnum(r["Q_do_Ah"])
    if q == q:
        cells.setdefault((r["SOC_dong"], r["cell"]), []).append((fnum(r["Ah_xa_truoc"]), int(r["chu_ky_truoc"]), q, dt.datetime.strptime(r["ngay"], "%B %d, %Y")))
tb = {}
for (w, c), v in cells.items():
    v = v[1:]                                                # mốc gốc = phép đo thứ hai (cùng quy trình với các lần sau)
    lo, hi = (float(x) / 100 for x in w.split("_")[0].split("-"))
    q0, t0, a0 = v[0][2], v[0][3], v[0][0]
    # Ah bị thiếu ở các đoạn "Data Missing": bù theo số chu kỳ × độ rộng SOC
    efc = [(x[1] - v[0][1]) * (hi - lo) for x in v]
    q = [100 * (1 - x[2] / q0) for x in v]
    day = [(x[3] - t0).days for x in v]
    for e, qq, d in zip(efc, q, day):
        tb.setdefault(w, []).append((e, qq, d, cal(pc, 25, (lo + hi) / 2, max(d, 0)) if d > 0 else 0.0))
P("   vùng SOC        EFC   ngày   mất đo   phần cất kho (A)   phần chu kỳ")
full = np.array(tb["0-100_HalfC"])
for w, v in tb.items():
    v = np.array(v)
    for muc in (200, 390):
        s = v[np.abs(v[:, 0] - muc) < 40]
        if len(s):
            P(f"   {w:12s} {s[:, 0].mean():6.0f} {s[:, 2].mean():6.0f} {s[:, 1].mean():8.1f} {s[:, 3].mean():12.1f} {s[:, 1].mean() - s[:, 3].mean():16.1f}")

# ---------- D. điện trở ----------
P("\nD. ĐIỆN TRỞ THEO MỨC MẤT DUNG LƯỢNG (R đo sau khoảng 120 s xả 0,7C; gồm một phần sụt OCV nên là cận dưới)")
R0 = np.nanmedian([v[50] for k, v in RD.items() if 50 in v and TT(k[0]) == 10])
al = []
for T in (10, 25, 45, 60):
    x, y = [], []
    for k, v in D.items():
        if TT(k[0]) != T:
            continue
        for n, q in v.items():
            rr, ql = RD[k].get(n, np.nan), 100 * (1 - q / v.get(0, Q0))
            if n > 0 and rr == rr and 2 < ql < 15:
                x.append(ql); y.append(100 * (rr / 92.0 - 1))
    x, y = np.array(x), np.array(y)
    a = np.median(y / x); al.append(a)
    P(f"   {T} °C: tăng {a:.1f}% điện trở cho mỗi 1% mất dung lượng (tứ phân vị {np.percentile(y/x,25):.1f}–{np.percentile(y/x,75):.1f}; n = {len(x)})")

# ---------- E. kiểm tra độc lập ----------
P("\nE. KIỂM TRA TRÊN CELL KHÁC: LiPo LCO 22 Ah, 4,2 V, xả 1C, sạc C/2, khoảng 24 °C (phần dung lượng không dùng để khớp; tốc độ tăng điện trở và điểm gãy thì có dùng để chọn hệ số)")
cyA = [10, 20, 30, 52, 73] + list(range(100, 1126, 25)); cyA = cyA[:47]
qa = {}
for r in doc("du_lieu_pin_polito_dung_luong.csv"):
    if r["toc_do"] == "1C" and 15 < float(r["Q_Ah"]) < 23:
        qa.setdefault(int(r["rpt"]), []).append(float(r["Q_Ah"]))
n = np.array([cyA[i] for i in sorted(qa)]); q = np.array([np.median(qa[i]) for i in sorted(qa)])
qq0 = np.median(q[:4]); ql = 100 * (1 - q / qq0)
i25 = 1
for nn in (100, 300, 500, 700, 900, 1000, 1050, 1125):
    j = np.argmin(np.abs(n - nn))
    d = nn * 3.3 / 24
    a, b = cyc(pb, i25, 0.0, 0, nn), cal(pc, 25, 0.5, d)
    ca = 0.0
    P(f"   chu kỳ {n[j]:4d}: đo {ql[j]:5.1f}% | mô hình chu kỳ {a:4.1f}% (đã gồm thời gian của phép thử DOE)")
cyB = [50, 100, 150, 200, 250, 300, 400, 500, 600, 700, 800, 900, 950, 1000, 1050, 1100, 1125]
rb = {}
for r in doc("du_lieu_pin_polito_dien_tro.csv"):
    rb.setdefault(int(r["rpt_B"]), []).append(fnum(r["R_9s_mOhm"]))
P("   Điện trở 9 s (mΩ, trung vị theo SOC): " + ", ".join(f"{cyB[k]}: {np.nanmedian(v):.1f}" for k, v in sorted(rb.items())))
rm = {cyB[k]: np.nanmedian(v) for k, v in rb.items()}
R0t = np.median([rm[c] for c in (50, 100, 150, 200)])
tt = [(np.interp(c, n, ql), 100 * (r / R0t - 1)) for c, r in sorted(rm.items())]
tt = np.array([b / a for a, b in tt if 2 < a < 15])
P(f"   Điện trở tăng cho mỗi 1% dung lượng mất (cùng cách tính với mục D, mức mất 2–15%): trung vị {np.median(tt):.1f}%, tứ phân vị {np.percentile(tt, 25):.1f}–{np.percentile(tt, 75):.1f}, từ {tt.min():.1f} tới {tt.max():.1f}; n = {len(tt)}, một cell")

fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
for T, s, c in ((25, .5, "C0"), (25, 1, "C1"), (50, .5, "C2"), (50, 1, "C3")):
    m = (A[:, 0] == T) & (A[:, 1] == s)
    ax[0].plot(A[m, 2], A[m, 3], ".", color=c, ms=4); t = np.linspace(1, 255, 50)
    if not (T == 50 and s == 1): ax[0].plot(t, cal(pc, T, s, t) + pc[4], color=c, label=f"{T} °C, SOC {s:.0%}")
    else: ax[0].plot([], [], color=c, label="50 °C, SOC 100% (hỏng)")
ax[0].set(xlabel="Ngày cất kho", ylabel="Mất dung lượng (%)", ylim=(-2, 20), title="Cất kho (CALCE PLN)"); ax[0].legend(fontsize=8)
for i, (T, c) in enumerate(((10, "C0"), (25, "C1"), (45, "C2"), (60, "C3"))):
    m = np.array([TT(int(d)) == T and CC(int(d)) == 1 and HH(int(d)) == 0 for d in E[:, 0]])
    ax[1].plot(E[m, 1], E[m, 2], ".", color=c, ms=4); N = np.linspace(1, 700, 80)
    ax[1].plot(N, cyc(pb, i, 0, 0, N), color=c, label=f"{T} °C")
ax[1].set(xlabel="Chu kỳ đầy", ylim=(-1, 30), title="Chu kỳ đầy 1C (CALCE DOE, 4,4 V)"); ax[1].legend(fontsize=8)
N = np.linspace(1, 1125, 100)
ax[2].plot(n, ql, "k.", label="đo, LiPo 22 Ah"); ax[2].plot(N, cyc(pb, 1, 0, 0, N), "C1", label="mô hình 25 °C (không khớp vào đây)")
ax[2].set(xlabel="Chu kỳ đầy", ylim=(-1, 30), title="Kiểm tra độc lập (Torino)"); ax[2].legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(G, "khop_lao_hoa_pin.png"), dpi=130)
open(os.path.join(G, "khop_lao_hoa_pin.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
