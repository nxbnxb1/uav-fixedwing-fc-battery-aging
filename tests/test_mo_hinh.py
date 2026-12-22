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
from uavsim.battery import v_oc_cell, ca15_aC, BatDegradation, LCODegradation, wang2011_qloss, BatteryPack, arrhenius_T_eq
from uavsim.sim import apply_aging
from uavsim import with_supercap
from uavsim.params import FC_SETS
from uavsim.supercap import SupercapBank, rate_SoA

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
    """[7] Eq. 3: 1 start-stop + 13 phút idle + 56 chu kỳ chuyển tải + 14 phút tải cao = 41,44 µV."""
    d = FCDegradation(P.with_(**FC_SETS["cu"]))
    d.start()
    d.t_low, d.t_high = 13 / 60, 14 / 60
    d.sum_dP = 56 * 2 * P.fc.P_rated
    assert abs(d.dV() - 41.44) < 0.01


def test_fc_aging_kw_mode_is_about_650x_smaller():                            # §6.1
    a = FCDegradation(P.with_(**FC_SETS["cu"]))
    b = FCDegradation(P.with_(**{**FC_SETS["cu"], "fca.chg_mode": "kW"}))
    a.sum_dP = b.sum_dP = 600.0
    assert 600 < a.chg_term() / b.chg_term() < 700   # 634 với 0,0441 của [14], 667 với 0,04185 của [Hu20]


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


# ---- Siêu tụ (§5.4) ----
def test_supercap_life_matches_kv15():
    """Tái tạo [Kv15] Table II: 5,9 năm ở 2,7 V/25 °C và 3,7 năm ở 0 V/70 °C."""
    nam = 8766.0
    assert 1 / rate_SoA(P.sc, 2.7, 25) / nam == pytest.approx(5.9, abs=0.1)
    assert 1 / rate_SoA(P.sc, 0.0, 70) / nam == pytest.approx(3.7, abs=0.05)
    assert rate_SoA(P.sc, 2.52, 25) < rate_SoA(P.sc, 2.7, 25) < rate_SoA(P.sc, 2.7, 25, 20.0)


def test_supercap_energy_balance_and_aging():
    p = with_supercap(P, 1, add_mass=False)
    b0 = SupercapBank(p)
    E0 = 0.5 * b0.C * b0.V ** 2
    P_bus = b0.step(300.0, 5.0, 288.15)
    assert P_bus == pytest.approx(300.0, rel=1e-6)
    dE = E0 - 0.5 * b0.C * b0.V ** 2
    assert dE > 300.0 * 5 / p.sc.eta_dcdc                                  # có thêm tổn hao ESR
    assert dE < 1.1 * 300.0 * 5 / p.sc.eta_dcdc
    for _ in range(600):
        b0.step(-50.0, 1.0, 288.15)
    assert b0.V == pytest.approx(25.2, rel=1e-6)                           # nạp lại đầy, không quá V_hold
    old = SupercapBank(p, SoA=1.0)
    assert old.C == pytest.approx(0.8 * 35.0) and old.R == pytest.approx(0.032 / 0.7)
    # xả tới cạn: điện áp cực không xuống dưới V_min, công suất giao được giảm
    assert old.step(1200.0, 30.0, 288.15) < 1200.0
    assert old.V >= old.V_min - 1e-9


def test_supercap_off_is_baseline_and_mass_costs_power():
    assert not P.sc.on and P.plat.m_extra == 0.0
    p1 = with_supercap(P, 2)
    assert p1.plat.m_extra == pytest.approx(1.2)
    assert aero.CD0_from_cruise(p1) == aero.CD0_from_cruise(P)             # thêm khối lượng không đổi C_D0
    assert aero.P_vtol(p1, 1.25) / aero.P_vtol(P, 1.25) == pytest.approx((23.2 / 22) ** 1.5)
    assert aero.P_cruise(p1)[0] > aero.P_cruise(P)[0]


def test_supercap_limits_battery_current():
    prof = build_profile(P, Scenario(t_cruise=1800))
    _, s0 = run_mission(System(P), prof, ems.LoadFollowing())
    p = with_supercap(P, 1, add_mass=False, C_lim=4.0)
    out, s = run_mission(System(p), prof, ems.LoadFollowing())
    assert s0["I_bat_peak_C"] > 4.5 and s["I_bat_peak_C"] == pytest.approx(4.0, abs=0.02)
    assert s["V_bat_min"] > s0["V_bat_min"] and s["t_sc_short_s"] == 0
    assert s["V_sc_end"] == pytest.approx(25.2, rel=2e-3)                  # được nạp lại trong hành trình
    bal = out["P_bat"] + out["P_sc"] + P.fc.eta_dc * out["P_fc"] - out["P_load"]
    assert np.max(np.abs(bal)) < 1e-6                                      # cân bằng công suất trên bus
    sys_ = System(p)
    apply_aging(sys_, s, 100)
    assert 0 < sys_.sc_SoA < 0.1


