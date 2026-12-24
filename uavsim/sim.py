"""Vòng mô phỏng một nhiệm vụ và vòng đời nhiều nhiệm vụ (lão hoá phản hồi về mô hình nguồn, §0)."""
import numpy as np
from .atmosphere import isa
from .fuelcell import FCDegradation, FuelCellStack
from .battery import BatteryPack, BatDegradation, LCODegradation, arrhenius_T_eq
from .supercap import SupercapBank, rate_SoA


class System:
    """Trạng thái lâu dài của hệ: lão hoá FC và pin, mang qua các nhiệm vụ."""

    def __init__(self, p):
        self.p = p
        self.fc_dV = 0.0                 # µV/cell, tích luỹ
        self.fc_kho = 0.0                # phần của fc_dV do cất kho (§6.1, [Zh14])
        self.bat_aging = {"LCO": LCODegradation, "CA15": BatDegradation}[p.bata.model](p)
        self.sc_SoA = 0.0                # mức lão hoá siêu tụ [Kv15], 1 = hết tuổi thọ
        self.n_missions = 0

    @property
    def dV_dinh_muc(self):
        """µV/cell sụt ở dòng định mức I_max, gồm phần do cất sụt nhiều hơn khi dòng lớn (§6.1)."""
        g = float(FuelCellStack(self.p).g_kho(self.p.fc.I_max))
        return self.fc_dV + self.fc_kho * (g - 1.0)

    @property
    def SOH_fc(self):
        """1 = mới, 0 = sụt 10% điện áp Ở DÒNG ĐỊNH MỨC (định nghĩa của [7], [8]; trước v1.0 code dùng mức sụt ở tải trung bình)."""
        return 1 - self.dV_dinh_muc / self.p.fca.dV_EoL

    @property
    def SOH_bat(self):
        return self.bat_aging.SOH

    @property
    def SOH_sc(self):
        return 1 - self.sc_SoA


