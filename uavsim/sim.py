"""Vòng mô phỏng một nhiệm vụ và vòng đời nhiều nhiệm vụ (FC + Pin + Siêu tụ, hỗ trợ suy giảm khi bay)."""
import math
import numpy as np
from .atmosphere import isa
from .fuelcell import FuelCellStack, FCDegradation
from .battery import BatteryPack, BatDegradation, arrhenius_T_eq
from .supercap import SuperCapPack, SCDegradation
from .ems import EMSState


class System:
    """Trạng thái sức khoẻ lâu dài của hệ nguồn (FC, Pin, Siêu tụ) mang qua các nhiệm vụ."""

    def __init__(self, p):
        self.p = p
        self.fc_dV = 0.0                 # µV/cell, tích luỹ
        self.bat_aging = BatDegradation(p)
        self.sc_aging = SCDegradation(p)
        self.n_missions = 0

    @property
    def SOH_fc(self):
        return 1.0 - self.fc_dV / self.p.fca.dV_EoL

    @property
    def SOH_bat(self):
        return self.bat_aging.SOH

    @property
    def SOH_sc(self):
        return self.sc_aging.SOH


def _fade_factor(frac, start_frac, end_delta):
    if frac <= start_frac or end_delta == 0.0:
        return 0.0
    u = (frac - start_frac) / max(1.0 - start_frac, 1e-9)
    return end_delta * min(max(u, 0.0), 1.0)


