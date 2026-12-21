"""Vòng mô phỏng một nhiệm vụ và vòng đời nhiều nhiệm vụ (lão hoá phản hồi về mô hình nguồn, §0)."""
import numpy as np
from .atmosphere import isa
from .fuelcell import FuelCellStack, FCDegradation
from .battery import BatteryPack, BatDegradation, arrhenius_T_eq


class System:
    """Trạng thái lâu dài của hệ: lão hoá FC và pin, mang qua các nhiệm vụ."""

    def __init__(self, p):
        self.p = p
        self.fc_dV = 0.0                 # µV/cell, tích luỹ
        self.bat_aging = BatDegradation(p)
        self.n_missions = 0

    @property
    def SOH_fc(self):
        return 1 - self.fc_dV / self.p.fca.dV_EoL

    @property
    def SOH_bat(self):
        return self.bat_aging.SOH


def run_mission(sys_, profile, ems, record=True):
    """Mô phỏng một nhiệm vụ với trạng thái lão hoá hiện tại. Không cập nhật lão hoá (xem apply_aging)."""
    p = sys_.p
    f, b = p.fc, p.bat
    dt = profile["dt"]
    stack = FuelCellStack(p)
    stack.dV_cell_uV = sys_.fc_dV
    dT_day = profile.get("dT", 0.0)
    bat = BatteryPack(p, T_amb=isa(profile["z_msl"][0], dT_day)[0])
    bat.Q, bat.R25 = sys_.bat_aging.Q(), sys_.bat_aging.R()
    deg = FCDegradation(p)
    deg.start()                          # một lần khởi động FC mỗi nhiệm vụ ([15] §4.3.3)

    tables = {}

    def table_for(z):
        key = round(z / 10.0) * 10.0
        if key not in tables:
            stack.build_table(isa(key)[1])
            tables[key] = stack._table
        stack._table = tables[key]
        return stack.P_net_max

    n = len(profile["P_load"])
    P_rated_tot = f.n_stack * f.P_rated
    h2_left = f.H2_mass
    out = {k: np.zeros(n) for k in ("P_fc", "P_bat", "I_fc", "V_fc", "I_bat", "V_bat", "soc", "h2", "T_bat")}
    w_Ah, T_hist = np.zeros(n), np.zeros(n)
    P_prev, fc_on = 0.0, True
    soc_min = bat.soc
    Ah, t_dis, t_chg, chg_Ah = 0.0, 0.0, 0.0, 0.0
    t_infeasible, t_h2_empty, t_empty = 0.0, None, 0.0
    V_min = np.inf

    for k in range(n):
        P_load = profile["P_load"][k]
        Pmax_stack = table_for(profile["z_msl"][k])
        if fc_on:
            P_fc = ems(P_load, bat.soc, P_prev, dt, P_rated_tot, f.eta_dc)
            P_fc = min(max(P_fc, 0.0), f.n_stack * Pmax_stack)
            # Pin đầy: FC lùi lại để không sạc quá SOC_max
            if bat.soc >= b.SOC_max and f.eta_dc * P_fc > P_load:
                P_fc = P_load / f.eta_dc
            I_fc = stack.current_for(P_fc / f.n_stack)
            V_fc = float(stack.V(I_fc, isa(profile["z_msl"][k])[1]))
            h2_left -= f.n_stack * stack.h2_rate(I_fc) * dt
            if h2_left <= 0:
                fc_on, t_h2_empty = False, profile["t"][k]
        else:
            P_fc = I_fc = V_fc = 0.0
        deg.step(P_fc / f.n_stack, (P_fc - P_prev) / f.n_stack, dt, on=fc_on)
        P_prev = P_fc

        P_bat = P_load - f.eta_dc * P_fc
        I_bat, ok = bat.current_for(P_bat)
        if not ok:
            t_infeasible += dt
        if bat.soc <= 0.0 and I_bat > 0:
            t_empty += dt                # pin đã cạn mà vẫn phải xả: nhiệm vụ không thực hiện được
        V_min = min(V_min, bat.V_term(I_bat))
        bat.step(I_bat, dt)
        w_Ah[k], T_hist[k] = abs(I_bat) * dt, bat.T
        bat.step_thermal(I_bat, isa(profile["z_msl"][k], dT_day)[0], dt)
        soc_min = min(soc_min, bat.soc)
        Ah += abs(I_bat) * dt / 3600
        if I_bat > 0:
            t_dis += dt
        elif I_bat < 0:
            t_chg += dt
            chg_Ah += -I_bat * dt / 3600
        if record:
            for key, v in (("P_fc", P_fc), ("P_bat", P_bat), ("I_fc", I_fc), ("V_fc", V_fc), ("I_bat", I_bat),
                           ("V_bat", bat.V_term(I_bat)), ("soc", bat.soc), ("h2", f.H2_mass - h2_left), ("T_bat", T_hist[k])):
                out[key][k] = v

    cr_eq = (chg_Ah / (t_chg / 3600)) / bat.Q if t_chg > 0 else 0.0
    summary = {
        "H2_g": f.H2_mass - max(h2_left, 0.0),
        "t_h2_empty_s": t_h2_empty,
        "SOC_end": bat.soc,
        "SOC_min": soc_min,
        "SOC_violation": soc_min < b.SOC_min,
        "t_bat_infeasible_s": t_infeasible,
        "t_bat_empty_s": t_empty,
        "V_bat_min": float(V_min),
        "Ah_throughput": Ah,
        "Ratio": t_dis / max(t_dis + t_chg, dt),     # 🟡 §6.2 ánh xạ "charge-depleting" sang UAV
        "CR_eq": cr_eq,
        "fc_dV_uV": deg.dV(),
        "fc_breakdown_uV": deg.breakdown(),
        "fc_hours": {"thap": deg.t_low, "trung_binh": deg.t_mid, "cao": deg.t_high},
        "T_bat_max_K": float(T_hist.max()),
        "T_bat_end_K": float(bat.T),
        # Nhiệt độ tương đương Arrhenius cho hai cơ chế lão hoá của [CA15] (🟡 §5.3)
        "T_eq_S_K": arrhenius_T_eq(w_Ah, T_hist, p.bata.Ea_S) if p.batt.on else b.T_cell,
        "T_eq_R_K": arrhenius_T_eq(w_Ah, T_hist, p.bata.Ea_R) if p.batt.on else b.T_cell,
        "I_bat_peak_C": float(np.max(out["I_bat"]) / bat.Q) if record else None,
    }
    if record:
        out.update({k: profile[k] for k in ("t", "P_load", "phase", "z_msl")})
    return out, summary


