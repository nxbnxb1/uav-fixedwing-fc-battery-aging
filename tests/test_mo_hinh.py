"""Kiểm tra mô hình khớp các số đã kiểm chứng trong mo_hinh.md. Chạy: python -m pytest tests"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import pytest
from uavsim import Params, Scenario, build_profile, System, run_mission, ems, aero
from uavsim.atmosphere import isa, DrydenGust, dryden_low_alt
from uavsim.fuelcell import FuelCellStack, FCDegradation, G_PER_AS
from uavsim.battery import v_oc_cell, ca15_aC, BatDegradation, wang2011_qloss, BatteryPack, arrhenius_T_eq
from uavsim.sim import apply_aging

P = Params()


def test_isa():
    T, p, rho = isa(0)
    assert (T, p) == (288.15, 101325.0) and abs(rho - 1.225) < 1e-3
    assert abs(isa(1000)[2] - 1.1117) < 1e-3       # bảng [US76]: 1,1117 kg/m³ ở 1000 m


def test_aero_q25():
    assert abs(aero.CD0_from_cruise(P) - 0.049) < 0.001                 # §3
    assert abs(aero.P_cruise(P)[0] - 690) < 1e-6
    assert abs(aero.FM_eta(P) - 0.657) < 0.002                          # §4
    assert abs(aero.P_vtol(P, 0.75) - 1851) < 1                         # §4 bảng sai số
    assert abs(aero.P_vtol(P, 1.25) - 3983) < 1
    assert abs(P.plat.CL_max - 1.57) < 0.01


def test_cd0_table():                                                   # §3 bảng C_D0
    for e, eta, ref in ((0.60, 0.60, 0.045), (0.77, 0.60, 0.052), (0.70, 0.70, 0.062)):
        assert abs(aero.CD0_from_cruise(P.with_(**{"aero.e": e, "aero.eta_cr": eta})) - ref) < 0.0011


def test_turn_needs_more_power():
    P0 = aero.P_cruise(P)[0]
    P30 = aero.P_cruise(P, psi_dot=math.radians(10))[0]
    assert P30 > P0


def test_polarization_and_h2():
    fc = FuelCellStack(P.with_(**{"fc.P_aux": 0.0}))
    assert abs(fc.build_table() - 289) < 1.5                            # §5.1: P_max ≈ 289 W
    I = fc.current_for(237)
    assert abs(I - 9.03) < 0.05 and abs(float(fc.V(I)) - 26.25) < 0.05  # §8.2
    assert abs(G_PER_AS * 60 - 6.27e-4) < 1e-6
    assert abs(3 * 40 * I * G_PER_AS * 60 - 0.68) < 0.01


def test_altitude_lowers_voltage():
    fc = FuelCellStack(P)
    assert float(fc.V(8.0, isa(1000)[1])) < float(fc.V(8.0))


def test_fc_aging_chen2015_eq3():
    """[8] Eq. 3: 1 start-stop + 13 phút idle + 56 chu kỳ chuyển tải + 14 phút tải cao = 41,44 µV."""
    d = FCDegradation(P)
    d.start()
    d.t_low, d.t_high = 13 / 60, 14 / 60
    d.sum_dP = 56 * 2 * P.fc.P_rated
    assert abs(d.dV() - 41.44) < 0.01


def test_fc_aging_kw_mode_is_about_650x_smaller():                            # §6.1
    a = FCDegradation(P)
    b = FCDegradation(P.with_(**{"fca.chg_mode": "kW"}))
    a.sum_dP = b.sum_dP = 600.0
    assert 600 < a.chg_term() / b.chg_term() < 700   # 634 với 0,0441 của [15], 667 với 0,04185 của [Hu20]


def test_battery_ocv_and_current():
    assert abs(v_oc_cell(1.0) - 4.10) < 0.01
    from uavsim.battery import BatteryPack
    b = BatteryPack(P)
    I, ok = b.current_for(1000.0)
    assert ok and abs(b.V_oc() * I - b.R * I * I - 1000) < 1e-6


def test_ca15_magnitude():
    d = BatDegradation(P)
    d.apply_mission(1000.0, 0.3, 1.0, 0.0)
    d2 = BatDegradation(P)
    for _ in range(10):
        d2.apply_mission(100.0, 0.3, 1.0, 0.0)
    assert abs(d.S_loss - d2.S_loss) < 1e-9                             # cộng dồn theo Ah tương đương
    assert ca15_aC(1.0, 0.3) == pytest.approx(558.2, abs=0.1)
    assert d.R() > P.bat.R0 and d.Q() < P.bat.Q0


def test_wang_increases_with_ah():
    assert wang2011_qloss(2000, 1.0) > wang2011_qloss(1000, 1.0) > 0


def test_dryden_sigma():
    h = 100.0
    _, _, _, su, _, sw = dryden_low_alt(h, 7.7)
    g = DrydenGust(h, 7.7, 21.0, 0.05, seed=1)
    x = np.array([g.step() for _ in range(40000)])
    assert abs(x[:, 0].std() / su - 1) < 0.15
    assert abs(x[:, 2].std() / sw - 1) < 0.15


def test_mission_energy_balance():
    prof = build_profile(P, Scenario(t_cruise=600))
    out, s = run_mission(System(P), prof, ems.LoadFollowing())
    assert np.allclose(out["P_load"], P.fc.eta_dc * out["P_fc"] + out["P_bat"])
    assert s["H2_g"] > 0 and 0 < s["SOC_end"] <= 1


# ---- §5.3 mô hình nhiệt pin và R(T) ----

def test_R_T_factor():
    b = BatteryPack(P, T_amb=298.15)
    assert abs(b.R - P.bat.R0) < 1e-12                 # tại T_ref: R = R0
    b.T = 303.15
    assert abs(b.R / P.bat.R0 - 0.848) < 0.005         # +5 K, f_ct 0,36 (mo_hinh §5.3)
    b.T = 288.15
    assert abs(b.R / P.bat.R0 - 1.596) < 0.01          # −10 K
    off = BatteryPack(P.with_(**{"batt.on": False}), T_amb=320.0)
    off.T = 330.0
    assert off.R == P.bat.R0                           # tắt nhiệt: R hằng như v0.3


def test_thermal_adiabatic_and_steady():
    pa = P.with_(**{"batt.h": 0.0})
    b = BatteryPack(pa, T_amb=298.15)
    I, dt = 100.0, 1.0
    E = 0.0
    for _ in range(60):
        E += b.heat(I) * dt
        b.step_thermal(I, 298.15, dt)
    assert abs((b.T - 298.15) - E / (pa.batt.m * pa.batt.cp)) < 1e-9   # đoạn nhiệt: ΔT = ∫Q/(m·c_p)
    b2 = BatteryPack(P, T_amb=298.15)
    for _ in range(200000):                            # chạy rất lâu tới trạng thái dừng
        b2.step_thermal(33.0, 298.15, 1.0)
    assert abs(b2.heat(33.0) - P.batt.h * P.batt.A * (b2.T - 298.15)) < 1e-3


def test_arrhenius_T_eq():
    assert abs(arrhenius_T_eq([1, 1], [300.0, 300.0], 50000) - 300.0) < 1e-9
    Te = arrhenius_T_eq([1, 1], [300.0, 310.0], 50000)
    assert 305.0 < Te < 310.0                          # nghiêng về phía nóng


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
    assert sa.bat_aging.R_inc > sb.bat_aging.R_inc     # nóng lên → điện trở tăng nhanh hơn ([CA15])


def test_ca15_clamp_high_soc_min():
    """SOC_min ngoài miền [CA15] (0,25–0,45) phải cho cùng kết quả với biên, không ngoại suy."""
    d_hi = BatDegradation(P); d_hi.apply_mission(100.0, 0.94, 0.5, 0.5)
    d_edge = BatDegradation(P); d_edge.apply_mission(100.0, 0.45, 0.5, 0.5)
    assert d_hi.R_inc == pytest.approx(d_edge.R_inc, rel=1e-12)
    assert d_hi.S_loss == pytest.approx(d_edge.S_loss, rel=1e-12)


def test_aged_fc_uses_more_h2_and_empty_battery_flag():
    """FC già cần dòng lớn hơn cho cùng công suất nên tốn H2 hơn; pin cạn được báo (mo_hinh §8.8)."""
    prof = build_profile(P, Scenario(t_cruise=1800))
    new, aged = System(P), System(P)
    aged.fc_dV = 0.5 * P.fca.dV_EoL
    _, s_new = run_mission(new, prof, ems.LoadFollowing(), record=False)
    _, s_aged = run_mission(aged, prof, ems.LoadFollowing(), record=False)
    assert s_aged["H2_g"] > s_new["H2_g"]
    assert s_new["t_bat_empty_s"] == 0.0
    assert 0 < s_new["V_bat_min"] < 6 * 4.35
    assert v_oc_cell(-0.5) == pytest.approx(v_oc_cell(0.0))