def run_mission(sys_, profile, ems, record=True, online_aging=True, fade=None):
    """Mô phỏng một nhiệm vụ (không làm thay đổi sys_; cập nhật sys_ qua apply_aging).

    - online_aging=True: lão hoá vật lý tích luỹ ngay trong chuyến bay lên bản sao cục bộ của FC/Pin/SC.
    - fade: đối tượng FadeScenario tuỳ chọn để tạo suy giảm hiệu suất rõ rệt trong 1 chuyến bay thí nghiệm.
    """
    p = sys_.p
    f, b, s_par = p.fc, p.bat, p.sc
    dt = profile["dt"]
    n = len(profile["P_load"])
    dT_day = profile.get("dT", 0.0)
    T_amb0 = isa(profile["z_msl"][0], dT_day)[0]

    # Khởi tạo bản sao cục bộ cho chuyến bay
    stack = FuelCellStack(p)
    stack.dV_cell_uV = sys_.fc_dV
    bat_age = sys_.bat_aging.copy()
    sc_age = sys_.sc_aging.copy()

    bat = BatteryPack(p, T_amb=T_amb0)
    bat.Q, bat.R25 = bat_age.Q(), bat_age.R()

    sc = SuperCapPack(p, T_amb=T_amb0)
    sc.C, sc.R25 = sc_age.C(), sc_age.R()

    deg = FCDegradation(p)
    deg.start()

    if hasattr(ems, "reset"):
        ems.reset()
    is_3source = hasattr(ems, "decide")

    tables = {}

    def table_for(z, dv_key=0.0, hs_key=1.0):
        # Khi lão hoá/suy giảm đang đổi theo thời gian, làm mới bảng theo ngưỡng nhỏ để tối ưu tốc độ
        key = (max(round(z / 10.0) * 10.0, 0.0), round(dv_key, 1), round(hs_key, 4))
        if key not in tables:
            stack.build_table(isa(key[0], dT_day)[1])
            tables[key] = stack._table
        stack._table = tables[key]
        return stack.P_net_max, stack.P_net_opt, stack.eta_max

    P_rated_tot = f.n_stack * f.P_rated
    h2_left = f.H2_mass

    keys = ("P_fc", "P_bat", "P_sc", "I_fc", "V_fc", "eta_fc",
            "I_bat", "V_bat", "soc", "I_sc", "V_sc", "soc_sc", "h2", "T_bat", "T_sc")
    out = {k: np.zeros(n) for k in keys} if record else None
    w_Ah, T_hist = np.zeros(n), np.zeros(n)
    T_sc_hist = np.zeros(n)

    P_prev, fc_on = 0.0, True
    I_fc_prev, I_bat_prev, I_sc_prev = 0.0, 0.0, 0.0
    V_fc_prev = float(stack.V(0.0, isa(profile["z_msl"][0], dT_day)[1]))
    V_bat_prev = bat.V_oc()
    V_sc_prev = sc.V_oc

    soc_min = bat.soc
    soc_sc_min = sc.soc
    Ah, t_dis, t_chg, chg_Ah = 0.0, 0.0, 0.0, 0.0
    sc_stress_h = 0.0
    t_infeasible, t_h2_empty, E_unmet_Wh = 0.0, None, 0.0
    I_bat_peak = 0.0
    I_sc_peak = 0.0
    eta_fc_sum, t_fc_active = 0.0, 0.0

    R_bat_base = bat_age.R()
    R_sc_base = sc_age.R()
    C_sc_base = sc_age.C()
    healthy_ref_stack = FuelCellStack(p)

    for k in range(n):
        P_load = profile["P_load"][k]
        z_k = profile["z_msl"][k]
        T_amb_k, p_amb_k, _ = isa(z_k, dT_day)

        # Áp dụng kịch bản suy giảm trong khi bay (nếu có)
        if fade is not None:
            frac = k / max(n - 1, 1)
            stack.health_scale = max(1.0 - _fade_factor(frac, fade.start_frac, fade.fc_health_drop), 0.3)
            bat.R25 = R_bat_base * (1.0 + _fade_factor(frac, fade.start_frac, fade.bat_r_mult_extra))
            sc.R25 = sc_age.R() * (1.0 + _fade_factor(frac, fade.start_frac, fade.sc_r_mult_extra))
            sc.C = max(sc_age.C() * (1.0 - _fade_factor(frac, fade.start_frac, fade.sc_c_drop)), 0.1 * s_par.C0)

        Pmax_stack, Popt_stack, eta_max_fc = table_for(z_k, stack.dV_cell_uV, stack.health_scale)
        Pmax_tot = max(0.0, f.n_stack * Pmax_stack)
        Popt_tot = max(0.0, f.n_stack * Popt_stack)

        # SOH hiện thời (gồm cả suy giảm trong chuyến bay)
        soh_fc_now = max(1.0 - stack.dV_cell_uV / p.fca.dV_EoL, 0.0) * stack.health_scale
        soh_bat_now = min(bat_age.SOH, max(1.0 - (bat.R25 / max(p.bat.R0, 1e-6) - 1.0) / (p.bata.R_EoL / 100.0), 0.0))
        soh_sc_now = min(sc_age.SOH, max(1.0 - (sc.R25 / max(s_par.R0, 1e-6) - 1.0) / (p.sca.R_EoL / 100.0), 0.0))

        P_sc_dis_max, P_sc_chg_max = sc.max_bus_powers(dt)

        if is_3source:
            v_fc_healthy = float(healthy_ref_stack.V(I_fc_prev, p_amb_k))
            st = EMSState(
                t=profile["t"][k], dt=dt, P_load=P_load,
                P_fc_prev=P_prev, P_fc_rated=P_rated_tot, P_fc_max=Pmax_tot,
                P_fc_opt=Popt_tot, eta_dc=f.eta_dc,
                eta_fc=stack.efficiency(I_fc_prev, p_amb_k) if I_fc_prev > 0.2 else eta_max_fc,
                eta_fc_max=eta_max_fc,
                soc_bat=bat.soc, V_oc_bat=bat.V_oc(), V_bat_meas=V_bat_prev, I_bat_prev=I_bat_prev,
                R_bat=bat.R, R_bat_nom=p.bat.R0, P_bat_max=bat.P_max_discharge(), T_bat=bat.T,
                soc_sc=sc.soc, V_sc=sc.V_oc, V_sc_meas=V_sc_prev, I_sc_prev=I_sc_prev,
                R_sc=sc.R, R_sc_nom=s_par.R0, eta_sc_dc=s_par.eta_dc,
                P_sc_max_dis=P_sc_dis_max, P_sc_max_chg=P_sc_chg_max, T_sc=sc.T,
                soh_fc=soh_fc_now, soh_bat=soh_bat_now, soh_sc=soh_sc_now,
                V_fc_meas=V_fc_prev, I_fc_prev=I_fc_prev, V_fc_healthy_ref=v_fc_healthy,
            )
            P_fc_cmd, P_sc_cmd = ems.decide(st)
        else:
            P_fc_cmd = ems(P_load, bat.soc, P_prev, dt, P_rated_tot, f.eta_dc)
            P_sc_cmd = 0.0

        was_fc_on = fc_on and Pmax_tot > 0.0
        if was_fc_on:
            P_fc = min(max(P_fc_cmd, 0.0), Pmax_tot)
            # Khi pin đầy (và không dùng SC hấp thụ), hạ P_fc để không sạc quá SOC_max
            if bat.soc >= b.SOC_max and f.eta_dc * P_fc > P_load - (P_sc_cmd if is_3source else 0.0):
                P_fc = max((P_load - max(min(P_sc_cmd, 0.0), -P_sc_chg_max)) / f.eta_dc, 0.0)
            I_fc = stack.current_for(P_fc / f.n_stack)
            h2_req = f.n_stack * stack.h2_rate(I_fc) * dt
            if h2_req >= h2_left:
                # Hết H2 giữa bước dt: chia tỉ lệ công suất cho phần năng lượng còn lại rồi tắt FC
                frac_h2 = max(h2_left / h2_req, 0.0) if h2_req > 0 else 0.0
                P_fc *= frac_h2
                h2_left = 0.0
                fc_on = False
                if t_h2_empty is None:
                    t_h2_empty = profile["t"][k] + frac_h2 * dt
            else:
                h2_left -= h2_req
            V_fc = float(stack.V(I_fc, p_amb_k))
            eta_fc_k = stack.efficiency(I_fc, p_amb_k)
        else:
            P_fc = I_fc = V_fc = eta_fc_k = 0.0
            fc_on = False

        deg.step(P_fc / f.n_stack, (P_fc - P_prev) / f.n_stack, dt, on=was_fc_on)
        if online_aging and was_fc_on:
            stack.dV_cell_uV = sys_.fc_dV + deg.dV()
        P_prev = P_fc

        if P_fc > 1.0:
            eta_fc_sum += eta_fc_k * dt
            t_fc_active += dt

        # Thực thi Siêu tụ (nếu sử dụng EMS 3 nguồn)
        if is_3source:
            # Không cho SC xả/sạc quá giới hạn làm pin vượt SOC_max
            if bat.soc >= b.SOC_max and P_sc_cmd > P_load - f.eta_dc * P_fc:
                P_sc_cmd = P_load - f.eta_dc * P_fc
            P_sc_act, I_sc, _ = sc.step_power(P_sc_cmd, dt)
        else:
            P_sc_act, I_sc = 0.0, 0.0

        # Pin gánh phần công suất còn lại trên bus
        P_bat_req = P_load - f.eta_dc * P_fc - P_sc_act
        I_bat, ok = bat.current_for(P_bat_req)
        P_bat_act = bat.power_for(I_bat)
        if not ok or bat.soc <= 0.0:
            t_infeasible += dt
            E_unmet_Wh += max(P_bat_req - P_bat_act, 0.0) * dt / 3600.0

        bat.step(I_bat, dt)
        w_Ah[k], T_hist[k] = abs(I_bat) * dt, bat.T
        T_sc_hist[k] = sc.T
        bat.step_thermal(I_bat, T_amb_k, dt)
        if is_3source:
            dt_eff_sc = sc_age.stress_step(sc.V_oc, I_sc, sc.T, dt)
            sc_stress_h += dt_eff_sc
            if online_aging:
                sc_age.apply_stress(dt_eff_sc)
                sc.C = sc_age.C() * (1.0 - _fade_factor(k / max(n - 1, 1), fade.start_frac, fade.sc_c_drop) if fade else 1.0)
            sc.step_thermal(I_sc, T_amb_k, dt)

        soc_min = min(soc_min, bat.soc)
        soc_sc_min = min(soc_sc_min, sc.soc)
        I_bat_peak = max(I_bat_peak, abs(I_bat))
        I_sc_peak = max(I_sc_peak, abs(I_sc))
        Ah += abs(I_bat) * dt / 3600.0
        if I_bat > 0:
            t_dis += dt
        elif I_bat < 0:
            t_chg += dt
            chg_Ah += -I_bat * dt / 3600.0

        I_fc_prev, I_bat_prev, I_sc_prev = I_fc, I_bat, I_sc
        V_fc_prev = V_fc
        V_bat_prev = bat.V_term(I_bat)
        V_sc_prev = sc.V_term(I_sc)

        if record:
            vals = (
                ("P_fc", P_fc), ("P_bat", P_bat_req), ("P_sc", P_sc_act),
                ("I_fc", I_fc), ("V_fc", V_fc), ("eta_fc", eta_fc_k),
                ("I_bat", I_bat), ("V_bat", V_bat_prev), ("soc", bat.soc),
                ("I_sc", I_sc), ("V_sc", V_sc_prev), ("soc_sc", sc.soc),
                ("h2", f.H2_mass - h2_left), ("T_bat", T_hist[k]), ("T_sc", T_sc_hist[k]),
            )
            for key, v in vals:
                out[key][k] = v

    cr_eq = (chg_Ah / (t_chg / 3600.0)) / bat.Q if t_chg > 0 else 0.0
    summary = {
        "H2_g": f.H2_mass - max(h2_left, 0.0),
        "t_h2_empty_s": t_h2_empty,
        "SOC_end": bat.soc,
        "SOC_min": soc_min,
        "SOC_sc_min": soc_sc_min,
        "SOC_sc_end": sc.soc,
        "SOC_violation": soc_min < b.SOC_min,
        "t_bat_infeasible_s": t_infeasible,
        "E_unmet_Wh": E_unmet_Wh,
        "Ah_throughput": Ah,
        "Ratio": t_dis / max(t_dis + t_chg, dt),
        "CR_eq": cr_eq,
        "fc_dV_uV": deg.dV(),
        "fc_breakdown_uV": deg.breakdown(),
        "fc_hours": {"thap": deg.t_low, "trung_binh": deg.t_mid, "cao": deg.t_high, "tat": deg.t_off},
        "eta_fc_mean": eta_fc_sum / t_fc_active if t_fc_active > 0 else 0.0,
        "sc_stress_h": sc_stress_h,
        "T_bat_max_K": float(T_hist.max()),
        "T_bat_end_K": float(bat.T),
        "T_sc_max_K": float(T_sc_hist.max()),
        "T_eq_S_K": arrhenius_T_eq(w_Ah, T_hist, p.bata.Ea_S) if p.batt.on else b.T_cell,
        "T_eq_R_K": arrhenius_T_eq(w_Ah, T_hist, p.bata.Ea_R) if p.batt.on else b.T_cell,
        "I_bat_peak_C": float(I_bat_peak / bat.Q),
        "I_sc_peak_A": float(I_sc_peak),
    }
    if record:
        out.update({k: profile[k] for k in ("t", "P_load", "phase", "z_msl")})
    return out, summary


