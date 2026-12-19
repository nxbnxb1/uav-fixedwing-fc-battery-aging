"""Bộ điều khiển quản lý năng lượng (EMS) cho UAV lai FC + Pin + Siêu tụ.

Bao gồm:
  1. EMS cơ sở 2 nguồn (tương thích ngược mo_hinh.md): LoadFollowing, ConstantPower.
  2. EMS quy tắc 3 nguồn không thích nghi: RuleBasedHESS (dùng làm đối chứng).
  3. EMS thích nghi theo sức khoẻ & hiệu suất suy giảm: AdaptiveHealthEMS + OnlineHealthObserver.
"""
from dataclasses import dataclass, field
import math
import numpy as np

RATE_FRAC = 1000.0 / 30000.0   # 🟡 [15] Eq. 25 (±3,33% P_rated / s)


@dataclass
class EMSState:
    """Trạng thái hệ nguồn cung cấp cho EMS 3 nguồn tại mỗi bước thời gian."""
    t: float
    dt: float
    P_load: float
    P_fc_prev: float
    P_fc_rated: float
    P_fc_max: float
    P_fc_opt: float
    eta_dc: float
    eta_fc: float
    eta_fc_max: float
    soc_bat: float
    V_oc_bat: float
    V_bat_meas: float
    I_bat_prev: float
    R_bat: float
    R_bat_nom: float
    P_bat_max: float
    T_bat: float
    soc_sc: float
    V_sc: float
    V_sc_meas: float
    I_sc_prev: float
    R_sc: float
    R_sc_nom: float
    eta_sc_dc: float
    P_sc_max_dis: float
    P_sc_max_chg: float
    T_sc: float
    soh_fc: float
    soh_bat: float
    soh_sc: float
    V_fc_meas: float = 0.0
    I_fc_prev: float = 0.0
    V_fc_healthy_ref: float = 0.0


# =========================================================================
# 1. EMS 2 nguồn cơ sở (tương thích ngược hoàn toàn với v0.4)
# =========================================================================

@dataclass
class LoadFollowing:
    """FC bám tải (có giới hạn tốc độ), cộng thêm hiệu chỉnh SOC tỉ lệ; FC luôn bật."""
    K_soc: float = 0.0
    SOC_ref: float = 0.6
    name: str = "bam_tai"

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc):
        target = P_load / eta_dc + self.K_soc * (self.SOC_ref - soc) * P_rated_total
        dmax = RATE_FRAC * P_rated_total * dt
        return min(max(target, P_prev - dmax), P_prev + dmax)


@dataclass
class ConstantPower:
    """FC chạy công suất net cố định; pin gánh phần còn lại."""
    P_fc: float = 600.0
    name: str = "hang_so"

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc):
        dmax = RATE_FRAC * P_rated_total * dt
        return min(max(self.P_fc, P_prev - dmax), P_prev + dmax)


# =========================================================================
# 2. Bộ ước lượng sức khoẻ trực tuyến (Online Health Observer) từ (V, I)
# =========================================================================

class OnlineHealthObserver:
    """Ước lượng trực tuyến R_bat, R_sc và suy giảm điện áp FC từ tín hiệu đo V, I."""

    def __init__(self, alpha=0.08):
        self.alpha = alpha
        self.R_bat_hat = None
        self.R_sc_hat = None
        self.soh_fc_hat = 1.0

    def reset(self):
        self.R_bat_hat = None
        self.R_sc_hat = None
        self.soh_fc_hat = 1.0

    def update(self, st: EMSState):
        if self.R_bat_hat is None:
            self.R_bat_hat = st.R_bat_nom
        if self.R_sc_hat is None:
            self.R_sc_hat = st.R_sc_nom

        if abs(st.I_bat_prev) > 2.0:
            r_inst = (st.V_oc_bat - st.V_bat_meas) / st.I_bat_prev
            if 0.2 * st.R_bat_nom <= r_inst <= 10.0 * st.R_bat_nom:
                self.R_bat_hat = (1.0 - self.alpha) * self.R_bat_hat + self.alpha * r_inst

        if abs(st.I_sc_prev) > 2.0:
            r_sc_inst = (st.V_sc - st.V_sc_meas) / st.I_sc_prev
            if 0.2 * st.R_sc_nom <= r_sc_inst <= 10.0 * st.R_sc_nom:
                self.R_sc_hat = (1.0 - self.alpha) * self.R_sc_hat + self.alpha * r_sc_inst

        if st.I_fc_prev > 1.0 and st.V_fc_healthy_ref > 1.0:
            ratio = np.clip(st.V_fc_meas / st.V_fc_healthy_ref, 0.5, 1.0)
            soh_inst = float(np.clip(1.0 - (1.0 - ratio) / 0.10, 0.05, 1.0))
            self.soh_fc_hat = (1.0 - self.alpha) * self.soh_fc_hat + self.alpha * soh_inst


# =========================================================================
# 3. EMS 3 nguồn không thích nghi (Rule-based + LPF cố định)
# =========================================================================

