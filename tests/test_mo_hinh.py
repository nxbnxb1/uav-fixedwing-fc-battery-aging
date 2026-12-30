"""Kiểm tra mô hình khớp các số đã kiểm chứng trong mo_hinh.md. Chạy: python -m pytest tests"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import numpy as np
import pytest
from uavsim import Params, Scenario, build_profile, System, run_mission, ems, aero
from uavsim.atmosphere import isa, DrydenGust, dryden_low_alt
from uavsim.fuelcell import FuelCellStack, FCDegradation, G_PER_AS
from uavsim.battery import v_oc_cell, ca15_aC, BatDegradation, LCODegradation, wang2011_qloss, BatteryPack, arrhenius_T_eq
from uavsim.sim import apply_aging, can_H2, dat_nhiem_vu, run_lifetime
from uavsim import with_supercap
from uavsim.params import FC_SETS, Q25_SET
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
    fc = FuelCellStack(P.with_(**{"fc.P_aux": 0.0, "fc.V_min": 0.0}))
    assert abs(fc.build_table() - 289) < 1.5                            # §5.1: P_max ≈ 289 W
    I = fc.current_for(237)
    assert abs(I - 9.03) < 0.05 and abs(float(fc.V(I)) - 26.25) < 0.05  # §8.1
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
    """OCV LiHV tối đa 4,33 V; I·V(I) = P; dòng nhỏ thì sụt áp về R·I; quá công suất đỉnh thì báo không khả thi."""
    assert v_oc_cell(1.0) == pytest.approx(4.33, abs=0.01) and v_oc_cell(1.0, "CR06") == pytest.approx(4.10, abs=0.01)
    assert all(np.diff([v_oc_cell(x) for x in np.linspace(0, 1, 101)]) > 0)
    for T in (268.15, 288.15, 308.15):
        b = BatteryPack(P, T_amb=T)
        for pw in (-400.0, 50.0, 1000.0, 3500.0):
            I, ok = b.current_for(pw)
            assert ok and I * b.V_term(I) == pytest.approx(pw, rel=1e-5)
        assert b.sut_ap(0.1) == pytest.approx(0.1 * b.R, rel=1e-3) and b.sut_ap(200.0) < 200.0 * b.R
        assert b.current_for(5e4)[1] is False
    q = BatteryPack(P.with_(**Q25_SET))
    I, ok = q.current_for(1000.0)
    assert ok and q.V_oc() * I - q.R * I * I == pytest.approx(1000.0)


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
    """Sổ sách năng lượng kiểm độc lập từ các mảng ghi lại: công suất cực pin = I·V, SOC = ∫I, H2 = Faraday."""
    prof = build_profile(P, Scenario(t_cruise=600))
    out, s = run_mission(System(P), prof, ems.LoadFollowing())
    assert np.allclose(out["P_load"], P.fc.eta_dc * out["P_fc"] + out["P_bat"])
    assert np.allclose(out["I_bat"] * out["V_bat"], out["P_bat"], atol=1e-2)
    I = out["I_bat"]
    assert 1 - s["SOC_end"] == pytest.approx(np.where(I > 0, I, I * P.bat.eta_charge).sum() / 3600 / P.bat.Q0, rel=1e-6)
    assert s["H2_g"] == pytest.approx(3 * 40 * out["I_fc"].sum() * G_PER_AS, rel=1e-3)
    assert s["Ah_nap"] == pytest.approx((1 - s["SOC_end"]) * P.bat.Q0)


# ---- §5.3 mô hình nhiệt pin và R(T) ----

def test_R_T_factor():
    b = BatteryPack(P, T_amb=298.15)
    b.soc = 0.6
    assert abs(b.R - P.bat.R0) < 1e-12                 # tại T_ref, SOC 50–70%: R = R0
    b.T = 303.15
    assert abs(b.R / P.bat.R0 - 0.815) < 0.002         # +5 K: 0,11 dây + 0,89 × trung bình của hai phần cell (mo_hinh §5.3)
    b.T = 288.15
    assert abs(b.R / P.bat.R0 - 1.733) < 0.002         # −10 K
    b.T, ct = 298.15, (1 - P.batt.f_day) * P.batt.f_ct
    for soc, do in ((1.0, 0.38), (0.9, 0.16), (0.7, 0.0), (0.5, 0.0), (0.30, 0.18), (0.20, 0.41), (0.10, 0.75)):   # [Wg13]: R_ct so với 50% SOC, trung bình ba cell ở −10 và 25 °C
        b.soc = soc
        assert abs((b.R / P.bat.R0 - 1) / ct - do) < 0.05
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
    Pon = P.with_(**{"bata.model": "CA15"})
    prof = build_profile(Pon, Scenario(t_cruise=1200))
    _, s_on = run_mission(System(Pon), prof, ems.LoadFollowing(), record=False)
    T_amb = isa(prof["z_msl"][0])[0]
    assert s_on["T_bat_max_K"] > T_amb + 0.5
    Poff = Pon.with_(**{"batt.on": False, "bat.T_cell": T_amb})
    _, s_off = run_mission(System(Poff), prof, ems.LoadFollowing(), record=False)
    sa, sb = System(Pon), System(Poff)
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
    """FC già cần dòng lớn hơn cho cùng công suất nên tốn H2 hơn; pin cạn được báo (mo_hinh §8.4)."""
    prof = build_profile(P, Scenario(t_cruise=1800))
    new, aged = System(P), System(P)
    aged.fc_dV = 0.5 * P.fca.dV_EoL
    _, s_new = run_mission(new, prof, ems.LoadFollowing(), record=False)
    _, s_aged = run_mission(aged, prof, ems.LoadFollowing(), record=False)
    assert s_aged["H2_g"] > s_new["H2_g"] and s_new["t_bat_empty_s"] == 0.0 and dat_nhiem_vu(P, s_new) == []
    it = P.with_(**{"fc.H2_mass": 5.0})                                    # gần như không có H2: pin phải gánh hết và cạn
    _, c = run_mission(System(it), build_profile(it, Scenario(t_cruise=5400)), ems.LoadFollowing(), record=False)
    assert can_H2(c) and c["t_bat_empty_s"] > 0 and "SOC" in dat_nhiem_vu(it, c)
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
    assert p1.plat.m_extra == pytest.approx(1.3 + 0.325)
    assert aero.CD0_from_cruise(p1) == aero.CD0_from_cruise(P)             # thêm khối lượng không đổi C_D0
    assert aero.P_vtol(p1, 1.25) / aero.P_vtol(P, 1.25) == pytest.approx((23.625 / 22) ** 1.5)
    assert aero.P_cruise(p1)[0] > aero.P_cruise(P)[0]


def test_supercap_limits_battery_current():
    # đỉnh 5.264 W khi chuyển tiếp vượt sức của DC/DC 1.700 W nên không giữ nổi 3,5C; vẫn phải đỡ bớt cho pin
    moi = build_profile(P, Scenario(t_cruise=1800)); p = with_supercap(P, 2, add_mass=False, C_lim=3.5)
    a, b = (run_mission(System(x), moi, ems.LoadFollowing())[1] for x in (P, p))
    assert 3.5 < b["I_bat_peak_C"] < a["I_bat_peak_C"] - 0.5
    # với hồ sơ cũ (đỉnh 3.983 W) thì giữ được đúng giới hạn
    prof = build_profile(P.with_(**{"aero.tai": "Q25"}), Scenario(t_cruise=1800))
    _, s0 = run_mission(System(P), prof, ems.LoadFollowing())
    out, s = run_mission(System(p), prof, ems.LoadFollowing())
    assert s0["I_bat_peak_C"] > 4.0 and s["I_bat_peak_C"] == pytest.approx(3.5, abs=0.02)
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
    """Ba nguồn đo trên stack hở catốt, mỗi nguồn ở đúng mức tải của nó (mo_hinh §6.1)."""
    for ten in ("chuan", "vua_ra_kho", "chay_gia_nhanh", "khong_cat_giu"):
        p = P.with_(**FC_SETS[ten])
        d = FCDegradation(p)
        d.start()
        for _ in range(4 * 60):
            d.step(300.0, 0.0, 60.0)
        d.sum_dP = 600.0                                                   # một lần lên và xuống tải mỗi chu kỳ
        lanh = d.dV(); d.T_amb_C = 30.0; nong = d.dV()
        cat = 0.0 if ten in ("khong_cat_giu", "chay_gia_nhanh") else p.fca.v_ngay * 365 / 1291     # [Vi20] chạy 4 lần mỗi ngày, cộng 6 tuần nghỉ
        tong = 1041 * lanh + 250 * nong + 1291 * cat                       # 1000 h (250 chu kỳ) ở 30 °C
        assert tong == pytest.approx(13.0 * 5165, rel=0.03)
        assert (nong + cat) / (lanh + cat) == pytest.approx(9.12 / 5.2, rel=0.04)
    # [Pa21] sau 3 lần chạy phục hồi: mất 62 W ở 65 A (13 cell, dòng lớn nhất 75 A) sau 2 năm; so ở cùng dòng tương đối
    s = FuelCellStack(P)
    assert 745 * P.fca.v_ngay * float(s.g_kho(65 / 75 * P.fc.I_max)) == pytest.approx(62 / 65 / 13 * 1e6, rel=0.10)
    # [Zh14] Table 1, 3–5 A, µV/h của stack 63 cell, hai trạng thái
    assert FC_SETS["vua_ra_kho"]["fca.v_ngay"] == pytest.approx(np.mean([198, 228, 296]) * 24 / 63, rel=0.02)
    assert P.fca.v_ngay == pytest.approx(np.mean([123, 168, 193]) * 24 / 63, rel=0.02)


def test_supercap_life_vs_kotz():
    """Tuổi thọ đo trên BCAP0350 ([Ko10] Fig. 9) và mô hình [Kv15] lệch không quá 2,6 lần."""
    for V, T, h in ((2.5, 70, 2500), (3.0, 70, 150), (2.8, 50, 2000), (3.0, 50, 500), (3.2, 50, 100), (3.3, 30, 180), (3.5, 30, 100), (2.5, 85, 400)):
        assert 1 / 2.6 < 1 / rate_SoA(P.sc, V, T) / h < 2.6


# ---- Pin gánh một phần tải (§5.5) ----
def test_pin_ganh_saves_h2_and_keeps_reserve():
    prof = build_profile(P, Scenario(t_cruise=7200))
    _, a = run_mission(System(P), prof, ems.LoadFollowing(), record=False)
    _, a0 = run_mission(System(P), prof, ems.ChiaTai(P_pin=0.0), record=False)
    assert a0["H2_g"] == pytest.approx(a["H2_g"], rel=1e-9)                # P_pin = 0 chính là bám tải
    _, b = run_mission(System(P), prof, ems.ChiaTai(P_pin=220.0), record=False)
    assert b["H2_g"] < 0.7 * a["H2_g"] and b["SOC_ha"] >= 0.30


# ---- Bay trong gió (§7.1) ----
def test_bay_ngang_calm_and_downdraft():
    from uavsim.gio import bay_ngang, TECS
    rho = isa(100.0)[2]
    n = 3000
    P0 = aero.P_cruise(P, rho=rho)[0]
    r = bay_ngang(P, np.zeros(n), np.zeros(n), rho)
    assert np.allclose(r["P"], P0, rtol=1e-6) and np.abs(r["h"]).max() < 1e-6     # êm: đúng công suất hành trình
    for w in (-0.5, 0.5):                                                         # gió đứng đều: cân bằng năng lượng P = P0 − W·w/η
        for hs, n in ((10, 30000), (1, 90000)):
            r = bay_ngang(P, np.zeros(n), np.full(n, w), rho, k=TECS(he_so=hs))
            assert r["P"][-60:].mean() == pytest.approx(P0 - P.plat.W * w / P.aero.eta_cr, rel=0.02)


def test_bay_ngang_dryden_is_bounded():
    from uavsim.gio import bay_ngang, chuoi_dryden
    u, w = chuoi_dryden(100.0, 7.7, 21.0, 12000, seed=3)
    assert u.std() == pytest.approx(0.1 * 7.7 / (0.177 + 0.000823 * 328) ** 0.4, rel=0.25) and w.std() == pytest.approx(0.77, rel=0.2)
    r = bay_ngang(P, u, w, isa(100.0)[2])
    assert np.abs(r["h"]).max() < 60 and r["Va"].min() > 12 and np.isfinite(r["P"]).all()


def test_fc_cat_kho_sut_theo_dong():
    """[Zh14] Table 1 và Fig. 4: mức sụt theo dòng sau 39840 h; công suất cực đại đo được mất 42% (vừa lấy ra) và 29% (sau phục hồi)."""
    for ten, tb, do in (("vua_ra_kho", (98, 126, 198, 198, 228, 296, 459, 871), 0.42), ("chuan", (68, 48, 110, 123, 168, 193, 228, 419), 0.29)):
        p = P.with_(**{**FC_SETS[ten], "fc.P_aux": 0.0, "fc.V_min": 0.0})
        s = FuelCellStack(p)
        I = np.arange(8) / 7 * P.fc.I_max
        v0, P0_ = s.V(I) / P.fc.n_cell, s.build_table()
        s.dV_cell_uV = s.dV_kho_uV = 1660 * np.mean(tb[3:6]) * 24 / 63
        assert (v0 - s.V(I) / P.fc.n_cell) * 1e3 == pytest.approx(np.array(tb) * 39840 / 63e3, rel=1e-6)
        assert 1 - s.build_table() / P0_ == pytest.approx(do, abs=0.04)


def test_apply_aging_tach_phan_cat_kho():
    y = System(P)
    r = {"fc_dV_uV": 10.0, "Ah_throughput": 5.0, "SOC_min": 0.8, "SOC_end": 0.8, "Ah_nap": 5.0, "Ratio": 1.0, "CR_eq": 0.0, "T_eq_S_K": 298.15, "T_eq_R_K": 298.15}
    apply_aging(y, r, 3)
    assert y.fc_kho == pytest.approx(3 * P.fca.v_ngay * P.bata.ngay_moi_chuyen)
    assert y.fc_dV - y.fc_kho == pytest.approx(30.0)
    g = float(FuelCellStack(P).g_kho(P.fc.I_max))
    assert y.dV_dinh_muc == pytest.approx(30.0 + g * y.fc_kho) and 2.4 < g < 2.8


def test_chu_ky_pin_tinh_ca_lan_sac_duoi_dat():
    """Xả 70% rồi sạc lại dưới đất là 0,70 chu kỳ đầy tương đương; sạc xả thêm để cất ở nửa dung lượng cũng được tính."""
    a, b = LCODegradation(P), LCODegradation(P)
    p = P.with_(**{"bata.ngay_moi_chuyen": 0.0})
    a = LCODegradation(p); a.apply_mission(0.7 * 32, 0.3, 1, 0, T=298.15, Ah_nap=0.7 * 32, SOC_end=0.3)
    b = LCODegradation(p); b.chu_ky(0.70, 0.7, 25.0)
    assert a.S_loss == pytest.approx(b.S_loss, rel=1e-9)
    nua = P.with_(**{"bata.ngay_moi_chuyen": 0.0, "bata.SOC_store": 0.5})
    c = LCODegradation(nua); c.apply_mission(0.06 * 32, 0.94, 1, 0, T=298.15, Ah_nap=0.06 * 32, SOC_end=0.94)
    d = LCODegradation(nua); d.chu_ky(0.06 + 0.44, 0.5, 25.0)
    assert c.S_loss == pytest.approx(d.S_loss, rel=1e-9)


def test_do_muc_gia():
    """Cảm biến không sai thì đo đúng dung lượng; FC yếu hơn thì phải chừa pin nhiều hơn; quá yếu thì không cho bay."""
    from uavsim.do_muc_gia import CamBien, do_pin, du_tru
    r = np.random.default_rng(0)
    assert do_pin(28.0, CamBien(0, 0, 0, 0), r)[0] == pytest.approx(28.0)
    assert abs(do_pin(28.0, CamBien(2.5, 0, 0, 0), r)[0] / 28 - 1) < 2.5 * 2 / (0.65 * 28) + 1e-9
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0))
    R = [du_tru(P, h, 28.0, x)[0] for x in (850, 650, 600)]
    assert R[0] == pytest.approx(0.35) and R[0] < R[1] < R[2] < 1
    assert du_tru(P, h, 28.0, 850)[1] and not du_tru(P, h, 28.0, 300)[1]


def test_cong_thuc_nang_luong_khop_mo_phong():
    """Bay êm, biết đúng mức già, biên 0: SOC lúc bắt đầu hạ cánh rơi đúng 0,30 (cả E lẫn E*, nguồn mới và nguồn già)."""
    from uavsim.do_muc_gia import P_pin_theo_chuyen, P_max_fc, du_tru
    for x, s, Va in ((0.0, 0.0, 21.0), (1.2, 10.0, 19.0)):                          # stack già không đủ công suất để bay 21 m/s suốt 2 giờ (§5.1)
        h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0, V_a=Va))
        y = System(P)
        y.fc_dV = x * P.fca.dV_EoL
        y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = 0.8 * y.fc_dV, s, 5 * s
        Pm, Q, Rb = P_max_fc(P, y.fc_dV, y.fc_kho), y.bat_aging.Q(), y.bat_aging.R()
        Pp, L, bay, E = P_pin_theo_chuyen(P, h, Q, Pm, bien=0.0, R=Rb)
        r = run_mission(y, h, ems.ChiaTai(P_pin=Pp, tau=60.0, hoi=True, SOC_giu=L), record=False)[1]
        assert bay and r["SOC_ha"] == pytest.approx(0.30, abs=0.025)
        S, bay = du_tru(P, h, Q, Pm, bien=0.0, R=Rb)
        r = run_mission(y, h, ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=S), record=False)[1]
        assert bay and r["SOC_ha"] >= 0.295 and (x == 0 or r["SOC_ha"] < 0.33)      # nguồn mới: 220 W chưa dùng hết phần pin được phép


def test_ke_hoach_tinh_lai_khi_bay():
    """Tính lại mức gánh khi bay: kế hoạch lập sai dung lượng 5% vẫn về gần mức chừa."""
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0))
    het = h["t"][h["phase"] == "hanh_trinh"][-1] / 3600
    chay = lambda **k: run_mission(System(P), h, ems.ChiaTai(tau=60.0, hoi=True, SOC_giu=0.35, **k), record=False)[1]
    r = chay(ke_hoach=(het, 0.95 * P.bat.Q0 * 6 * 3.85, 400.0))
    assert r["SOC_ha"] == pytest.approx(0.35, abs=0.03)


def test_thu_vien_gio():
    """Ghép gió đo thật: đủ dài, không có bước nhảy giả ở chỗ nối, cùng hạt giống cho cùng chuỗi, mức rối cùng cỡ với chuyến đo."""
    from uavsim.gio import gio_ngau_nhien, thu_vien
    assert len(thu_vien("RAAVEN")) >= 8 and len(thu_vien("BLUECAT5")) >= 3
    for i in range(6):
        (u, w), k = gio_ngau_nhien(i, 72010)
        goc = np.concatenate(thu_vien()[k], axis=1)
        assert len(u) == len(w) == 72010 and np.array_equal(w, gio_ngau_nhien(i, 72010)[0][1])
        assert np.abs(np.diff(w)).max() <= np.abs(np.concatenate([np.diff(x[2]) for x in thu_vien()[k]])).max() * 1.5
        assert w.std() == pytest.approx(goc[2].std(), rel=0.35)


def _gio_vuong(n=3600, bien=300.0):
    """Hành trình có dao động trung bình 0 quanh 700 W, chu kỳ 20 s."""
    h = build_profile(P, Scenario(t_cruise=n))
    i = np.flatnonzero(h["phase"] == "hanh_trinh")
    h["P_load"] = h["P_load"].copy()
    h["P_load"][i] = 700.0 + np.where((np.arange(len(i)) // 10) % 2 == 0, bien, -bien)
    return h


def test_bo_loc_khong_lam_lech_trung_binh():
    """Tải dao động trung bình 0 thì pin chỉ gánh đúng P_pin về trung bình (trước v1.0 bộ lọc cắt đầu vào ở 873 W nên FC phát thiếu)."""
    h = _gio_vuong()
    out, _ = run_mission(System(P), h, ems.ChiaTai(P_pin=150.0, tau=60.0, SOC_giu=0.1))
    i = np.flatnonzero(h["phase"] == "hanh_trinh")[600:]
    assert out["P_bat"][i].mean() == pytest.approx(150.0, abs=6.0)


def test_chien_luoc_bat_dau_lai_moi_chuyen():
    """Dùng lại cùng một đối tượng chiến lược cho hai chuyến phải cho kết quả giống hệt."""
    h = _gio_vuong(1200)
    for e in (ems.ChiaTai(P_pin=200.0, tau=60.0, hoi=True, lech_I=0.01, ke_hoach=(0.4, 700.0, 400.0)), ems.HangSo(ke_hoach=(0.4, 700.0, 400.0)),
              ems.NguongTre(ke_hoach=(0.4, 700.0, 400.0))):
        a, b = (run_mission(System(P), h, e, record=False)[1] for _ in range(2))
        assert a["H2_g"] == b["H2_g"] and a["SOC_end"] == b["SOC_end"]


def test_fc_gia_chay_het_suc_la_tai_cao():
    """Stack già chạy ở công suất lớn nhất của nó phải tính là tải cao, không phải tải trung bình."""
    s = FuelCellStack(P)
    s.dV_cell_uV = s.dV_kho_uV = 1.5 * P.fca.dV_EoL
    Pm = s.build_table()
    assert Pm < 0.8 * 300
    d = FCDegradation(P); d.step(Pm, 0.0, 3600, P_max=Pm)
    assert d.t_high == pytest.approx(1.0) and d.t_mid == 0.0


def test_doi_tai_m1_trung_cong_thuc_cu():
    """Quy luật theo biên độ với m = 1 trùng Σ|ΔP|; m = 2 coi nhẹ dao động nhỏ."""
    x = np.random.default_rng(1).normal(0, 20, 4000).cumsum() % 200 + 50
    kq = {}
    for m in (1.0, 1.0000001, 2.0):
        d = FCDegradation(P.with_(**{"fca.m_chg": m}))
        for a, b in zip(x[:-1], x[1:]):
            d.step(b, b - a, 1.0)
        kq[m] = d.chg_term()
    assert kq[1.0000001] == pytest.approx(kq[1.0], rel=1e-4) and kq[2.0] < 0.6 * kq[1.0]


def test_vong_doi_dung_khi_khong_bay_duoc():
    """run_lifetime dừng ở lần đầu không bay được nhiệm vụ và ghi lý do, không đếm tiếp các chuyến hỏng."""
    h = build_profile(P, Scenario(t_cruise=7200))
    p = P.with_(**{"fc.H2_mass": 65.0})                                    # hết H2 giữa chuyến, pin gánh nốt và cạn dần xuống dưới 30%
    y, hist = run_lifetime(p, h, ems.LoadFollowing(), missions_per_block=50)
    assert "SOC" in hist[-1]["ly_do"] and y.SOH_fc > 0


def test_ha_canh_thuc():
    """Hạ cánh thật: 10 s chuyển về treo rồi khoảng 25 s ở công suất treo; bản Q25 giữ nguyên 0,6W trong 20 s."""
    h, q = build_profile(P, Scenario(t_cruise=60)), build_profile(P, Scenario(t_cruise=60, ha_canh="Q25"))
    assert (h["phase"] == "chuyen_ve").sum() == 10 and (h["phase"] == "ha_canh").sum() == 25
    assert h["P_load"][-1] == pytest.approx(3450.0 + P.aero.P_avionics, rel=1e-6)
    assert (q["phase"] == "ha_canh").sum() == 20 and q["P_load"][-1] < 1400


def test_chi_phi():
    """Chi phí tăng theo từng phần; phần hao mòn thô cả đời pin là 10 + 10/8 = 11,25%."""
    from uavsim.chi_phi import X_THAY, chi_phi_chuyen, q_tho
    assert q_tho(P.bata) == pytest.approx(11.25)
    s = {"H2_g": 60.0, "fc_dV_uV": 10.0, "Ah_throughput": 20.0, "Ah_nap": 20.0, "SOC_min": 0.35, "T_eq_S_K": 298.15}
    c = chi_phi_chuyen(P, s)
    assert c["H2"] == pytest.approx(60 * 35.47e-3) and c["FC"] == pytest.approx(10 / (X_THAY * 59.5e3) * 6000)
    assert c["tong"] == pytest.approx(c["H2"] + c["FC"] + c["pin"] + c["dien"]) and 0.02 < c["pin"] < 1.0

# ---- Nghiên cứu v1.0 (scripts/nc*.py) ----
def _bai_toan_gia(h2=60.0, dx=0.02):
    """Bài toán thay linh kiện nhỏ, không mô phỏng: H2 không đổi theo mức già, FC già dx mỗi kỳ, pin mất 0,5% mỗi kỳ; được bay khi x ≤ 1,0 và pin mất ≤ 20%."""
    import nc5_thay_linh_kien as nc5
    b = nc5.BaiToan.__new__(nc5.BaiToan)
    b.cb, b.n = nc5.CanhBay(), 10.0
    b.X, b.S = np.linspace(0, 1.28, 65), np.arange(0.0, 30.0, 0.5)
    hinh = (len(b.X), len(b.S))
    b.h2, b.nap, b.dx = np.full(hinh, h2), np.full(hinh, 20.0), np.full(hinh, dx)
    b.ok = (b.X[:, None] <= 1.0 + 1e-9) & (b.S[None, :] <= 20.0)
    return nc5, b


def test_lich_thay_dung_het_linh_kien_khi_khong_co_loi_gi_khac():
    """Già đi không làm tốn thêm gì thì cách rẻ nhất là dùng tới đúng giới hạn còn bay được, và không rẻ hơn khi bị ép thay cùng lúc."""
    nc5, b = _bai_toan_gia()
    W, D, _ = b.giai()
    c, lan = b.doi_may(D)
    assert np.isfinite(c)
    fc = [z[2] for z in lan if z[1] in ("FC", "cả hai")]
    pin = [z[3] for z in lan if z[1] in ("pin", "cả hai")]
    assert min(fc) > 0.95 and min(pin) > 19.0                             # không thay sớm
    ca_hai, _ = b.doi_may(b.giai(hd=("giu", "ca"))[1])
    assert c <= ca_hai * 1.002                                            # cùng thước đo với hàm mục tiêu nên cách ít lựa chọn hơn không được rẻ hơn
    kem, _ = b.doi_may(np.where(b.X[:, None] >= 0.5, 3, 0) * np.ones_like(D))
    assert kem > 1.3 * c                                                  # thay ở nửa đời thì đắt hơn nhiều
    assert W[0, 0] <= b.giai(hd=("giu", "ca"))[0][0, 0] + 1e-2            # ít lựa chọn hơn thì không thể rẻ hơn


def test_lich_thay_som_hon_khi_gia_lam_ton_h2():
    """Càng già càng tốn H2 thì phải thay FC sớm hơn giới hạn bay được."""
    nc5, b = _bai_toan_gia()
    b.h2 = 60.0 + 3000.0 * np.maximum(b.X[:, None] - 0.4, 0) * np.ones_like(b.h2)
    c, lan = b.doi_may(b.giai()[1])
    assert max(z[2] for z in lan if z[1] in ("FC", "cả hai")) < 0.95


def test_do_dien_tro_cho_phep_giu_nguyen_cau_hinh_sieu_tu(monkeypatch):
    """Lỗi đã sửa: tên biến trùng làm khối lượng DC/DC bị ghi đè trong lúc dò."""
    import nc4_cat_ha_canh as nc4
    goi = []
    monkeypatch.setattr(nc4, "V", lambda v: goi.append(v[5]) or ((3.5,) * 3 if v[3] <= 0.030 else (2.0,) * 3))
    assert nc4.R_max(((), 5.0, "siêu tụ", 3.0, nc4.SC, 15.0)) == pytest.approx(0.030, abs=5e-4)
    assert {g[1:] for g in goi} == {nc4.SC}


def test_sieu_tu_do_gioi_han_dong_rieng_cho_luc_cat_va_luc_ha(monkeypatch):
    """Giới hạn dòng tốt nhất lúc cất và lúc hạ khác nhau và nằm giữa các nấc thô: vẫn phải tìm ra. Lúc cất không đạt ở mức nào thì báo không."""
    import nc4_cat_ha_canh as nc4
    monkeypatch.setattr(nc4, "V", lambda v: (3.08 - abs(v[5][0] - 5.3), 3.08 - abs(v[5][0] - 3.45), 0.35, 70.0))
    assert nc4.sc_dat((), 5.0, 15.0, 0.02, "siêu tụ", nc4.SC, 3.0, 4.0) == 3.5
    monkeypatch.setattr(nc4, "V", lambda v: (2.0, 3.5, 0.35, 70.0))
    assert nc4.sc_dat((), 5.0, 15.0, 0.02, "siêu tụ", nc4.SC, 3.0, 4.0) is None


def test_moc_toi_uu_khong_dat_hon_cach_khac():
    """Quy hoạch động biết trước tải thì không được đắt hơn HS quá sai số rời rạc, và HS phải rẻ hơn bám tải khi nguồn còn mới."""
    import chung as c
    p = c.Params()
    h, ke = c.ho_so(p, 3, 1.0), c.ho_so(p, None, 1.0)
    usd = {}
    for t in ("A", "HS"):
        r = run_mission(c.he(p, "mới"), h, c.dieu_khien(t, p, ke, c.he(p, "mới"))[0], record=False)[1]
        usd[t] = c.chi_phi_chuyen(p, r)["tong"] + c.quy_soc(p, r)
    r = c.bay_dp(p, "mới", h, nS=121, nP=41, buoc=20)
    usd["DP"] = c.chi_phi_chuyen(p, r)["tong"] + c.quy_soc(p, r)
    assert usd["DP"] < 1.02 * usd["HS"] < usd["A"], usd


def test_du_bao_h2_va_suy_muc_gia_fc():
    """Suy mức già FC từ công suất lớn nhất rồi dự báo H2: khớp mô phỏng bay êm, và nguồn già tốn hơn nguồn mới."""
    import chung as c
    p = c.Params()
    y = c.he(p, (1.0, 0.8, 5.0))
    x = c.x_tu_P_max(p, c.P_max_fc(p, y.fc_dV, y.fc_kho))
    assert abs(x - 1.0) < 0.03
    ke = c.ho_so(p, None, 2.0, V=19.0)
    e, _ = c.dieu_khien("HS", p, ke, y)
    r = run_mission(y, ke, e, record=False)[1]
    Pp = c.P_pin_theo_chuyen(p, ke, y.bat_aging.Q(), c.P_max_fc(p, y.fc_dV, y.fc_kho), R=y.bat_aging.R())[0]
    assert c.H2_du_kien(p, ke, Pp, (x, 0.8)) == pytest.approx(r["H2_g"], rel=0.05)
    assert c.H2_du_kien(p, ke, Pp, (0.0, 0.8)) < r["H2_g"]


def test_sieu_tu_duoc_nap_lai_khi_fc_gia():
    """FC già không dư công suất thì pin nạp lại siêu tụ trong hành trình, để siêu tụ đầy lúc hạ cánh."""
    import chung as c
    p = with_supercap(c.Params(), 2, C_lim=3.5)
    y = c.he(p, "già", soa=1.0)
    h = c.ho_so(p, None, 0.5)
    o, r = run_mission(y, h, c.dieu_khien("HS", p, h, y)[0])
    k = int(np.argmax(h["phase"] == "chuyen_ve"))
    assert o["V_sc"][k - 1] > 0.99 * p.sc.V_hold * p.sc.n_s


# ---- v1.1: sụt áp pin kiểm với cell 40 Ah mới và già [Wg13], điện áp hạ cánh dự kiến ----

def _wg13(hinh, cell, T, soc=50):
    import csv
    with open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "dien_tro_pin_wg13.csv"), encoding="utf-8") as f:
        return [(float(r["I_A"] or 0), float(r["gia_tri"])) for r in csv.DictReader(f) if (r["hinh"], r["cell"], float(r["T_C"]), float(r["SOC"])) == (hinh, cell, T, soc)]


@pytest.mark.parametrize("cell,hinh,E_s,R_ct,E_ct", [("A", "17", 4.1, 0.47, 70.0), ("C", "18", 14.9, 1.89, 59.0)])
def test_sut_ap_khop_cell_40Ah(cell, hinh, E_s, R_ct, E_ct):
    """Công thức sụt áp tả được số đo 0–25 °C, tới 4,25C, trên cell mới và cell già; n = 2 của v1.0 đoán thiếu sụt áp khi lạnh."""
    r0 = _wg13("8", cell, 25)[0][1]
    lech = {}
    for n in (2.0, 4.0):
        p = P.with_(**{"bat.n_series": 1, "bat.R0": 1e-3 * (r0 + R_ct), "batt.f_day": 0.0, "batt.f_ct": R_ct / (r0 + R_ct), "batt.E_s": 1e3 * E_s, "batt.E_ct": 1e3 * E_ct, "batt.n_bv": n})
        e = []
        for T in (0, 10, 25):
            b = BatteryPack(p, T_amb=T + 273.15); b.soc = 0.5
            e += [1e3 * b.sut_ap(I) / I / R - 1 for I, R in _wg13(hinh, cell, T) if I > 0]
        lech[n] = float(np.sqrt(np.mean(np.square(e))))
    assert lech[4.0] < 0.065 and lech[2.0] > 2 * lech[4.0]


def test_day_noi_khong_gia():
    y = System(P)
    y.bat_aging.R_inc = 100.0
    assert y.bat_aging.R() == pytest.approx(P.bat.R0 * (1 + (1 - P.batt.f_day)))


def test_dien_ap_du_kien():
    """Công thức đoán điện áp cất và hạ cánh khớp mô phỏng đầy đủ khi bay êm; giới hạn điện trở chặt dần khi trời lạnh."""
    from uavsim.do_muc_gia import P_max_fc, P_pin_theo_chuyen, R_cho_phep, V_du_kien
    gh = []
    for T, x, s, tang, sai in ((15.0, 0.0, 0.0, 0.0, 0.005), (15.0, 1.2, 15.0, 120.0, 0.005), (-5.0, 1.2, 10.0, 40.0, 0.01), (-10.0, 1.2, 10.0, 60.0, 0.02)):
        h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0, dT=T - 15.0, V_a=19.0 if x else 21.0))
        y = System(P)
        y.fc_dV = x * P.fca.dV_EoL
        y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = 0.8 * y.fc_dV, s, tang
        Pm, Q, Rb = P_max_fc(P, y.fc_dV, y.fc_kho), y.bat_aging.Q(), y.bat_aging.R()
        Pp, L, _, E = P_pin_theo_chuyen(P, h, Q, Pm, R=Rb)
        ht = h["phase"] == "hanh_trinh"
        for deu in (False, True):                       # FC phát hết sức, hoặc giữ đều cả trong các pha thẳng đứng
            r = run_mission(y, h, ems.HangSo(P_tb=float(h["P_load"][ht].mean()), SOC_giu=L, ke_hoach=(h["t"][ht][-1] / 3600, E, 430.0), deu_ca_vtol=deu), record=False)[1]
            assert V_du_kien(P, h, Q, Rb, Pm, deu_ca_vtol=deu) == pytest.approx((r["V_cat_min"] / 6, r["V_ha_min"] / 6), abs=sai)
        gh.append(R_cho_phep(P, h, Q, Pm))
        assert min(V_du_kien(P, h, Q, gh[-1], Pm)) == pytest.approx(3.0, abs=0.01)
    assert gh[2] < 0.8 * gh[1]


def test_giu_am_pin_bang_khi_thai():
    """Không khí quanh pin ấm hơn thì pin nóng hơn lúc hạ cánh và sụt áp ít hơn; dự đoán trước bay cũng thấy điều đó."""
    from uavsim.do_muc_gia import V_du_kien
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0, dT=-20.0))
    e = ems.ChiaTai(P_pin=200.0, tau=60.0, hoi=True, SOC_giu=0.35)
    q = P.with_(**{"batt.dT_quanh": 20.0})
    a, b = (run_mission(System(x), h, e, record=False)[1] for x in (P, q))
    assert b["T_bat_end_K"] > a["T_bat_end_K"] + 8 and b["V_ha_min"] > a["V_ha_min"] + 0.3
    assert b["V_cat_min"] == pytest.approx(a["V_cat_min"], abs=0.05)              # lúc cất cánh pin chưa kịp ấm
    assert V_du_kien(q, h, 30.0, 0.02, 700.0)[1] > V_du_kien(P, h, 30.0, 0.02, 700.0)[1] + 0.05


def test_giu_deu_ca_vtol():
    """Bản giữ đều: FC đổi công suất ít hơn, điện áp pin lúc hạ thấp hơn; pin hụt so với kế hoạch hoặc được yêu cầu thì FC phát hết sức lúc hạ."""
    h = build_profile(P, Scenario(t_cruise=3600, h_cruise=100.0))
    ht, ha = h["phase"] == "hanh_trinh", h["phase"] == "ha_canh"
    k = dict(P_tb=float(h["P_load"][ht].mean()), SOC_giu=0.35, ke_hoach=(h["t"][ht][-1] / 3600, 300.0, 400.0))
    o = {t: run_mission(System(P), h, ems.HangSo(**k, **z)) for t, z in (("het", {}), ("deu", {"deu_ca_vtol": True}), ("ha", {"deu_ca_vtol": True, "het_suc_ha": True}))}
    P_ha = {t: float(x[0]["P_fc"][ha].max()) for t, x in o.items()}
    assert P_ha["deu"] < 0.8 * P_ha["het"] and P_ha["ha"] == pytest.approx(P_ha["het"], rel=0.01)
    assert o["deu"][1]["fc_breakdown_uV"]["chuyen_tai"] < 0.7 * o["het"][1]["fc_breakdown_uV"]["chuyen_tai"]
    assert o["deu"][1]["V_ha_min"] <= o["het"][1]["V_ha_min"] and o["deu"][1]["V_cat_min"] < o["het"][1]["V_cat_min"]
    e = ems.HangSo(**{**k, "SOC_giu": 0.99}, deu_ca_vtol=True)          # đặt mức chừa cao hơn SOC lúc hạ: coi như pin hụt so với kế hoạch
    assert float(run_mission(System(P), h, e)[0]["P_fc"][ha].max()) == pytest.approx(P_ha["het"], rel=0.01)


def test_hs_chuyen_keo_dai():
    """Hành trình dài hơn dự kiến 30% (gió ngược, phải chờ): HS phải chỉnh tiếp để pin không cạn quá mức chừa; lần chỉnh cuối khi còn 10 phút giữ SOC lúc hạ sát kế hoạch."""
    from uavsim.do_muc_gia import P_max_fc, P_pin_theo_chuyen
    ke = build_profile(P, Scenario(t_cruise=3600, h_cruise=100.0))
    ht = ke["phase"] == "hanh_trinh"
    Pp, L, _, E = P_pin_theo_chuyen(P, ke, P.bat.Q0, P_max_fc(P, 0.0, 0.0), R=P.bat.R0)
    tb = float(ke["P_load"][ht].mean())
    for k in (1.0, 1.3):
        for ck, cuoi, hut in ((1800.0, 600.0, 0.01), (1e9, 0.0, 0.03)):               # đặt một lần thì SOC lúc hạ kém chính xác hơn
            e = ems.HangSo(P_tb=tb, SOC_giu=L, ke_hoach=(ke["t"][ht][-1] / 3600, E, 0.6 * tb), chu_ky=ck, cuoi=cuoi, deu_ca_vtol=True)
            r = run_mission(System(P), build_profile(P, Scenario(t_cruise=k * 3600, h_cruise=100.0)), e, record=False)[1]
            assert L - hut < r["SOC_ha"] < L + 0.06


def test_can_h2_giua_chuyen_van_dat_neu_pin_bay_not_duoc():
    """Bám tải chuyến 2,5 giờ: gần hết H2 thì tắt FC, bình còn 3%, pin bay nốt được nên chuyến vẫn đạt; trước v1.1 bị tính là hỏng."""
    h = build_profile(P, Scenario(t_cruise=9000, h_cruise=100.0))
    s = run_mission(System(P), h, ems.LoadFollowing(), record=False)[1]
    assert can_H2(s) and s["H2_g"] == pytest.approx((1 - P.fc.H2_giu) * P.fc.H2_mass, abs=0.1)
    assert dat_nhiem_vu(P, s) == [] and s["SOC_ha"] > 0.4


def test_sut_ap_cham():
    """Phần sụt áp chậm: tắt thì đúng công thức gốc; bật thì đỉnh ngắn sụt ít hơn, giữ dòng lâu thì về mức ổn định, và dòng giải ra vẫn cho đúng công suất."""
    q = P.with_(**{"batt.f_cham": 0.5, "batt.tau_cham": 20.0})
    a, b = BatteryPack(P, 288.15), BatteryPack(q, 288.15)
    goc = a.sut_ap(120.0)
    assert b.sut_ap(120.0) < 0.62 * goc
    I, ok = b.current_for(2500.0)
    assert ok and I * b.V_term(I) == pytest.approx(2500.0, rel=1e-6)
    for _ in range(200):
        b.step(120.0, 1.0)
    b.soc, b.T = a.soc, a.T
    assert b.sut_ap(120.0) == pytest.approx(goc, rel=1e-3)


def test_suy_dien_tro_tu_lan_cat_canh():
    """Điện trở suy từ điện áp thấp nhất lúc cất cánh trả lại đúng điện trở đã dùng; tỉ số xung 10 s / 30 s chỉ chia cho phần cell."""
    from uavsim.do_muc_gia import P_max_fc, R_tu_cat_canh, V_du_kien
    h = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0, dT=-10.0))
    Pm, d = P_max_fc(P, 0.0, 0.0), P.batt.f_day * P.bat.R0
    V = V_du_kien(P, h, 30.0, 0.022, Pm)[0]
    assert R_tu_cat_canh(P, h, 30.0, Pm, V) == pytest.approx(0.022, abs=1e-4)
    assert R_tu_cat_canh(P, h, 30.0, Pm, V, ti_so=0.8) == pytest.approx(d + (0.022 - d) / 0.8, abs=2e-4)
    nang = P.with_(**{"aero.P_hover": 1.1 * P.aero.P_hover})               # treo nặng hơn dự kiến thì cũng thấy ngay ở lần cất cánh
    y = System(nang); y.bat_aging.R_inc = 100 * (0.022 / P.bat.R0 - 1) / (1 - P.batt.f_day)
    e = ems.HangSo(P_tb=700.0, SOC_giu=0.35, ke_hoach=(2.0, 700.0, 400.0))
    s = run_mission(y, build_profile(nang, Scenario(t_cruise=7200, h_cruise=100.0, dT=-10.0)), e, record=False)[1]
    assert R_tu_cat_canh(P, h, 32.0, Pm, s["V_cat_min"] / 6) > 0.0235


def test_hs_qua_gio_theo_tai_that():
    """Chuyến kéo dài mà tải thật cao hơn dự kiến 60 W: HS dùng tải vừa đo nên SOC vẫn giữ sát mức chừa."""
    from uavsim.do_muc_gia import P_max_fc, P_pin_theo_chuyen
    ke = build_profile(P, Scenario(t_cruise=3600, h_cruise=100.0))
    ht = ke["phase"] == "hanh_trinh"
    Pp, L, _, E = P_pin_theo_chuyen(P, ke, P.bat.Q0, P_max_fc(P, 0.0, 0.0), R=P.bat.R0)
    tb = float(ke["P_load"][ht].mean())
    h = build_profile(P, Scenario(t_cruise=1.6 * 3600, h_cruise=100.0))
    h = {**h, "P_load": np.where(h["phase"] == "hanh_trinh", h["P_load"] + 60.0, h["P_load"])}
    k = dict(P_tb=tb, SOC_giu=L, ke_hoach=(ke["t"][ht][-1] / 3600, E, 0.6 * tb), deu_ca_vtol=True)
    s, t = (run_mission(System(P), h, ems.HangSo(**k, chinh_tiep=x), record=False)[1]["SOC_ha"] for x in (True, False))
    assert L - 0.02 < s < L + 0.03 and t < s - 0.10


def test_ha_canh_lan_hai():
    """Phải bỏ lần hạ đầu rồi hạ lại: tốn thêm năng lượng và điện áp pin lúc hạ thấp hơn, SOC lúc bắt đầu hạ không đổi."""
    a, b = (run_mission(System(P), build_profile(P, Scenario(t_cruise=3600, h_cruise=100.0, ha_canh=x)), ems.ChiaTai(P_pin=300.0, hoi=True, SOC_giu=0.35), record=False)[1] for x in ("thuc", "lai"))
    assert b["SOC_ha"] == pytest.approx(a["SOC_ha"], abs=1e-9) and b["SOC_end"] < a["SOC_end"] - 0.03 and b["V_ha_min"] < a["V_ha_min"]


def test_chua_pin_theo_dien_tro():
    """Pin càng già hoặc trời càng lạnh thì chừa càng nhiều pin; đủ điện áp thì giữ mức tối thiểu; quá già thì báo không bay được. HS hạ cánh đúng mức đã chọn."""
    import chung as c
    p = c.Params().with_(**{"aero.tai": "Q25"})                          # thử đúng phần chọn mức chừa; với đỉnh chuyển tiếp 5.264 W thì ở −5 °C chỗ hỏng là lúc cất cánh, chừa thêm pin không giúp được
    y = c.he(p, "già vừa")
    Q, Pm = y.bat_aging.Q(), c.P_max_fc(p, y.fc_dV, y.fc_kho)
    lanh, mat = c.ho_so(p, None, 2.0, -20.0), c.ho_so(p, None, 2.0, 0.0)
    b = [c.muc_chua(p, lanh, Q, Pm, R)[0] for R in (0.009, 0.0135, 0.015)]
    assert b[0] == 0.05 < b[1] < b[2] and c.muc_chua(p, mat, Q, Pm, 0.015)[0] == 0.05
    assert c.du_ap(c.V_du_kien(p, lanh, Q, 0.015, Pm, b[2])) >= 0 > c.du_ap(c.V_du_kien(p, lanh, Q, 0.015, Pm))
    assert c.muc_chua(p, lanh, Q, Pm, 0.045)[2] is False
    y = c.he(p, "già vừa", R=0.015)
    e, cho = c.dieu_khien("HS", p, lanh, y)
    r = run_mission(y, lanh, e, record=False)[1]
    assert cho and r["SOC_ha"] == pytest.approx(0.30 + b[2], abs=0.015) and r["V_ha_min"] / 6 > c.V_CHO_BAY - 0.01


def test_sieu_tu_gioi_han_dong_rieng_luc_ha():
    """C_lim_ha bỏ trống thì như dùng một giới hạn cho cả chuyến; đặt riêng thì chỉ lúc hạ cánh đổi."""
    from uavsim import with_supercap
    ho = lambda **k: with_supercap(P, 2, **k)
    bay = lambda p: run_mission(System(p), build_profile(p, Scenario(t_cruise=1800, h_cruise=100.0, ha_canh="thuc")), ems.ChiaTai(P_pin=600.0, SOC_giu=0.35), record=False)[1]
    a, b, c = bay(ho(C_lim=3.5)), bay(ho(C_lim=3.5, C_lim_ha=3.5)), bay(ho(C_lim=3.5, C_lim_ha=2.5))
    assert a["V_ha_min"] == b["V_ha_min"] and a["V_cat_min"] == b["V_cat_min"] == c["V_cat_min"]
    assert c["V_ha_min"] != a["V_ha_min"]


def test_ke_hoach_bay_co_sieu_tu():
    """Fuel cell mới, pin 5 °C đã mất 15%: có siêu tụ thì phần dư điện áp cho bay lớn hơn không có; pin còn khoẻ thì chừa mức tối thiểu."""
    import chung as c
    import nc5_thay_linh_kien as nc5
    cb = nc5.CanhBay("HS", 1.0, dT=-10.0, sc=(2, 1.0))
    p = c.Params()
    y, ke = c.he(p, (0.0, 0.8, 15.0)), c.ho_so(p, None, 2.0, -10.0)
    khong = c.muc_chua(p, ke, y.bat_aging.Q(), c.P_max_fc(p, y.fc_dV, y.fc_kho), y.bat_aging.R())[1]
    assert nc5.ke_hoach_sc(cb, 0.8, 0.0, 15.0)[3] > khong + 0.02
    assert nc5.ke_hoach_sc(nc5.CanhBay("HS", 1.0, sc=(2, 0.0)), 0.8, 0.0, 0.0)[2] == 0.05


def test_cat_canh_xong_thi_chi_con_xet_luc_ha():
    """Trời lạnh, pack 20 mΩ, fuel cell mới: chưa cất thì không cho bay vì điện áp lúc cất dưới ngưỡng; đã cất xong thì chừa nhiều pin là đủ để hạ."""
    import chung as c
    p = c.Params()
    y, lanh = c.he(p, "mới"), c.ho_so(p, None, 2.0, -20.0)
    Q, Pm = y.bat_aging.Q(), c.P_max_fc(p, y.fc_dV, y.fc_kho)
    assert not c.muc_chua(p, lanh, Q, Pm, 0.020)[2]
    bien, _, ok = c.muc_chua(p, lanh, Q, Pm, 0.020, nguong=(c.V_CHO_BAY, 0.0))
    assert ok and bien > 0.10


def test_gioi_han_dien_ap_stack():
    """[Pro300] §3.3: mọi điểm trong bảng công suất có điện áp ≥ 24 V và công suất ≤ 300 W; stack càng già thì công suất dùng được càng thấp."""
    from uavsim.do_muc_gia import P_max_fc
    Pm = []
    for x in np.linspace(0, 3.2, 17):
        s = FuelCellStack(P)
        s.dV_cell_uV, s.dV_kho_uV = x * P.fca.dV_EoL, 0.8 * x * P.fca.dV_EoL
        s.build_table()
        I = s._table[1]
        U = s.V(I)
        assert U.min() > 24.0 - 1e-3 and (U * I).max() <= 300.0 + 1e-3 and s.P_net_max >= 0
        Pm.append(P_max_fc(P, s.dV_cell_uV, s.dV_kho_uV))
    assert np.all(np.diff(Pm) < 0) and Pm[0] == pytest.approx(793, abs=3) and Pm[6] == pytest.approx(500, abs=5)
    bo, thap = P.with_(**{"fc.V_min": 0.0}), P.with_(**{"fc.V_min": 22.0})
    gia = (1.2 * P.fca.dV_EoL, 0.96 * P.fca.dV_EoL)
    assert P_max_fc(P, *gia) < P_max_fc(thap, *gia) < P_max_fc(bo, *gia) == pytest.approx(616, abs=3)


def test_mo_phong_khong_keo_stack_duoi_24V():
    y = System(P); y.fc_dV, y.fc_kho = 1.2 * P.fca.dV_EoL, 0.96 * P.fca.dV_EoL
    o, _ = run_mission(y, build_profile(P, Scenario(t_cruise=1200)), ems.LoadFollowing())
    chay = o["I_fc"] > 0
    assert o["V_fc"][chay].min() > 23.9


def test_tai_cat_ha_canh_theo_bang_65():
    """v1.3: công suất cất, chuyển tiếp, hạ cánh theo [39, 2024, Bảng 6.5]; "Q25" giữ hồ sơ cũ."""
    h = build_profile(P, Scenario(t_cruise=600.0, h_cruise=100.0, V_a=19.0)); av = P.aero.P_avionics
    pha = lambda h, x: h["P_load"][h["phase"] == x] - av
    assert pha(h, "cat_canh").max() == pytest.approx(4230.0, rel=1e-6)
    t = pha(h, "chuyen_tiep")
    assert t[:5] == pytest.approx(5264.0, rel=1e-6) and t[5:].max() < 2850.0
    ha = pha(h, "ha_canh")
    assert ha.mean() == pytest.approx(3036.0, rel=1e-6) and ha.max() == pytest.approx(3450.0, rel=1e-6) and ha.min() > 2850.0
    cu = build_profile(P.with_(**{"aero.tai": "Q25"}), Scenario(t_cruise=600.0, h_cruise=100.0, V_a=19.0))
    assert cu["P_load"].max() - av == pytest.approx(3983.0, abs=1.0) and pha(cu, "ha_canh").max() == pytest.approx(2850.0, rel=1e-6)
    x = h["phase"] == "hanh_trinh"
    assert np.array_equal(h["P_load"][x], cu["P_load"][cu["phase"] == "hanh_trinh"])


def test_sieu_tu_khong_vuot_gioi_han_dcdc():
    """v1.3: DC/DC của siêu tụ không cấp quá 1700 W lên bus và không kéo quá 90 A từ siêu tụ."""
    from uavsim import with_supercap
    from uavsim.supercap import SupercapBank
    b = SupercapBank(with_supercap(P, 2))
    ra = [b.step(5000.0, 1.0, 288.15) for _ in range(12)]
    assert ra[0] == pytest.approx(1700.0, rel=0.01) and max(ra) <= 1700.0 * 1.001
    assert b.I_cell_max <= 45.0 + 1e-6