def apply_aging(sys_, summary, n_repeat=1):
    """Cộng lão hoá của n_repeat nhiệm vụ giống nhau vào trạng thái hệ thống."""
    sys_.fc_dV += n_repeat * summary["fc_dV_uV"]
    sys_.bat_aging.apply_mission(
        n_repeat * summary["Ah_throughput"],
        summary["SOC_min"],
        summary["Ratio"],
        summary["CR_eq"],
        T=summary["T_eq_S_K"],
        T_R=summary["T_eq_R_K"],
    )
    sys_.sc_aging.apply_mission(n_repeat * summary.get("sc_stress_h", 0.0))
    sys_.n_missions += n_repeat


def run_lifetime(p, profile, ems, missions_per_block=50, max_missions=20000, online_aging=True):
    """Lặp nhiệm vụ đến khi FC, Pin hoặc Siêu tụ chạm EoL (nội suy tuyến tính ở khối cuối)."""
    sys_ = System(p)
    hist = []
    while (sys_.n_missions < max_missions
           and sys_.SOH_fc > 0 and sys_.SOH_bat > 0 and sys_.SOH_sc > 0):
        prev_n = sys_.n_missions
        prev_soh = (sys_.SOH_fc, sys_.SOH_bat, sys_.SOH_sc)
        _, s = run_mission(sys_, profile, ems, record=False, online_aging=online_aging)
        hist.append({
            "mission": sys_.n_missions,
            "SOH_fc": sys_.SOH_fc,
            "SOH_bat": sys_.SOH_bat,
            "SOH_sc": sys_.SOH_sc,
            "H2_g": s["H2_g"],
            "SOC_min": s["SOC_min"],
            "SOC_violation": s["SOC_violation"],
            "fc_dV_uV": s["fc_dV_uV"],
            "T_bat_max_K": s["T_bat_max_K"],
            "I_bat_peak_C": s["I_bat_peak_C"],
        })
        step_n = min(missions_per_block, max_missions - sys_.n_missions)
        apply_aging(sys_, s, step_n)
        # Nếu vừa vượt qua EoL trong khối này, nội suy tuyến tính số nhiệm vụ chạm EoL
        cur_soh = (sys_.SOH_fc, sys_.SOH_bat, sys_.SOH_sc)
        if min(cur_soh) <= 0.0 < min(prev_soh):
            fracs = [
                p0 / max(p0 - c0, 1e-12)
                for p0, c0 in zip(prev_soh, cur_soh) if c0 <= 0.0 < p0
            ]
            sys_.n_missions_eol = prev_n + min(fracs) * step_n
    if not hasattr(sys_, "n_missions_eol"):
        sys_.n_missions_eol = None if min(sys_.SOH_fc, sys_.SOH_bat, sys_.SOH_sc) > 0 else float(sys_.n_missions)
    hist.append({
        "mission": sys_.n_missions,
        "SOH_fc": sys_.SOH_fc,
        "SOH_bat": sys_.SOH_bat,
        "SOH_sc": sys_.SOH_sc,
    })
    return sys_, hist
