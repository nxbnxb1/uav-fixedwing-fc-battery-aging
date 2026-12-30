"""Kiểm chứng mô hình theo mo_hinh.md §8: tái tạo Q25 Fig. 5, kiểm tra H₂, chạy nhiệm vụ chuẩn.

Chạy: python scripts/kiem_chung_q25.py   (ghi ket_qua/kiem_chung_q25.txt và .png)
"""
import builtins
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from uavsim import Params, Scenario, build_profile, System, run_mission, ems, aero
from uavsim.fuelcell import FuelCellStack, G_PER_AS

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
_L = []


def print(*a):
    """In ra màn hình và gom lại để lưu."""
    s = " ".join(map(str, a))
    builtins.print(s)
    _L.append(s)


from uavsim.params import Q25_SET  # noqa: E402
p = Params().with_(**Q25_SET)   # Q25 giả thiết pin đẳng nhiệt 25 °C

print("== 1. Tái tạo Q25 Fig. 5 (công suất đẩy, chưa cộng điện tử) ==")
fig5 = {"khoi_dong": (0.75, 1850), "cat_canh": (1.25, 4240), "hover": (1.0, 2850), "ha_canh": (0.6, 1380)}
for k, (tw, ref) in fig5.items():
    m = aero.P_vtol(p, tw)
    print(f"  {k:10s} T/W={tw:4.2f}  Fig.5 ≈ {ref:5d} W  mô hình {m:6.0f} W  sai số {100 * (m / ref - 1):+5.1f}%")
print(f"  hanh_trinh 21 m/s   Fig.5 ≈   690 W  mô hình {aero.P_cruise(p)[0]:6.0f} W (ràng buộc hiệu chỉnh C_D0)")
print(f"  C_D0 = {aero.CD0_from_cruise(p):.4f}, FM·η = {aero.FM_eta(p):.3f}, C_L,max = {p.plat.CL_max:.2f}")

print("\n== 2. Kiểm tra H₂ (§8.1) ==")
fc = FuelCellStack(p.with_(**{"fc.P_aux": 0.0}))
fc.build_table()
I = fc.current_for(690 / p.fc.eta_dc / 3)
rate = 3 * fc.p.n_cell * I * G_PER_AS * 60
print(f"  690 W trên bus, không P_aux: I = {I:.2f} A, V = {float(fc.V(I)):.2f} V, H₂ = {rate:.3f} g/min "
      f"→ 104 g đủ {104 / rate:.0f} phút")

print("\n== 3. Nhiệm vụ chuẩn 3 h, EMS bám tải ==")
cases = {
    "danh nghĩa (P_aux 10 W, điện tử 25 W)": p,
    "như Q25 (P_aux 0, điện tử 0)": p.with_(**{"fc.P_aux": 0.0, "aero.P_avionics": 0.0}),
}
res = {}
for name, pp in cases.items():
    prof = build_profile(pp, Scenario(ha_canh="Q25"))
    out, s = run_mission(System(pp), prof, ems.LoadFollowing(toc_do=1 / 30))
    res[name] = out
    he = s["t_h2_empty_s"]
    print(f"  {name}: H₂ {s['H2_g']:.1f} g, hết H₂ lúc {'—' if he is None else f'{he / 60:.0f} phút'}, "
          f"SOC cuối {s['SOC_end']:.3f}, vi phạm SOC_min: {bool(s['SOC_violation'])}, "
          f"ΔV_FC {s['fc_dV_uV']:.1f} µV/cell, dòng pin đỉnh {s['I_bat_peak_C']:.1f}C")
    print("    phân rã ΔV_FC:", {k: round(float(v), 3) for k, v in s["fc_breakdown_uV"].items()})

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    os.makedirs(OUT, exist_ok=True)
    fig, ax = plt.subplots(3, 2, figsize=(11, 8), sharex="col")
    for j, (name, out) in enumerate(res.items()):
        t = out["t"]
        a = ax[0, j]
        a.plot(t[:200], out["P_load"][:200], label="P_load")
        a.plot(t[:200], 0.97 * out["P_fc"][:200], label="η_dc·P_fc")
        a.plot(t[:200], out["P_bat"][:200], label="P_bat")
        a.set_title(name, fontsize=9)
        a.set_ylabel("W (200 s đầu)")
        a.legend(fontsize=7)
        ax[1, j].plot(t / 3600, out["soc"])
        ax[1, j].axhline(p.bat.SOC_min, ls="--", c="gray")
        ax[1, j].set_ylabel("SOC")
        ax[2, j].plot(t / 3600, out["h2"])
        ax[2, j].set_ylabel("H₂ đã dùng (g)")
        ax[2, j].set_xlabel("giờ")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "kiem_chung_q25.png"), dpi=110)
    print("\nĐã vẽ ket_qua/kiem_chung_q25.png")
except ImportError:
    print("(không có matplotlib, bỏ qua vẽ hình)")
open(os.path.join(OUT, "kiem_chung_q25.txt"), "w", encoding="utf-8").write("\n".join(_L).strip() + "\n")
