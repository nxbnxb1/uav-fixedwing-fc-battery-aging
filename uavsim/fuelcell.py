"""§5.1 PEMFC và §6.1 lão hoá PEMFC (có hiệu suất năng lượng và suy giảm trong khi bay)."""
import numpy as np
from .params import F_FARADAY, M_H2
from .atmosphere import P0

G_PER_AS = M_H2 / (2 * F_FARADAY)   # g/(A·s); ×60 = 6,27·10⁻⁴ g/(A·min), 🟢 Q25 Eq. 3


class FuelCellStack:
    """Một stack; hệ có n_stack stack giống nhau chia đều công suất."""

    def __init__(self, p):
        self.p = p.fc
        self.fca = p.fca
        self.dV_cell_uV = 0.0      # độ giảm điện áp mỗi cell do lão hoá, µV
        self.health_scale = 1.0    # hệ số suy giảm hiệu suất nhất thời/kịch bản trong khi bay (1.0 = chuẩn)
        self._table = None

    def V0(self, I):
        """Đường phân cực (🟡 fit Q25 Fig. 6): E0 − A ln(1+I/i0) − R I − m exp(n I)."""
        f = self.p
        return f.E0 - f.A * np.log1p(I / f.i0) - f.R * I - f.m_conc * np.exp(f.n_conc * I)

    def V(self, I, p_amb=P0):
        """Điện áp stack có độ cao (🔵 γ, [14]), lão hoá tích luỹ (§6.1) và suy giảm trong khi bay."""
        f = self.p
        I_eff = I * (P0 / p_amb) ** f.gamma_alt
        dv_aging = f.n_cell * self.dV_cell_uV * 1e-6
        dr_aging = self.fca.k_R_aging * dv_aging
        v = (self.V0(I_eff) - dv_aging - dr_aging * I) * self.health_scale
        return np.maximum(v, 0.0)

    def P_net(self, I, p_amb=P0):
        """P_net = k_amb·(V·I − P_aux) (🟢 [Do24] Eq. 3; 🔵 k_amb [13])."""
        f = self.p
        return f.k_amb * (self.V(I, p_amb) * I - f.P_aux)

    def h2_rate(self, I):
        """g/s, 🟢 Q25 Eq. 3 viết theo Faraday; 🔵 k_purge."""
        return (1 + self.p.k_purge) * self.p.n_cell * I * G_PER_AS

    def efficiency(self, I, p_amb=P0):
        """Hiệu suất năng lượng thực tế của stack: η_FC = P_net / (ṁ_H2 · LHV_H2)."""
        P = np.maximum(self.P_net(I, p_amb), 0.0)
        mdot = self.h2_rate(I)
        with np.errstate(divide="ignore", invalid="ignore"):
            eta = np.where(mdot > 0, P / (mdot * self.p.LHV_H2), 0.0)
        return float(eta) if np.ndim(I) == 0 else eta

    def build_table(self, p_amb=P0, n=600):
        """Bảng nghịch P_net → I trên nhánh tăng và điểm công suất hiệu suất cực đại."""
        I = np.linspace(0.0, self.p.I_max, n)
        P = self.P_net(I, p_amb)
        k = int(np.argmax(P))
        P_inc = P[: k + 1]
        I_inc = I[: k + 1]
        eta = self.efficiency(I_inc, p_amb)
        k_opt = int(np.argmax(eta)) if len(eta) > 0 else 0
        self._table = (P_inc, I_inc, p_amb, float(P_inc[k_opt]), float(eta[k_opt]))
        return float(P[k])

    @property
    def P_net_max(self):
        return self._table[0][-1]

    @property
    def P_net_opt(self):
        """Công suất net ứng với hiệu suất η_FC cực đại tại trạng thái lão hoá & độ cao hiện tại."""
        return self._table[3]

    @property
    def eta_max(self):
        return self._table[4]

    def current_for(self, P_net):
        """Dòng cho công suất net yêu cầu (kẹp trong [P_net(0), P_net_max])."""
        P, I = self._table[0], self._table[1]
        return float(np.interp(P_net, P, I))


class FCDegradation:
    """§6.1: ΔV_cell = v_ss·N_ss + v_low·t_low + v_chg·N_chg,eq + v_mid·t_mid + v_high·t_high, nhân k_env."""

    def __init__(self, p):
        self.a = p.fca
        self.fc = p.fc
        self.reset_counters()

    def reset_counters(self):
        self.N_ss = 0
        self.t_low = self.t_mid = self.t_high = 0.0   # giờ
        self.sum_dP = 0.0                              # Σ|ΔP| mỗi stack, W
        self.t_off = 0.0

    def start(self):
        self.N_ss += 1

    def step(self, P_stack, dP_stack, dt, on=True):
        if not on:
            self.t_off += dt / 3600.0
            return
        r = P_stack / self.fc.P_rated
        h = dt / 3600.0
        if r < self.a.low_frac:
            self.t_low += h
        elif r >= self.a.high_frac:
            self.t_high += h
        else:
            self.t_mid += h
        self.sum_dP += abs(dP_stack)

    def chg_term(self):
        a = self.a
        if a.chg_mode == "tuong_doi":
            return a.v_chg * self.sum_dP / (2 * self.fc.P_rated)
        if a.chg_mode == "kW":
            return a.v_chg_kW * self.sum_dP / (1000 * self.fc.n_cell)
        raise ValueError(a.chg_mode)

    def breakdown(self):
        """µV mỗi cell, theo từng nguyên nhân."""
        a = self.a
        d = {
            "start_stop": a.v_ss * self.N_ss,
            "tai_thap": a.v_low * self.t_low,
            "tai_trung_binh": a.v_mid * self.t_mid,
            "tai_cao": a.v_high * self.t_high,
            "chuyen_tai": self.chg_term(),
        }
        return {k: v * a.k_env for k, v in d.items()}

    def dV(self):
        return sum(self.breakdown().values())
