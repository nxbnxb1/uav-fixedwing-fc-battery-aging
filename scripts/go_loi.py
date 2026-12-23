import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from uavsim import *
from uavsim.do_muc_gia import *
from uavsim.do_muc_gia import _ke_hoach
P = Params()
h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0))
for x, s in ((0.0, 0.0), (0.6, 5.0), (1.0, 10.0), (1.2, 10.0), (1.5, 15.0)):
    y = System(P); y.fc_dV = x * P.fca.dV_EoL
    y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = 0.8 * y.fc_dV, s, 5 * s
    Pm, Q, Rb = P_max_fc(P, y.fc_dV, y.fc_kho), y.bat_aging.Q(), y.bat_aging.R()
    S1, tb, T = _ke_hoach(P, h, Q, Pm)
    Pp, L, bay, E = P_pin_theo_chuyen(P, h, Q, Pm, bien=0.0, R=Rb)
    S, bay2 = du_tru(P, h, Q, Pm, bien=0.0, R=Rb)
    print(f"x={x} s={s}: P_max {Pm:.0f} W ({100 * (Pm / P_max_fc(P, 0, 0) - 1):.0f}%), sụt định mức {y.dV_dinh_muc / 1e3:.0f} mV | S1 {S1:.3f} tải {tb:.0f} T {T:.3f} | E*: {Pp:.0f} W {bay} E {E:.0f} | E: chừa {S:.3f} {bay2}")
    for ten, e in (("A", ems.LoadFollowing()), ("E*", ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=L)), ("E", ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=S))):
        t0 = time.time(); o, r = run_mission(y, h, e); t0 = time.time() - t0
        i = np.flatnonzero(h["phase"] == "hanh_trinh")
        print(f"    {ten:2s} SOC vào hành trình {o['soc'][i[0]]:.3f}, giữa {o['soc'][i[len(i)//2]]:.3f}, cuối {o['soc'][i[-1]]:.3f}, lúc hạ {r['SOC_ha']:.3f}, cuối {r['SOC_end']:.3f} | P_pin tb nửa đầu {o['P_bat'][i[:len(i)//2]].mean():.0f}, nửa sau {o['P_bat'][i[len(i)//2:]].mean():.0f} | V cất {r['V_cat_min']/6:.2f} hạ {r['V_ha_min']/6:.2f} | H2 {r['H2_g']:.1f} | đỉnh {r['I_bat_peak_C']:.2f}C | {t0:.2f} s")