@dataclass
class RuleBasedHESS:
    """EMS quy tắc cố định (không thích nghi với SOH/nhiệt/suy giảm hiệu suất)."""
    tau_lpf: float = 12.0
    K_soc_bat: float = 0.25
    SOC_bat_ref: float = 0.65
    K_soc_sc: float = 600.0
    SOC_sc_ref: float = 0.70
    P_peak_thresh: float = 1050.0
    name: str = "rule_based_3nguon"
    _p_lpf: float = field(default=None, init=False, repr=False)

    def reset(self):
        self._p_lpf = None

    def decide(self, st: EMSState):
        if self._p_lpf is None:
            self._p_lpf = st.P_load
        alpha = st.dt / (self.tau_lpf + st.dt)
        self._p_lpf += alpha * (st.P_load - self._p_lpf)
        P_hf = st.P_load - self._p_lpf

        target_fc = (self._p_lpf / st.eta_dc
                     + self.K_soc_bat * (self.SOC_bat_ref - st.soc_bat) * st.P_fc_rated)
        dmax = RATE_FRAC * st.P_fc_rated * st.dt
        P_fc = min(max(target_fc, st.P_fc_prev - dmax), st.P_fc_prev + dmax)
        P_fc = min(max(P_fc, 0.0), st.P_fc_max)

        P_peak = max(st.P_load - self.P_peak_thresh, 0.0)
        P_sc = P_hf + 0.5 * P_peak - self.K_soc_sc * (self.SOC_sc_ref - st.soc_sc)
        P_sc = min(max(P_sc, -st.P_sc_max_chg), st.P_sc_max_dis)
        return P_fc, P_sc


# =========================================================================
# 4. EMS 3 nguồn thích nghi theo suy giảm hiệu suất & SOH (Adaptive Health-Aware ECMS)
# =========================================================================