def run_mission(sys_, profile, ems, record=True):
    """Mô phỏng một nhiệm vụ với trạng thái lão hoá hiện tại. Không cập nhật lão hoá (xem apply_aging)."""
    p = sys_.p
    f, b = p.fc, p.bat
    dt = profile["dt"]
    stack = FuelCellStack(p)
    stack.dV_cell_uV, stack.dV_kho_uV = sys_.fc_dV, sys_.fc_kho
    dT_day = profile.get("dT", 0.0)
    if hasattr(ems, "reset"):
        ems.reset()                      # chiến lược có trạng thái riêng (bộ lọc, đồng hồ) phải bắt đầu lại mỗi chuyến
    khi = {z: isa(z, dT_day) for z in np.unique(profile["z_msl"])}
    T_kk = [khi[z][0] for z in profile["z_msl"]]
    p_kk = [khi[z][1] for z in profile["z_msl"]]
    pha = profile["phase"].tolist()
    tai = profile["P_load"].tolist()
    V_pha = {}                           # điện áp pin thấp nhất theo pha
    SOC_ha = None                        # SOC lúc bắt đầu hạ cánh
    bat = BatteryPack(p, T_amb=isa(profile["z_msl"][0], dT_day)[0])
    bat.Q, bat.R25 = sys_.bat_aging.Q(), sys_.bat_aging.R()
    sc = SupercapBank(p, sys_.sc_SoA, isa(profile["z_msl"][0], dT_day)[0]) if p.sc.on else None
    I_cat, I_ha = p.sc.C_lim * b.Q0, (p.sc.C_lim_ha or p.sc.C_lim) * b.Q0
    sc_E, t_sc_short = 0.0, 0.0
    P_lp, loc = None, False
    deg = FCDegradation(p)
    deg.T_amb_C = float(np.mean(T_kk[::60])) - 273.15
    deg.start()                          # một lần khởi động FC mỗi nhiệm vụ ([14] §4.3.3)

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
    n_st, su_co = f.n_stack, profile.get("su_co")        # su_co = (giây, số stack còn lại sau đó)
    h2_left = f.H2_mass
    out = {k: np.zeros(n) for k in ("P_fc", "P_bat", "I_fc", "V_fc", "I_bat", "V_bat", "soc", "h2", "T_bat",
                                "P_sc", "V_sc")}
    w_Ah, T_hist = np.zeros(n), np.zeros(n)
    P_prev, fc_on = 0.0, True
    soc_min = bat.soc
    Ah, t_dis, t_chg, chg_Ah = 0.0, 0.0, 0.0, 0.0
    t_infeasible, t_h2_empty, t_empty = 0.0, None, 0.0
    V_min = np.inf

    for k in range(n):
        P_load = tai[k]
        if SOC_ha is None and pha[k] in ("chuyen_ve", "ha_canh"):
            SOC_ha = bat.soc
        Pmax_stack = table_for(profile["z_msl"][k])
        if su_co and n_st != su_co[1] and profile["t"][k] >= su_co[0]:
            n_st, P_prev = su_co[1], P_prev * su_co[1] / n_st
            fc_on = fc_on and n_st > 0
        P_chg = 0.0
        loc = bool(sc) and p.sc.tau_loc > 0 and pha[k] == "hanh_trinh"
        if sc and not loc and sc.V < 0.999 * p.sc.V_hold * p.sc.n_s and (pha[k] in ("leo", "hanh_trinh", "ha_do_cao")
                                                                         or fc_on and P_load + p.sc.P_chg <= f.eta_dc * n_st * Pmax_stack):
            P_chg = p.sc.P_chg               # nạp lại siêu tụ: khi bay bằng thì luôn nạp (FC già không dư công suất thì pin nạp), pha thẳng đứng chỉ nạp khi FC còn dư
        P_dem = P_load + P_chg
        if fc_on:
            P_fc = ems(P_dem, bat.soc, P_prev, dt, P_rated_tot, f.eta_dc, pha=pha[k], P_max=n_st * Pmax_stack)
            P_fc = min(max(P_fc, 0.0), n_st * Pmax_stack)
            # Pin đầy: FC lùi lại để không sạc quá SOC_max
            if bat.soc >= b.SOC_max and f.eta_dc * P_fc > P_dem:
                P_fc = P_dem / f.eta_dc
            I_fc = stack.current_for(P_fc / n_st)
            V_fc = float(stack.V(I_fc, p_kk[k])) if record else 0.0
            h2_left -= n_st * stack.h2_rate(I_fc) * dt
            if h2_left <= f.H2_giu * f.H2_mass:          # gần cạn bình: tắt FC có kiểm soát, pin gánh hết phần còn lại
                fc_on, t_h2_empty = False, profile["t"][k]
        else:
            P_fc = I_fc = V_fc = 0.0
        deg.step(P_fc / max(n_st, 1), (P_fc - P_prev) / max(n_st, 1), dt, on=fc_on, P_max=Pmax_stack)
        P_prev = P_fc

        P_bat = P_load - f.eta_dc * P_fc
        P_sc = 0.0
        if loc:
            # siêu tụ gánh phần đổi nhanh; phần chậm kéo điện áp về 90% V_hold để còn chỗ cho cả nạp lẫn xả
            P_lp = P_bat if P_lp is None else P_lp + (P_bat - P_lp) * dt / (p.sc.tau_loc + dt)
            P_ve = 0.5 * sc.C * (sc.V ** 2 - (0.9 * p.sc.V_hold * p.sc.n_s) ** 2) / (5 * p.sc.tau_loc)
            P_sc = sc.step(P_bat - P_lp + P_ve, dt, T_kk[k])
            P_bat -= P_sc
            sc_E += max(P_sc, 0.0) * dt / 3600
        elif sc:
            I_lim = I_cat if SOC_ha is None else I_ha
            P_over = P_bat - bat.V_term(I_lim) * I_lim   # phần vượt giới hạn dòng pin
            P_sc = sc.step(P_over if P_over > 0 else -P_chg, dt, T_kk[k])
            P_bat -= P_sc
            sc_E += max(P_sc, 0.0) * dt / 3600
            if P_over > 0 and P_sc < 0.99 * P_over:
                t_sc_short += dt                         # siêu tụ không đỡ hết, pin phải vượt giới hạn
        I_bat, ok = bat.current_for(P_bat)
        if not ok:
            t_infeasible += dt
        if bat.soc <= 0.0 and I_bat > 0:
            t_empty += dt                # pin đã cạn mà vẫn phải xả: nhiệm vụ không thực hiện được
        V_k = bat.V_term(I_bat)
        V_min = min(V_min, V_k)
        if V_k < V_pha.get(pha[k], np.inf):
            V_pha[pha[k]] = V_k
        bat.step(I_bat, dt)
        w_Ah[k], T_hist[k] = abs(I_bat) * dt, bat.T
        bat.step_thermal(I_bat, T_kk[k] + (p.batt.dT_quanh if fc_on else 0.0), dt)
        soc_min = min(soc_min, bat.soc)
        Ah += abs(I_bat) * dt / 3600
        if I_bat > 0:
            t_dis += dt
        elif I_bat < 0:
            t_chg += dt
            chg_Ah += -I_bat * dt / 3600
        if record:
            for key, v in (("P_fc", P_fc), ("P_bat", P_bat), ("I_fc", I_fc), ("V_fc", V_fc), ("I_bat", I_bat),
                           ("V_bat", V_k), ("soc", bat.soc), ("h2", f.H2_mass - h2_left), ("T_bat", T_hist[k]),
                           ("P_sc", P_sc), ("V_sc", sc.V if sc else 0.0)):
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
        "V_cat_min": float(min(V_pha.get(x, np.inf) for x in ("khoi_dong", "cat_canh", "hover", "chuyen_tiep"))),
        "V_ha_min": float(min(V_pha.get(x, np.inf) for x in ("chuyen_ve", "ha_canh"))),
        "SOC_ha": bat.soc if SOC_ha is None else SOC_ha,          # SOC lúc bắt đầu hạ cánh, so với ngưỡng 0,30 của [Ku18]
        "Ah_throughput": Ah,
        "Ah_nap": max(b.SOC0 - bat.soc, 0.0) * bat.Q,             # sạc lại dưới đất trước chuyến sau
        "gio_bay": n * dt / 3600,
        "P_fc_max_bus": f.eta_dc * f.n_stack * table_for(profile["z_msl"][n // 2]),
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
        "I_bat_peak_C": float(np.max(out["I_bat"]) / b.Q0) if record else None,          # theo dung lượng danh định, như datasheet
    }
    if sc:
        summary.update({"sc_E_Wh": sc_E, "t_sc_short_s": t_sc_short, "sc_dSoA": sc.dSoA,
                        "V_sc_min": sc.V_seen_min, "V_sc_end": sc.V, "I_sc_cell_max": sc.I_cell_max,
                        "T_sc_max_K": sc.T_max})
    if record:
        out.update({k: profile[k] for k in ("t", "P_load", "phase", "z_msl")})
    return out, summary


def apply_aging(sys_, summary, n_repeat=1):
    """Cộng lão hoá của n_repeat nhiệm vụ giống nhau (🟡 ngoại suy theo khối, vì lão hoá chậm so với một nhiệm vụ)."""
    kho = n_repeat * sys_.p.fca.v_ngay * sys_.p.bata.ngay_moi_chuyen
    sys_.fc_dV += n_repeat * summary["fc_dV_uV"] + kho
    sys_.fc_kho += kho
    sys_.bat_aging.apply_mission(n_repeat * summary["Ah_throughput"], summary["SOC_min"],
                                 summary["Ratio"], summary["CR_eq"],
                                 T=summary["T_eq_S_K"], T_R=summary["T_eq_R_K"], n=n_repeat,
                                 Ah_nap=n_repeat * summary["Ah_nap"], SOC_end=summary["SOC_end"])
    if sys_.p.sc.on:
        s = sys_.p.sc
        dat = s.t_ground_h if s.t_ground_h >= 0 else max(24 * sys_.p.bata.ngay_moi_chuyen - summary["gio_bay"], 0.0)
        sys_.sc_SoA += n_repeat * (summary["sc_dSoA"] + dat * rate_SoA(s, s.V_store, s.T_store))
    sys_.n_missions += n_repeat


def dat_nhiem_vu(p, s, V_cell=3.0):
    """Danh sách lý do KHÔNG đạt của một chuyến (rỗng = đạt): SOC lúc bắt đầu hạ cánh dưới ngưỡng, điện áp pin dưới V_cell hoặc pin không đủ công suất.

    Phải tắt fuel cell giữa chuyến vì gần hết H2 (can_H2) không tự nó là hỏng: pin bay nốt được thì vẫn đạt. Trước v1.1 tính là hỏng, làm bám tải trông tệ hơn thật (mo_hinh §8.11).
    """
    return [n for n, c in (("SOC", s["SOC_ha"] < p.bat.SOC_min - 1e-9),
                           ("V", s["V_bat_min"] / p.bat.n_series < V_cell or s["t_bat_infeasible_s"] > 0)) if c]


def can_H2(s):
    """Fuel cell có phải tắt giữa chuyến vì gần hết H2 không."""
    return s["t_h2_empty_s"] is not None


def run_lifetime(p, profile, ems, missions_per_block=50, max_missions=20000):
    """Lặp nhiệm vụ đến khi FC, pin hoặc siêu tụ (nếu bật) chạm EoL, hoặc không còn bay được nhiệm vụ.

    Mỗi khối mô phỏng lại một nhiệm vụ với trạng thái lão hoá mới. hist[-1]["ly_do"] ghi vì sao dừng.
    """
    sys_ = System(p)
    hist, loi = [], []
    while sys_.n_missions < max_missions and sys_.SOH_fc > 0 and sys_.SOH_bat > 0 and sys_.SOH_sc > 0:
        _, s = run_mission(sys_, profile, ems, record=False)
        loi = dat_nhiem_vu(p, s)
        if loi:
            break
        hist.append({"mission": sys_.n_missions, "SOH_fc": sys_.SOH_fc, "SOH_bat": sys_.SOH_bat,
                     "SOH_sc": sys_.SOH_sc, "H2_g": s["H2_g"], "SOC_min": s["SOC_min"], "SOC_violation": s["SOC_violation"],
                     "fc_dV_uV": s["fc_dV_uV"], "T_bat_max_K": s["T_bat_max_K"]})
        apply_aging(sys_, s, missions_per_block)
    hist.append({"mission": sys_.n_missions, "SOH_fc": sys_.SOH_fc, "SOH_bat": sys_.SOH_bat, "SOH_sc": sys_.SOH_sc,
                 "ly_do": "không bay được: " + "+".join(loi) if loi else "hết tuổi thọ" if sys_.n_missions < max_missions else "đủ số chuyến"})
    return sys_, hist