def apply_aging(sys_, summary, n_repeat=1):
    """Cộng lão hoá của n_repeat nhiệm vụ giống nhau (🟡 ngoại suy theo khối, vì lão hoá chậm so với một nhiệm vụ)."""
    sys_.fc_dV += n_repeat * summary["fc_dV_uV"]
    sys_.bat_aging.apply_mission(n_repeat * summary["Ah_throughput"], summary["SOC_min"],
                                 summary["Ratio"], summary["CR_eq"],
                                 T=summary["T_eq_S_K"], T_R=summary["T_eq_R_K"])
    sys_.n_missions += n_repeat


def run_lifetime(p, profile, ems, missions_per_block=50, max_missions=20000):
    """Lặp nhiệm vụ đến khi FC hoặc pin chạm EoL. Mỗi khối mô phỏng lại một nhiệm vụ với trạng thái lão hoá mới."""
    sys_ = System(p)
    hist = []
    while sys_.n_missions < max_missions and sys_.SOH_fc > 0 and sys_.SOH_bat > 0:
        _, s = run_mission(sys_, profile, ems, record=False)
        hist.append({"mission": sys_.n_missions, "SOH_fc": sys_.SOH_fc, "SOH_bat": sys_.SOH_bat,
                     "H2_g": s["H2_g"], "SOC_min": s["SOC_min"], "SOC_violation": s["SOC_violation"],
                     "fc_dV_uV": s["fc_dV_uV"], "T_bat_max_K": s["T_bat_max_K"]})
        apply_aging(sys_, s, missions_per_block)
    hist.append({"mission": sys_.n_missions, "SOH_fc": sys_.SOH_fc, "SOH_bat": sys_.SOH_bat})
    return sys_, hist