# ---- Lão hoá pin LCO (§6.3) ----
def test_lco_matches_measured_data():
    """Tái tạo số đo: cất kho [PLN] và chu kỳ đầy [DOE]; dự đoán pack Torino (không dùng để khớp) lệch dưới 3 điểm %."""
    d = LCODegradation(P); d.cat_kho(250, 25, 1.0)
    assert d.S_loss == pytest.approx(3.6 + 1.2, abs=0.5)                   # đo 3,6%, cộng phần bù gốc 1,2% của phép khớp
    d = LCODegradation(P); d.chu_ky(500, 1.0, 25)
    assert d.S_loss == pytest.approx(100 * (1 - 3.107 / 3.296), abs=0.6)   # [DOE] điều kiện 9
    for n, do in ((500, 3.7), (900, 7.5), (1000, 10.4)):
        d = LCODegradation(P); d.chu_ky(n, 1.0, 24)
        assert abs(d.S_loss - do) < 3.0


def test_lco_state_accumulates_consistently():
    a, b = LCODegradation(P), LCODegradation(P)
    a.chu_ky(300, 1.0, 25)
    for _ in range(30):
        b.chu_ky(10, 1.0, 25)
    assert a.S_loss == pytest.approx(b.S_loss, rel=1e-9) and a.R_inc == pytest.approx(b.R_inc, rel=1e-9)
    c = LCODegradation(P); c.chu_ky(3000, 1.0, 25)                         # qua điểm gãy: sụt nhanh
    base = P.bata.k_cyc[1] * 30 ** P.bata.z_cyc
    assert base > P.bata.q_knee and c.S_loss > base
    s, f = LCODegradation(P), LCODegradation(P)
    s.chu_ky(100, 0.2, 25); f.chu_ky(100, 1.0, 25)
    assert s.S_loss < 0.1 * f.S_loss                                       # xả nông hại ít hơn nhiều ([PL])


# ---- Lão hoá FC hở catốt (§6.1, v0.8) ----
def test_fc_matches_vichard_and_pahon():
    """[Vi20]: 13 µV/cell/h sau 5165 h, 1291 chu kỳ 4 h; [Pa21]: 73 mV/cell sau 2 năm cất ở 20 °C."""
    for ten in ("co_cat_giu", "cat_giu_phuc_hoi", "khong_cat_giu"):
        p = P.with_(**FC_SETS[ten])
        d = FCDegradation(p)
        d.start()
        for _ in range(4 * 60):
            d.step(300.0, 0.0, 60.0)
        tong = 1291 * d.dV() + 365 * p.fca.v_ngay
        assert tong == pytest.approx(13.0 * 5165, rel=0.10)
    assert 760 * P.fca.v_ngay == pytest.approx(73e3, rel=0.02)
    # [Zh14] Table 1, 3–5 A, µV/h của stack 63 cell, hai trạng thái
    assert P.fca.v_ngay == pytest.approx(np.mean([198, 228, 296]) * 24 / 63, rel=0.06)
    assert FC_SETS["cat_giu_phuc_hoi"]["fca.v_ngay"] == pytest.approx(np.mean([123, 168, 193]) * 24 / 63, rel=0.02)
    d.T_amb_C = 30.0
    nong = d.dV(); d.T_amb_C = 20.0
    assert nong / d.dV() == pytest.approx(1.75)


def test_supercap_life_vs_kotz():
    """Tuổi thọ đo trên BCAP0350 ([Ko10] Fig. 9) và mô hình [Kv15] lệch không quá 2,6 lần."""
    for V, T, h in ((2.5, 70, 2500), (3.0, 70, 150), (2.8, 50, 2000), (3.0, 50, 500), (3.2, 50, 100), (3.3, 30, 180), (3.5, 30, 100), (2.5, 85, 400)):
        assert 1 / 2.6 < 1 / rate_SoA(P.sc, V, T) / h < 2.6


# ---- Pin gánh một phần tải (§8.14) ----
def test_pin_ganh_saves_h2_and_keeps_reserve():
    prof = build_profile(P, Scenario(t_cruise=7200))
    _, a = run_mission(System(P), prof, ems.LoadFollowing(), record=False)
    _, a0 = run_mission(System(P), prof, ems.ChiaTai(P_pin=0.0), record=False)
    assert a0["H2_g"] == a["H2_g"]                                         # P_pin = 0 chính là bám tải
    _, b = run_mission(System(P), prof, ems.ChiaTai(P_pin=220.0), record=False)
    assert b["H2_g"] < 0.7 * a["H2_g"] and b["SOC_min"] >= 0.30
    gia = System(P)
    gia.fc_dV = P.fca.dV_EoL
    _, g = run_mission(gia, prof, ems.LoadFollowing(), record=False)
    _, h = run_mission(gia, prof, ems.ChiaTai(P_pin=220.0), record=False)
    assert g["t_h2_empty_s"] is not None and h["t_h2_empty_s"] is None     # FC hết đời: bám tải hết H2, pin gánh thì không


