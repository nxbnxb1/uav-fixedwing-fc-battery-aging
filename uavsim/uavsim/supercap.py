"""Mô hình Siêu tụ (Supercapacitor EDLC) + nhiệt R_sc(T) + lão hoá Eyring-Arrhenius."""
import math
import numpy as np
from .params import R_GAS


class SuperCapPack:
    """Siêu tụ mắc nối tiếp với DC/DC hai chiều vào bus một chiều."""

    def __init__(self, p, T_amb=None):
        self.s = p.sc
        self.th = p.sct
        self.C = p.sc.C0           # F, giảm theo lão hoá
        self.R25 = p.sc.R0         # Ω ở T_ref, tăng theo lão hoá
        Vmin, Vmax = self.s.V_min, self.s.V_max
        self.V_oc = math.sqrt(Vmin ** 2 + self.s.SOC0 * (Vmax ** 2 - Vmin ** 2))
        T0 = p.sc.T_cell if T_amb is None else T_amb
        self.T = T0 + p.sct.dT0 if p.sct.on else p.sc.T_cell

    @property
    def soc(self):
        Vmin, Vmax = self.s.V_min, self.s.V_max
        den = Vmax ** 2 - Vmin ** 2
        return float(np.clip((self.V_oc ** 2 - Vmin ** 2) / den, 0.0, 1.0)) if den > 0 else 0.0

    @property
    def R(self):
        th = self.th
        if not th.on:
            return self.R25
        return self.R25 * math.exp(th.Ea_R / R_GAS * (1.0 / self.T - 1.0 / th.T_ref))

    def max_bus_powers(self, dt):
        """Công suất cực đại có thể xả (>0) và sạc (<0, trả về độ lớn dương) lên bus trong bước dt."""
        s, R, V = self.s, self.R, self.V_oc
        # 1) Giới hạn điện áp & năng lượng còn lại / chỗ trống trong tụ
        E_avail = max(0.5 * self.C * (V ** 2 - s.V_min ** 2), 0.0)
        E_headroom = max(0.5 * self.C * (s.V_max ** 2 - V ** 2), 0.0)
        # 2) Giới hạn dòng I_max và giới hạn cực đại truyền công suất V^2/(4R)
        I_lim = min(s.I_max, V / (2.0 * R)) if R > 0 else s.I_max
        P_term_dis_lim = min(V * I_lim - R * I_lim ** 2, E_avail / dt)
        P_dis_max_bus = max(P_term_dis_lim * s.eta_dc, 0.0)

        P_term_chg_lim = min(V * s.I_max + R * s.I_max ** 2, E_headroom / dt)
        P_chg_max_bus = max(P_term_chg_lim / s.eta_dc, 0.0)
        return P_dis_max_bus, P_chg_max_bus

    def step_power(self, P_bus_req, dt):
        """Thực thi công suất bus yêu cầu P_bus_req (>0 xả, <0 sạc).

        Trả về (P_bus_thuc_te, I_sc, bi_bao_hoa). Luôn bảo toàn cân bằng năng lượng và giữ V_oc ∈ [V_min, V_max].
        """
        s, R = self.s, self.R
        P_dis_max, P_chg_max = self.max_bus_powers(dt)
        saturated = False

        if P_bus_req >= 0.0:
            P_bus = min(P_bus_req, P_dis_max)
            saturated = P_bus_req > P_dis_max + 1e-6
            P_term = P_bus / s.eta_dc
            disc = max(self.V_oc ** 2 - 4.0 * R * P_term, 0.0)
            I_sc = (self.V_oc - math.sqrt(disc)) / (2.0 * R) if R > 1e-12 else P_term / max(self.V_oc, 1e-6)
        else:
            P_bus = -min(-P_bus_req, P_chg_max)
            saturated = (-P_bus_req) > P_chg_max + 1e-6
            P_term = P_bus * s.eta_dc  # âm (nạp vào cực tụ)
            disc = max(self.V_oc ** 2 - 4.0 * R * P_term, 0.0)
            I_sc = (self.V_oc - math.sqrt(disc)) / (2.0 * R) if R > 1e-12 else P_term / max(self.V_oc, 1e-6)

        # Cập nhật điện áp tụ (kèm tự phóng nhỏ qua R_leak)
        dV_leak = (self.V_oc / s.R_leak) * dt / self.C if s.R_leak > 0 else 0.0
        V_next = self.V_oc - (I_sc * dt / self.C) - dV_leak
        if V_next < s.V_min:
            V_next = s.V_min
            saturated = True
        elif V_next > s.V_max:
            V_next = s.V_max
            saturated = True
        self.V_oc = V_next
        return P_bus, I_sc, saturated

    def V_term(self, I_sc):
        return self.V_oc - self.R * I_sc

    def heat(self, I_sc):
        return I_sc * I_sc * self.R

    def step_thermal(self, I_sc, T_amb, dt):
        th = self.th
        if not th.on:
            return
        self.T += (self.heat(I_sc) - th.h * th.A * (self.T - T_amb)) * dt / (th.m * th.cp)

    def efficiency(self, I_sc):
        Vt = self.V_term(I_sc)
        if I_sc > 0:
            return self.s.eta_dc * max(Vt / max(self.V_oc, 1e-6), 0.0)
        if I_sc < 0:
            return self.s.eta_dc * (self.V_oc / max(Vt, 1e-6))
        return 1.0


class SCDegradation:
    """Lão hoá siêu tụ theo Eyring-Arrhenius: C_loss[%] (mũ z_C) và R_inc[%] (tuyến tính theo stress)."""

    def __init__(self, p):
        self.a = p.sca
        self.s = p.sc
        self.C_loss = 0.0   # %
        self.R_inc = 0.0    # %

    def copy(self):
        c = SCDegradation.__new__(SCDegradation)
        c.a = self.a
        c.s = self.s
        c.C_loss = self.C_loss
        c.R_inc = self.R_inc
        return c

    def stress_step(self, V_pack, I_sc, T, dt):
        """Tính thời gian ứng suất tương đương dt_eff (giờ) ở điều kiện chuẩn (V_ref, T_ref)."""
        a = self.a
        V_cell = V_pack / self.s.n_series
        k_T = math.exp(a.Ea_deg / R_GAS * (1.0 / a.T_ref - 1.0 / max(T, 200.0)))
        k_V = math.exp(a.beta_V * (V_cell - a.V_cell_ref))
        k_I = 1.0 + a.c_cyc * (I_sc / a.I_ref) ** 2
        return (dt / 3600.0) * k_T * k_V * k_I

    def apply_stress(self, dt_eff_hours):
        if dt_eff_hours <= 0.0:
            return
        a = self.a
        t_eq = (self.C_loss / a.k_C) ** (1.0 / a.z_C) if self.C_loss > 0 else 0.0
        self.C_loss = a.k_C * (t_eq + dt_eff_hours) ** a.z_C
        self.R_inc += a.k_R * dt_eff_hours

    def apply_mission(self, dt_eff_hours):
        self.apply_stress(dt_eff_hours)

    @property
    def SOH_C(self):
        return 1.0 - self.C_loss / self.a.C_EoL

    @property
    def SOH_R(self):
        return 1.0 - self.R_inc / self.a.R_EoL

    @property
    def SOH(self):
        return min(self.SOH_C, self.SOH_R)

    def C(self):
        return max(self.s.C0 * (1.0 - self.C_loss / 100.0), 0.1 * self.s.C0)

    def R(self):
        return self.s.R0 * (1.0 + self.R_inc / 100.0)
