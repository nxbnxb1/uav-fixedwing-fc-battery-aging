"""Ảnh hưởng của mô hình nhiệt pin và R(T) (mo_hinh.md §5.3) lên một nhiệm vụ và lên lão hoá pin.

So sánh mô hình nhiệt (v0.4) với pin đẳng nhiệt ở nhiệt độ môi trường lúc cất cánh (cách của v0.3 / Q25).
Chạy: python scripts/nhiet_pin.py   → ket_qua/nhiet_pin.txt, ket_qua/nhiet_pin.png
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from uavsim import Params, Scenario, build_profile, System, run_mission, apply_aging, ems
from uavsim.atmosphere import isa

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
E = ems.LoadFollowing()
N_BLOCK = 100   # số nhiệm vụ giống nhau để so lão hoá

CASES = [
    ("2 h, ngày chuẩn, h = 8", {}, Scenario(t_cruise=2 * 3600)),
    ("3 h (hết H2, pin gánh cuối), h = 8", {}, Scenario(t_cruise=3 * 3600)),
    ("2 h, ngày nóng +15 K, h = 8", {}, Scenario(t_cruise=2 * 3600, dT=15.0)),
    ("2 h, gió cưỡng bức h = 48", {"batt.h": 48.0}, Scenario(t_cruise=2 * 3600)),
    ("2 h, có nhiệt thuận nghịch dU/dT = −1 mV/K", {"batt.dUdT": -1.0e-3}, Scenario(t_cruise=2 * 3600)),
]

lines = [f"Mô hình nhiệt pin §5.3, EMS bám tải. Lão hoá so sánh sau {N_BLOCK} nhiệm vụ giống nhau.",
         "Đẳng nhiệt = pin giữ ở nhiệt độ môi trường lúc cất cánh (như v0.3).", ""]
hdr = (f"{'trường hợp':44s} {'T_amb':>6s} {'T_max':>6s} {'T_cuối':>6s} {'T_eqS':>6s} {'T_eqR':>6s} "
       f"{'SOCmin':>6s} {'S_loss %':>17s} {'R_inc %':>17s}")
lines += [hdr, f"{'':44s} {'°C':>6s} {'°C':>6s} {'°C':>6s} {'°C':>6s} {'°C':>6s} {'':>6s} "
          f"{'nhiệt / đẳng nhiệt':>17s} {'nhiệt / đẳng nhiệt':>17s}"]
fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
for name, kw, sc in CASES:
    p = Params().with_(**{"bata.model": "CA15", **kw})   # giữ mô hình CA15 của §8.7; mô hình LCO xem tuoi_tho_pin.py
    prof = build_profile(p, sc)
    T_amb = isa(prof["z_msl"][0], sc.dT)[0]
    out, s = run_mission(System(p), prof, E)
    p_iso = p.with_(**{"batt.on": False, "bat.T_cell": T_amb})
    _, s_iso = run_mission(System(p_iso), prof, E, record=False)
    a, b = System(p), System(p_iso)
    apply_aging(a, s, N_BLOCK)
    apply_aging(b, s_iso, N_BLOCK)
    c = lambda T: T - 273.15
    lines.append(f"{name:44s} {c(T_amb):6.1f} {c(s['T_bat_max_K']):6.1f} {c(s['T_bat_end_K']):6.1f} "
                 f"{c(s['T_eq_S_K']):6.1f} {c(s['T_eq_R_K']):6.1f} {s['SOC_min']:6.3f} "
                 f"{a.bat_aging.S_loss:8.3f}/{b.bat_aging.S_loss:8.3f} {a.bat_aging.R_inc:8.3f}/{b.bat_aging.R_inc:8.3f}")
    t_min = out["t"] / 60
    ax[0].plot(t_min, out["T_bat"] - 273.15, label=name)
    ax[1].plot(t_min, out["I_bat"], lw=0.6)
ax[0].set_ylabel("Nhiệt độ pack (°C)")
ax[0].legend(fontsize=7)
ax[1].set_ylabel("Dòng pin (A)")
ax[1].set_xlabel("Thời gian (phút)")
fig.suptitle("Nhiệt độ pack pin theo mô hình một khối (mo_hinh §5.3)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "nhiet_pin.png"), dpi=130)
txt = "\n".join(lines)
open(os.path.join(OUT, "nhiet_pin.txt"), "w", encoding="utf-8").write(txt + "\n")
print(txt)
