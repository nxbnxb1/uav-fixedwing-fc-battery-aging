"""Bay thử một nhiệm vụ ở nhiều mức lão hoá cho sẵn của FC và pin, xem chuyến bay thay đổi thế nào.

Mức lão hoá được đặt thẳng (không chạy hàng nghìn nhiệm vụ), tính theo phần trăm ngưỡng hết tuổi thọ hiện dùng:
  FC: ΔV_cell / dV_EoL (dV_EoL = 59,5 mV/cell, mo_hinh §6.1)
  pin: mất dung lượng S_loss (EoL 20%) và tăng điện trở R_inc (chưa có ngưỡng EoL có nguồn, §6.2)
Mục đích: kiểm tra mô hình ghép có cho kết quả hợp lý không, và lão hoá làm thay đổi gì khi bay
(câu hỏi nghiên cứu 1). Đây chưa phải kiểm chứng với số đo: mô hình lão hoá chưa đúng linh kiện (issue #1).

Chạy: python scripts/bay_thu_lao_hoa.py   → ket_qua/bay_thu_lao_hoa.txt, ket_qua/bay_thu_lao_hoa.png
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from uavsim import Params, Scenario, build_profile, System, run_mission, ems
from uavsim.fuelcell import FuelCellStack

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
E = ems.LoadFollowing()
from uavsim.params import FC_SETS  # noqa: E402
P = Params().with_(**FC_SETS["cu"])   # mức già đặt sẵn; cột ΔV giữ mô hình trước v0.8

# (tên, phần FC đã dùng so với EoL, S_loss %, R_inc %)
STATES = [
    ("mới", 0.0, 0.0, 0.0),
    ("FC 50% EoL", 0.5, 0.0, 0.0),
    ("FC 100% EoL", 1.0, 0.0, 0.0),
    ("FC 150% EoL", 1.5, 0.0, 0.0),
    ("pin −10% Q", 0.0, 10.0, 0.0),
    ("pin −20% Q", 0.0, 20.0, 0.0),
    ("pin R ×2", 0.0, 0.0, 100.0),
    ("pin −20% Q, R ×2", 0.0, 20.0, 100.0),
    ("cả hai EoL (FC 100%, pin −20% Q, R ×2)", 1.0, 20.0, 100.0),
]
MISSIONS = [
    ("2 h, ngày chuẩn", Scenario(t_cruise=2 * 3600)),
    ("2 h, ngày nóng +15 K", Scenario(t_cruise=2 * 3600, dT=15.0)),
    ("2 h, hành trình 1000 m", Scenario(t_cruise=2 * 3600, h_cruise=1000.0)),
    ("3 h, ngày chuẩn", Scenario(t_cruise=3 * 3600)),
]


def make_system(fc_frac, s_loss, r_inc):
    s = System(P)
    s.fc_dV = fc_frac * P.fca.dV_EoL
    s.bat_aging.S_loss = s_loss
    s.bat_aging.R_inc = r_inc
    return s


def fc_pmax_sea_level(fc_frac):
    st = FuelCellStack(P)
    st.dV_cell_uV = fc_frac * P.fca.dV_EoL
    st.build_table()
    return st.P_net_max


lines = ["Bay thử ở các mức lão hoá cho sẵn. EMS bám tải. Mỗi dòng là một nhiệm vụ.",
         "Pmax_FC: công suất net tối đa mỗi stack ở mực nước biển. Hết H2: phút hết H2 (— = không hết).",
         "t_thiếu: thời gian pin không cấp đủ công suất (s). VTOL_maxC: dòng pin lớn nhất (C, theo dung lượng còn lại).",
         "V/cell: điện áp pin thấp nhất mỗi cell khi có tải. Mốc 3,0 V/cell chỉ để đánh dấu (⚪ chưa có ngưỡng cắt có nguồn",
         "cho pack Tattu HV). SOC_min < 0,30 là vi phạm giới hạn §5.2.", ""]
hdr = (f"{'nhiệm vụ':24s} {'trạng thái':40s} {'Pmax_FC':>7s} {'H2 g':>6s} {'hết H2':>6s} {'SOC_min':>7s} "
       f"{'SOC_end':>7s} {'V/cell':>8s} {'maxC':>5s} {'T_max':>6s} {'t_thiếu':>7s} {'ΔV µV':>7s}  đánh giá")
lines.append(hdr)
traces = {}
for mname, sc in MISSIONS:
    prof = build_profile(P, sc)
    for sname, fcf, sl, ri in STATES:
        sys_ = make_system(fcf, sl, ri)
        out, s = run_mission(sys_, prof, E)
        pmax = fc_pmax_sea_level(fcf)
        empty = "—" if s["t_h2_empty_s"] is None else f"{s['t_h2_empty_s'] / 60:.0f}"
        bad = []
        if s["t_bat_infeasible_s"] > 0:
            bad.append("pin không cấp đủ công suất")
        if s["t_bat_empty_s"] > 0:
            bad.append(f"pin cạn {s['t_bat_empty_s'] / 60:.0f} phút")
        if s["V_bat_min"] / P.bat.n_series < 3.0:
            bad.append("V/cell < 3,0")
        if s["SOC_violation"]:
            bad.append("SOC < 0,30")
        if s["t_h2_empty_s"] is not None:
            bad.append("hết H2")
        verdict = "đạt" if not bad else ", ".join(bad)
        lines.append(f"{mname:24s} {sname:40s} {pmax:7.0f} {s['H2_g']:6.1f} {empty:>6s} {s['SOC_min']:7.3f} "
                     f"{s['SOC_end']:7.3f} {s['V_bat_min'] / P.bat.n_series:8.2f} {s['I_bat_peak_C']:5.2f} "
                     f"{s['T_bat_max_K'] - 273.15:6.1f} {s['t_bat_infeasible_s']:7.0f} {s['fc_dV_uV']:7.2f}  {verdict}")
        if mname.startswith("2 h, ngày chuẩn"):
            traces[sname] = out
    lines.append("")

fig, ax = plt.subplots(3, 1, figsize=(9, 9), sharex=True)
for sname in ("mới", "FC 100% EoL", "FC 150% EoL", "pin −20% Q, R ×2", "cả hai EoL (FC 100%, pin −20% Q, R ×2)"):
    o = traces[sname]
    t = o["t"] / 60
    ax[0].plot(t, o["P_fc"], lw=0.8, label=sname)
    ax[1].plot(t, o["soc"], lw=0.8)
    ax[2].plot(t, o["V_bat"], lw=0.8)
ax[0].set_ylabel("P_FC tổng (W)")
ax[0].legend(fontsize=7)
ax[1].set_ylabel("SOC pin")
ax[2].set_ylabel("Điện áp pin (V)")
ax[2].set_xlabel("Thời gian (phút)")
fig.suptitle("Bay thử 2 h, ngày chuẩn, ở các mức lão hoá (EMS bám tải)")
fig.tight_layout()
fig.savefig(os.path.join(OUT, "bay_thu_lao_hoa.png"), dpi=130)
txt = "\n".join(lines)
open(os.path.join(OUT, "bay_thu_lao_hoa.txt"), "w", encoding="utf-8").write(txt + "\n")
print(txt)
