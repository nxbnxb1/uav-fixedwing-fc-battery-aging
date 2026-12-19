"""Kiểm tra mô hình khớp mo_hinh.md + kiểm tra Siêu tụ, lão hoá [CA15] miền cao, Dryden >=1000 ft và EMS thích nghi.
Chạy: python -m pytest tests
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import pytest
from uavsim import Params, Scenario, FadeScenario, build_profile, System, run_mission, ems, aero
from uavsim.atmosphere import isa, DrydenGust, dryden_low_alt
from uavsim.fuelcell import FuelCellStack, FCDegradation, G_PER_AS
from uavsim.battery import v_oc_cell, ca15_aC, BatDegradation, wang2011_qloss, BatteryPack, arrhenius_T_eq
from uavsim.supercap import SuperCapPack, SCDegradation
from uavsim.sim import apply_aging

P = Params()


def test_isa():
    T, p, rho = isa(0)
    assert (T, p) == (288.15, 101325.0) and abs(rho - 1.225) < 1e-3
    assert abs(isa(1000)[2] - 1.1117) < 1e-3


def test_aero_q25():
    assert abs(aero.CD0_from_cruise(P) - 0.049) < 0.001
    assert abs(aero.P_cruise(P)[0] - 690) < 1e-6
    assert abs(aero.FM_eta(P) - 0.657) < 0.002
    assert abs(aero.P_vtol(P, 0.75) - 1851) < 1
    assert abs(aero.P_vtol(P, 1.25) - 3983) < 1
    assert abs(P.plat.CL_max - 1.57) < 0.01


def test_cd0_table():
    for e, eta, ref in ((0.60, 0.60, 0.045), (0.77, 0.60, 0.052), (0.70, 0.70, 0.062)):
        assert abs(aero.CD0_from_cruise(P.with_(**{"aero.e": e, "aero.eta_cr": eta})) - ref) < 0.0011


def test_turn_needs_more_power():
    P0 = aero.P_cruise(P)[0]
    P30 = aero.P_cruise(P, psi_dot=math.radians(10))[0]
    assert P30 > P0


def test_polarization_and_h2():
    fc = FuelCellStack(P.with_(**{"fc.P_aux": 0.0}))
    assert abs(fc.build_table() - 289) < 1.5
    I = fc.current_for(237)
    assert abs(I - 9.03) < 0.05 and abs(float(fc.V(I)) - 26.25) < 0.05
    assert abs(G_PER_AS * 60 - 6.27e-4) < 1e-6
    assert abs(3 * 40 * I * G_PER_AS * 60 - 0.68) < 0.01


def test_altitude_lowers_voltage():
    fc = FuelCellStack(P)
    assert float(fc.V(8.0, isa(1000)[1])) < float(fc.V(8.0))


def test_fc_aging_chen2015_eq3():
    d = FCDegradation(P)
    d.start()
    d.t_low, d.t_high = 13 / 60, 14 / 60
    d.sum_dP = 56 * 2 * P.fc.P_rated
    assert abs(d.dV() - 41.44) < 0.01


def test_fc_aging_kw_mode_is_about_650x_smaller():
    a = FCDegradation(P)
    b = FCDegradation(P.with_(**{"fca.chg_mode": "kW"}))
    a.sum_dP = b.sum_dP = 600.0
    assert 600 < a.chg_term() / b.chg_term() < 700


def test_battery_ocv_and_current():
    assert abs(v_oc_cell(1.0) - 4.10) < 0.01
    b = BatteryPack(P)
    I, ok = b.current_for(1000.0)
    assert ok and abs(b.V_oc() * I - b.R * I * I - 1000) < 1e-6


def test_ca15_magnitude_and_high_soc_clamp():
    d = BatDegradation(P)
    d.apply_mission(1000.0, 0.3, 1.0, 0.0)
    d2 = BatDegradation(P)
    for _ in range(10):
        d2.apply_mission(100.0, 0.3, 1.0, 0.0)
    assert abs(d.S_loss - d2.S_loss) < 1e-9
    assert ca15_aC(1.0, 0.3) == pytest.approx(558.2, abs=0.1)
    assert d.R() > P.bat.R0 and d.Q() < P.bat.Q0

    # Đảm bảo chuyến bay nông (SOC_min=0.90) không bị nổ đa thức bậc 5.45 ở ca15_aR
    d_shallow = BatDegradation(P)
    d_shallow.apply_mission(100.0, 0.90, 0.5, 0.5)
    d_edge = BatDegradation(P)
    d_edge.apply_mission(100.0, 0.45, 0.5, 0.5)
    assert d_shallow.R_inc == pytest.approx(d_edge.R_inc, rel=1e-9)


def test_wang_increases_with_ah():
    assert wang2011_qloss(2000, 1.0) > wang2011_qloss(1000, 1.0) > 0


def test_dryden_sigma_low_and_high_alt():
    h = 100.0
    _, _, _, su, _, sw = dryden_low_alt(h, 7.7)
    g = DrydenGust(h, 7.7, 21.0, 0.05, seed=1)
    x = np.array([g.step() for _ in range(40000)])
    assert abs(x[:, 0].std() / su - 1) < 0.15
    assert abs(x[:, 2].std() / sw - 1) < 0.15

    # Độ cao >= 1000 ft (400 m và 800 m) phải chạy được không lỗi
    prof = build_profile(P, Scenario(t_cruise=120.0, h_cruise=500.0, u20=7.7))
    assert len(prof["P_load"]) > 120


def test_mission_energy_balance():
    prof = build_profile(P, Scenario(t_cruise=600))
    out, s = run_mission(System(P), prof, ems.LoadFollowing())
    assert np.allclose(out["P_load"], P.fc.eta_dc * out["P_fc"] + out["P_bat"])
    assert s["H2_g"] > 0 and 0 < s["SOC_end"] <= 1


def test_R_T_factor():
    b = BatteryPack(P, T_amb=298.15)
    assert abs(b.R - P.bat.R0) < 1e-12
    b.T = 303.15
    assert abs(b.R / P.bat.R0 - 0.848) < 0.005
    b.T = 288.15
    assert abs(b.R / P.bat.R0 - 1.596) < 0.01
    off = BatteryPack(P.with_(**{"batt.on": False}), T_amb=320.0)
    off.T = 330.0
    assert off.R == P.bat.R0


def test_thermal_adiabatic_and_steady():
    pa = P.with_(**{"batt.h": 0.0})
    b = BatteryPack(pa, T_amb=298.15)
    I, dt = 100.0, 1.0
    E = 0.0
    for _ in range(60):
        E += b.heat(I) * dt
        b.step_thermal(I, 298.15, dt)
    assert abs((b.T - 298.15) - E / (pa.batt.m * pa.batt.cp)) < 1e-9
    b2 = BatteryPack(P, T_amb=298.15)
    for _ in range(200000):
        b2.step_thermal(33.0, 298.15, 1.0)
    assert abs(b2.heat(33.0) - P.batt.h * P.batt.A * (b2.T - 298.15)) < 1e-3


def test_arrhenius_T_eq():
    assert abs(arrhenius_T_eq([1, 1], [300.0, 300.0], 50000) - 300.0) < 1e-9
    Te = arrhenius_T_eq([1, 1], [300.0, 310.0], 50000)
    assert 305.0 < Te < 310.0


def test_mission_heats_battery_and_ages_faster():
    prof = build_profile(P, Scenario(t_cruise=1200))
    _, s_on = run_mission(System(P), prof, ems.LoadFollowing(), record=False)
    T_amb = isa(prof["z_msl"][0])[0]
    assert s_on["T_bat_max_K"] > T_amb + 0.5
    Poff = P.with_(**{"batt.on": False, "bat.T_cell": T_amb})
    _, s_off = run_mission(System(Poff), prof, ems.LoadFollowing(), record=False)
    sa, sb = System(P), System(Poff)
    apply_aging(sa, s_on, 100)
    apply_aging(sb, s_off, 100)
    assert sa.bat_aging.R_inc > sb.bat_aging.R_inc


# ---- Kiểm tra Siêu tụ + HESS 3 nguồn + Điều khiển thích nghi ----

def test_supercap_limits_and_aging():
    sc = SuperCapPack(P, T_amb=298.15)
    V0 = sc.V_oc
    p_bus, I, sat = sc.step_power(500.0, 1.0)
    assert not sat and p_bus > 0 and I > 0 and sc.V_oc < V0
    deg = SCDegradation(P)
    h_eff = deg.stress_step(sc.V_oc, 50.0, 313.15, 60.0)
    deg.apply_stress(h_eff)
    assert deg.C() < P.sc.C0 and deg.R() > P.sc.R0 and deg.SOH < 1.0


def test_hess_3source_energy_balance_and_adaptive_ems():
    prof = build_profile(P, Scenario(t_cruise=600.0, h_cruise=400.0, u20=10.0))
    fade = FadeScenario(start_frac=0.1, fc_health_drop=0.10, bat_r_mult_extra=1.0, sc_r_mult_extra=0.3)

    out_rb, s_rb = run_mission(System(P), prof, ems.RuleBasedHESS(), fade=fade)
    out_ad, s_ad = run_mission(System(P), prof, ems.AdaptiveHealthEMS(), fade=fade)
    out_ob, s_ob = run_mission(System(P), prof, ems.AdaptiveHealthEMS(use_observer=True), fade=fade)

    for out in (out_rb, out_ad, out_ob):
        assert np.allclose(out["P_load"], P.fc.eta_dc * out["P_fc"] + out["P_bat"] + out["P_sc"], atol=1e-4)

    # Bộ thích nghi phải giảm dòng đỉnh pin hoặc giữ dòng đỉnh thấp hơn đáng kể khi pin yếu/nóng
    assert s_ad["I_bat_peak_C"] <= s_rb["I_bat_peak_C"]
    assert s_ob["H2_g"] > 0 and s_ad["SOC_min"] >= 0.25
