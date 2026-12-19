"""Thí nghiệm so sánh EMS 3 nguồn (FC + Pin + Siêu tụ): Không thích nghi vs Thích nghi khi suy giảm hiệu suất.

Kiểm tra 3 kịch bản:
  1) Hệ mới (SOH = 100%) có gió rối Dryden (u20 = 10 m/s) ở độ cao 400 m.
  2) Hệ đã lão hoá sẵn (FC sụt áp 60% EoL, R_bat tăng +80%, R_sc tăng +40%).
  3) Suy giảm tiến triển NGAY TRONG CHUYẾN BAY (FadeScenario).

Chạy: python scripts/so_sanh_thich_nghi.py  → ket_qua/so_sanh_thich_nghi.txt, ket_qua/so_sanh_thich_nghi.png
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from uavsim import Params, Scenario, FadeScenario, build_profile, System, run_mission, ems

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
os.makedirs(OUT, exist_ok=True)

p = Params()
sc = Scenario(t_cruise=1800.0, h_cruise=400.0, u20=10.0, seed=7)
prof = build_profile(p, sc)


def make_aged_system():
    s = System(p)
    s.fc_dV = 0.60 * p.fca.dV_EoL      # FC mất 60% quỹ SOH
    s.bat_aging.S_loss = 10.0          # Pin mất 10% dung lượng
    s.bat_aging.R_inc = 80.0           # Pin tăng +80% điện trở nội
    s.sc_aging.C_loss = 8.0            # SC giảm 8% điện dung
    s.sc_aging.R_inc = 40.0            # SC tăng +40% ESR
    return s


fade_cfg = FadeScenario(
    start_frac=0.10,
    fc_health_drop=0.10,
    bat_r_mult_extra=1.00,
    sc_r_mult_extra=0.35,
    sc_c_drop=0.10,
)

EXPERIMENTS = [
    ("1. Hệ mới (100% SOH)", System(p), None),
    ("2. Hệ đã suy giảm (Pin +80% R, FC 40% SOH)", make_aged_system(), None),
    ("3. Suy giảm trực tiếp khi bay (FadeScenario)", System(p), fade_cfg),
]

CONTROLLERS = [
    ("RuleBased (không thích nghi)", lambda: ems.RuleBasedHESS()),
    ("Adaptive (biết SOH thực)", lambda: ems.AdaptiveHealthEMS(use_observer=False)),
    ("Adaptive (Observer V-I)", lambda: ems.AdaptiveHealthEMS(use_observer=True)),
]

lines = ["SO SÁNH HIỆU NĂNG EMS 3 NGUỒN (FC + PIN + SIÊU TỤ) KHI SUY GIẢM HIỆU SUẤT", ""]
hdr = (f"{'Kịch bản / Bộ điều khiển':42s} {'H2(g)':>6s} {'η_FC':>6s} {'ΔV_FC':>7s} "
       f"{'I_bat_pk':>8s} {'T_bat_max':>9s} {'SOC_min':>8s} {'Unmet(Wh)':>9s}")
lines.append(hdr)

fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
plot_data = {}

for exp_name, sys_init, fade in EXPERIMENTS:
    lines.append(f"\n--- {exp_name} ---")
    for ctrl_name, ctrl_fn in CONTROLLERS:
        out, s = run_mission(sys_init, prof, ctrl_fn(), record=True, online_aging=True, fade=fade)
        lines.append(
            f"  {ctrl_name:40s} {s['H2_g']:6.2f} {s['eta_fc_mean']*100:5.1f}% {s['fc_dV_uV']:7.2f} "
            f"{s['I_bat_peak_C']:7.2f}C {s['T_bat_max_K']-273.15:8.2f}°C {s['SOC_min']:8.3f} {s['E_unmet_Wh']:9.3f}"
        )
        if exp_name.startswith("3.") and "Observer" not in ctrl_name:
            plot_data[ctrl_name] = out

t_min = prof["t"] / 60.0
axes[0].plot(t_min, prof["P_load"], color="black", lw=0.7, alpha=0.5, label="P_load")
for cname, out in plot_data.items():
    axes[0].plot(t_min, out["P_fc"], lw=1.1, label=f"P_fc ({cname})")
    axes[1].plot(t_min, out["P_sc"], lw=0.8, alpha=0.85, label=f"P_sc ({cname})")
    axes[2].plot(t_min, out["I_bat"], lw=0.8, alpha=0.85, label=f"I_bat ({cname})")

axes[0].set_ylabel("Công suất FC / Tải (W)")
axes[0].legend(fontsize=7)
axes[1].set_ylabel("Công suất Siêu tụ (W)")
axes[1].legend(fontsize=7)
axes[2].set_ylabel("Dòng Pin (A)")
axes[2].set_xlabel("Thời gian bay (phút)")
axes[2].legend(fontsize=7)
fig.suptitle("So sánh RuleBased vs AdaptiveHealthEMS khi suy giảm hiệu suất trong khi bay")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "so_sanh_thich_nghi.png"), dpi=130)

txt = "\n".join(lines)
with open(os.path.join(OUT, "so_sanh_thich_nghi.txt"), "w", encoding="utf-8") as fp:
    fp.write(txt + "\n")
print(txt)