@dataclass
class AdaptiveHealthEMS:
    """EMS thích nghi theo suy giảm hiệu suất (FC, Pin, Siêu tụ) dựa trên ECMS + tách tần thích nghi.

    Cơ chế thích nghi:
      1) Tần số cắt LPF thích nghi: tăng tau_lpf khi pin suy giảm/nóng để đẩy dao động & đỉnh tải
         sang siêu tụ (giảm tổn hao I²R và sụt áp trên pin).
      2) Giới hạn dP/dt và vùng công suất FC thích nghi theo SOH_fc: giảm dP/dt, thu hẹp vùng tải cao
         khi FC già, và ưu tiên điểm hiệu suất cực đại P_fc_opt hiện thời.
      3) ECMS quy đổi đồng nhất về công suất nhiên liệu tương đương: P_fc/η_fc + s_bat·P_bat + s_sc·P_sc
         cộng phạt tổn hao I²R, ứng suất công suất và vùng lão hoá.
    """
    tau_lpf: float = 12.0
    SOC_bat_ref: float = 0.65
    SOC_sc_cruise: float = 0.78
    SOC_sc_peak: float = 0.25
    k_soc_bat: float = 0.85
    k_soc_sc: float = 0.35
    c_bat_p: float = 0.15
    c_sc_p: float = 0.15
    w_fc_zone: float = 45.0
    w_fc_ramp: float = 0.08
    use_observer: bool = False
    n_grid: int = 21
    name: str = "adaptive_health_ems"
    _p_lpf: float = field(default=None, init=False, repr=False)
    _obs: OnlineHealthObserver = field(default_factory=OnlineHealthObserver, init=False, repr=False)

    def reset(self):
        self._p_lpf = None
        self._obs.reset()

    def decide(self, st: EMSState):
        if self._p_lpf is None:
            self._p_lpf = st.P_load

        if self.use_observer:
            self._obs.update(st)
            R_bat = self._obs.R_bat_hat
            R_sc = self._obs.R_sc_hat
            soh_fc = self._obs.soh_fc_hat
            soh_bat = float(np.clip(1.0 - (R_bat / max(st.R_bat_nom, 1e-6) - 1.0), 0.1, 1.0))
            soh_sc = float(np.clip(1.0 - (R_sc / max(st.R_sc_nom, 1e-6) - 1.0), 0.1, 1.0))
        else:
            R_bat = st.R_bat
            R_sc = st.R_sc
            soh_fc = max(st.soh_fc, 0.10)
            soh_bat = max(st.soh_bat, 0.10)
            soh_sc = max(st.soh_sc, 0.10)

        r_bat_ratio = max(R_bat / max(st.R_bat_nom, 1e-6), 0.5)
        r_sc_ratio = max(R_sc / max(st.R_sc_nom, 1e-6), 0.5)

        # 1) Thích nghi tần số tách tải cho siêu tụ
        bat_stress = (r_bat_ratio / soh_bat) * (1.0 + 0.025 * max(st.T_bat - 298.15, 0.0))
        sc_health = soh_sc / r_sc_ratio
        tau_eff = self.tau_lpf * float(np.clip(0.8 + 0.45 * bat_stress * sc_health, 0.4, 2.8))
        alpha = st.dt / (tau_eff + st.dt)
        self._p_lpf += alpha * (st.P_load - self._p_lpf)
        P_hf = st.P_load - self._p_lpf

        # 2) Thích nghi mục tiêu SOC & hệ số tương đương ECMS (s_bat, s_sc)
        soc_bat_target = min(self.SOC_bat_ref + 0.12 * (1.0 - soh_bat), 0.85)
        is_peak = st.P_load > 1.15 * max(st.P_fc_max, 100.0)
        soc_sc_target = self.SOC_sc_peak if is_peak else self.SOC_sc_cruise
        if not is_peak and bat_stress > 1.4:
            soc_sc_target = min(soc_sc_target + 0.08, 0.90)

        eta_fc_opt_ref = max(st.eta_fc_max, 0.25)
        s0 = 1.0 / (eta_fc_opt_ref * max(st.eta_dc, 0.5))
        s_bat = s0 * (1.0 + self.k_soc_bat * (soc_bat_target - st.soc_bat))
        s_sc = s0 * (1.0 + self.k_soc_sc * (soc_sc_target - st.soc_sc))

        # Trọng số tổn hao bậc hai cho chia tải Pin - Siêu tụ (W^-1)
        P_nom = max(st.P_fc_rated, 300.0)
        w_bat = bat_stress
        w_sc = r_sc_ratio / soh_sc
        A_bat = w_bat * (R_bat / max(st.V_oc_bat ** 2, 1.0) + self.c_bat_p / P_nom)
        A_sc = w_sc * (R_sc / max((st.eta_sc_dc * st.V_sc) ** 2, 1.0) + self.c_sc_p / P_nom)
        A_hf = 2.5 * (A_bat + A_sc) * float(np.clip(bat_stress * sc_health, 0.4, 3.0))

        P_sc_ref_dyn = P_hf + (0.65 * max(st.P_load - self._p_lpf, 0.0) if is_peak else 0.0)

        # 3) Thích nghi giới hạn tốc độ thay đổi công suất FC
        rate_scale = max(0.35, 0.35 + 0.65 * soh_fc)
        dmax = RATE_FRAC * rate_scale * st.P_fc_rated * st.dt
        P_fc_lo = max(0.0, st.P_fc_prev - dmax)
        P_fc_hi = min(st.P_fc_max, st.P_fc_prev + dmax)
        if P_fc_hi < P_fc_lo:
            P_fc_lo = P_fc_hi = min(max(st.P_fc_prev, 0.0), st.P_fc_max)

        grid = np.linspace(P_fc_lo, P_fc_hi, self.n_grid) if P_fc_hi > P_fc_lo else np.array([P_fc_lo])
        best_cost = math.inf
        best_fc, best_sc = P_fc_lo, 0.0

        w_fc_deg = 1.0 / soh_fc
        soft_hi = max(0.70, 0.80 - 0.10 * (1.0 - soh_fc)) * st.P_fc_rated
        soft_lo = 0.20 * st.P_fc_rated
        den_sc = 2.0 * (A_bat + A_sc + A_hf)

        for p_fc in grid:
            p_rem = st.P_load - st.eta_dc * p_fc
            if den_sc > 1e-12:
                num = 2.0 * A_bat * p_rem + 2.0 * A_hf * P_sc_ref_dyn + (s_bat - s_sc)
                p_sc = float(np.clip(num / den_sc, -st.P_sc_max_chg, st.P_sc_max_dis))
            else:
                p_sc = 0.0
            p_bat = p_rem - p_sc

            # Ước lượng hiệu suất FC quanh điểm tối ưu P_fc_opt
            dev_opt = ((p_fc - st.P_fc_opt) / max(st.P_fc_rated, 1.0)) ** 2
            eta_cand = max(eta_fc_opt_ref * (1.0 - 0.18 * dev_opt), 0.20)
            c_fuel = p_fc / eta_cand

            c_zone = 0.0
            if p_fc > soft_hi:
                c_zone += self.w_fc_zone * w_fc_deg * ((p_fc - soft_hi) / max(st.P_fc_rated, 1.0)) ** 2
            elif 1.0 < p_fc < soft_lo:
                c_zone += 0.7 * self.w_fc_zone * w_fc_deg * ((soft_lo - p_fc) / max(st.P_fc_rated, 1.0)) ** 2
            c_ramp = self.w_fc_ramp * w_fc_deg * abs(p_fc - st.P_fc_prev)

            c_bat = s_bat * p_bat + A_bat * (p_bat ** 2)
            if p_bat > 0.90 * st.P_bat_max:
                c_bat += 8.0 * (p_bat - 0.90 * st.P_bat_max)
            c_sc = s_sc * p_sc + A_sc * (p_sc ** 2)
            c_hf = A_hf * ((p_sc - P_sc_ref_dyn) ** 2)

            total = c_fuel + c_zone + c_ramp + c_bat + c_sc + c_hf
            if total < best_cost:
                best_cost = total
                best_fc = float(p_fc)
                best_sc = float(p_sc)

        return best_fc, best_sc