# ---- Bay trong gió (§7.1) ----
def test_bay_ngang_calm_and_downdraft():
    from uavsim.gio import bay_ngang, TECS
    rho = isa(100.0)[2]
    n = 3000
    P0 = aero.P_cruise(P, rho=rho)[0]
    r = bay_ngang(P, np.zeros(n), np.zeros(n), rho)
    assert np.allclose(r["P"], P0, rtol=1e-6) and np.abs(r["h"]).max() < 1e-6     # êm: đúng công suất hành trình
    for w in (-0.5, 0.5):                                                         # gió đứng đều: cân bằng năng lượng P = P0 − W·w/η
        r = bay_ngang(P, np.zeros(30000), np.full(30000, w), rho, k=TECS(he_so=10))
        assert r["P"][-60:].mean() == pytest.approx(P0 - P.plat.W * w / P.aero.eta_cr, rel=0.06)
        assert abs(r["h"][-1]) < 3.0


def test_bay_ngang_dryden_is_bounded():
    from uavsim.gio import bay_ngang, chuoi_dryden
    u, w = chuoi_dryden(100.0, 7.7, 21.0, 12000, seed=3)
    assert u.std() == pytest.approx(0.1 * 7.7 / (0.177 + 0.000823 * 328) ** 0.4, rel=0.25) and w.std() == pytest.approx(0.77, rel=0.2)
    r = bay_ngang(P, u, w, isa(100.0)[2])
    assert np.abs(r["h"]).max() < 60 and r["Va"].min() > 12 and np.isfinite(r["P"]).all()


def test_fc_cat_kho_sut_theo_dong():
    """[Zh14] Table 1: tái tạo mức sụt theo dòng sau 39840 h; công suất cực đại mất gần số đo hơn so với trừ đều."""
    s = FuelCellStack(P)
    I = np.arange(8) / 7 * P.fc.I_max
    assert s.g_kho(I)[3:6].mean() == pytest.approx(1.0)
    v0 = s.V(I) / P.fc.n_cell
    s.dV_cell_uV = s.dV_kho_uV = 1660 * np.mean([198, 228, 296]) * 24 / 63
    mat = (v0 - s.V(I) / P.fc.n_cell) * 1e3
    assert mat == pytest.approx(np.array([98, 126, 198, 198, 228, 296, 459, 871]) * 39840 / 63e3, rel=1e-6)
    P1 = s.build_table()
    s.dV_kho_uV = 0.0
    assert P1 < s.build_table() < 289                      # trừ đều thì lạc quan hơn


def test_apply_aging_tach_phan_cat_kho():
    y = System(P)
    r = {"fc_dV_uV": 10.0, "Ah_throughput": 5.0, "SOC_min": 0.8, "Ratio": 1.0, "CR_eq": 0.0, "T_eq_S_K": 298.15, "T_eq_R_K": 298.15}
    apply_aging(y, r, 3)
    assert y.fc_kho == pytest.approx(3 * P.fca.v_ngay * P.bata.ngay_moi_chuyen)
    assert y.fc_dV - y.fc_kho == pytest.approx(30.0)


def test_do_muc_gia():
    """Cảm biến không sai thì đo đúng dung lượng; FC yếu hơn thì phải chừa pin nhiều hơn; quá yếu thì không cho bay."""
    from uavsim.do_muc_gia import CamBien, do_pin, du_tru
    r = np.random.default_rng(0)
    assert do_pin(28.0, CamBien(0, 0, 0, 0), r)[0] == pytest.approx(28.0)
    assert abs(do_pin(28.0, CamBien(2.5, 0, 0, 0), r)[0] / 28 - 1) < 2.5 * 2 / (0.65 * 28) + 1e-9
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0))
    R = [du_tru(P, h, 28.0, x)[0] for x in (850, 650, 600)]
    assert 0.35 <= R[0] < R[1] < R[2] < 1
    assert du_tru(P, h, 28.0, 850)[1] and not du_tru(P, h, 28.0, 300)[1]


def test_P_pin_theo_chuyen():
    """Chuyến êm, nguồn mới: mức gánh tính ra làm SOC cuối chuyến rơi gần mức chừa."""
    from uavsim.do_muc_gia import P_pin_theo_chuyen, P_max_fc
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0))
    Pp, R, bay = P_pin_theo_chuyen(P, h, P.bat.Q0, P_max_fc(P, 0.0, 0.0))
    r = run_mission(System(P), h, ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=R), record=False)[1]
    assert bay and r["SOC_min"] == pytest.approx(R, abs=0.05)


def test_ke_hoach_tinh_lai_khi_bay():
    """Tính lại mức gánh khi bay: kế hoạch lập sai dung lượng 5% vẫn về gần mức chừa; lúc cất cánh FC phát hết sức nên điện áp cao hơn."""
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0))
    het = h["t"][h["phase"] == "hanh_trinh"][-1] / 3600
    chay = lambda **k: run_mission(System(P), h, ems.ChiaTai(tau=60.0, hoi=True, SOC_giu=0.35, **k), record=False)[1]
    r = chay(het_suc=True, ke_hoach=(het, 0.95 * P.bat.Q0 * 6 * 3.6, 400.0))
    assert r["SOC_min"] == pytest.approx(0.35, abs=0.03)
    assert chay(P_pin=400.0, het_suc=True)["V_bat_min"] > chay(P_pin=400.0)["V_bat_min"]
