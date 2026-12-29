"""§5.1 PEMFC và §6.1 lão hoá PEMFC."""
import numpy as np
from .params import F_FARADAY, M_H2
from .atmosphere import P0

G_PER_AS = M_H2 / (2 * F_FARADAY)   # g/(A·s); ×60 = 6,27·10⁻⁴ g/(A·min), 🟢 Q25 Eq. 3


class FuelCellStack:
    """Một stack; hệ có n_stack stack giống nhau chia đều công suất."""

    def __init__(self, p):
        self.p = p.fc
        self.dV_cell_uV = 0.0      # độ giảm điện áp mỗi cell do lão hoá, µV
        self.dV_kho_uV = 0.0       # phần của dV_cell_uV do cất kho; phần này sụt nhiều hơn khi dòng lớn ([Zh14])
        g = np.asarray(p.fca.g_kho, float)
        self._g = g / g[3:6].mean() if len(g) else None
        self._table = None

    def g_kho(self, I):
        """Hệ số theo dòng của phần già khi cất, = 1 (trung bình) ở 3/7–5/7 dòng lớn nhất (🟢 [Zh14] Table 1;
        🟡 quy đổi theo dòng / dòng định mức: 7 A của Horizon H-300 ↔ I_max của stack này)."""
        if self._g is None:
            return np.ones_like(np.asarray(I, float))
        return np.interp(np.asarray(I, float) / self.p.I_max, np.linspace(0, 1, len(self._g)), self._g)

    def V0(self, I):
        """Đường phân cực (🟡 fit Q25 Fig. 6): E0 − A ln(1+I/i0) − R I − m exp(n I)."""
        f = self.p
        return f.E0 - f.A * np.log1p(I / f.i0) - f.R * I - f.m_conc * np.exp(f.n_conc * I)

    def V(self, I, p_amb=P0):
        """Điện áp stack có độ cao (🔵 γ, [13]) và lão hoá (§6.1)."""
        f = self.p
        I_eff = I * (P0 / p_amb) ** f.gamma_alt
        dV = self.dV_cell_uV
        if self.dV_kho_uV:
            dV = dV + self.dV_kho_uV * (self.g_kho(I_eff) - 1.0)
        return self.V0(I_eff) - f.n_cell * dV * 1e-6

    def P_net(self, I, p_amb=P0):
        """P_net = k_amb·(V·I − P_aux) (🟢 [Do24] Eq. 3; 🔵 k_amb [12])."""
        f = self.p
        return f.k_amb * (self.V(I, p_amb) * I - f.P_aux)

    def _I_cho_phep(self, p_amb, n):
        """Dòng lớn nhất mà điện áp còn ≥ V_min và công suất ≤ P_rated (🟢 [Pro300] §3.3). Stack càng già, dòng này càng nhỏ."""
        f = self.p
        if f.V_min <= 0:
            return f.I_max
        I = np.linspace(0.0, f.I_max, n)
        U = self.V(I, p_amb)
        du = np.minimum((U - f.V_min) / f.V_min, 1 - U * I / f.P_rated)
        if du.min() >= 0:
            return f.I_max
        k = int(np.argmax(du < 0))
        I_gh = I[k - 1] + (I[k] - I[k - 1]) * du[k - 1] / (du[k - 1] - du[k]) if k else 0.0
        return max(I_gh, 1.05 * f.P_aux / U[0])                # quá già: chỉ còn đủ nuôi quạt và bộ điều khiển, công suất net gần 0

    def build_table(self, p_amb=P0, n=600):
        """Bảng nghịch P_net → I trên nhánh tăng của đường công suất, cắt ở giới hạn của hãng. Dựng lại khi lão hoá hoặc độ cao đổi."""
        I = np.linspace(0.0, self._I_cho_phep(p_amb, n), n)
        P = self.P_net(I, p_amb)
        k = int(np.argmax(P))
        self._table = (P[: k + 1], I[: k + 1], p_amb)
        return P[k]

    @property
    def P_net_max(self):
        return self._table[0][-1]

    def current_for(self, P_net):
        """Dòng cho công suất net yêu cầu (đã kẹp trong [P_net(0), P_net_max])."""
        P, I, _ = self._table
        return float(np.interp(P_net, P, I))

    def h2_rate(self, I):
        """g/s, 🟢 Q25 Eq. 3 viết theo Faraday; 🔵 k_purge."""
        return (1 + self.p.k_purge) * self.p.n_cell * I * G_PER_AS


def phan_tai_cao(a, r):
    """Phần thời gian tính theo tốc độ già "tải cao" khi công suất bằng r lần mốc: nhảy bậc ở high_frac, hoặc chuyển dần trong ± be_rong."""
    return float(r >= a.high_frac) if a.be_rong <= 0 else min(max((r - a.high_frac + a.be_rong) / (2 * a.be_rong), 0.0), 1.0)


class FCDegradation:
    """§6.1: ΔV_cell = k·(v_ss·N_ss + v_low·t_low + v_mid·t_mid + v_high·t_high + đổi tải) + v_ss_tho·N_ss, k = k_env·k_dung·f_T.

    Vùng công suất: P_net / mốc, mốc là công suất net lớn nhất HIỆN TẠI của stack (v1.0; hai ngưỡng từ [Hu20]); stack già chạy hết sức là tải cao.
    Đổi tải: mỗi đoạn công suất tăng hoặc giảm liên tục có biên độ a gây hại 0,5·v_chg·(a/P_rated)^m; m = 1 trùng với Σ|ΔP| như trước.
    """

    def __init__(self, p):
        self.a = p.fca
        self.fc = p.fc
        self.T_amb_C = 20.0          # °C, nhiệt độ môi trường trung bình của nhiệm vụ (sim đặt)
        self.reset_counters()

    def reset_counters(self):
        self.N_ss = 0
        self.t_low = self.t_mid = self.t_high = 0.0   # giờ
        self.sum_dP = 0.0                              # Σ|ΔP| mỗi stack, W
        self.sum_m, self._doan = 0.0, 0.0              # Σ(a/P_rated)^m của các đoạn đã xong; đoạn đang chạy (W, có dấu)
        self.t_off = 0.0

    def start(self):
        self.N_ss += 1

    def step(self, P_stack, dP_stack, dt, on=True, P_max=None):
        if not on:
            self.t_off += dt / 3600
            return
        r = P_stack / (P_max if P_max and self.a.vung == "P_max" else self.fc.P_rated)
        h = dt / 3600
        if r < self.a.low_frac:
            self.t_low += h
        else:
            c = phan_tai_cao(self.a, r)
            self.t_high += h * c
            self.t_mid += h * (1 - c)
        self.sum_dP += abs(dP_stack)
        if self.a.m_chg != 1.0:
            if dP_stack * self._doan < 0:
                self.sum_m += (abs(self._doan) / self.fc.P_rated) ** self.a.m_chg
                self._doan = 0.0
            self._doan += dP_stack

    def chg_term(self):
        a = self.a
        if a.chg_mode == "tuong_doi":
            if a.m_chg != 1.0:
                return 0.5 * a.v_chg * (self.sum_m + (abs(self._doan) / self.fc.P_rated) ** a.m_chg)
            return a.v_chg * self.sum_dP / (2 * self.fc.P_rated)        # 🟡 danh nghĩa
        if a.chg_mode == "kW":
            return a.v_chg_kW * self.sum_dP / (1000 * self.fc.n_cell)   # 🟢 [14] Eq. 21 (đầu dưới)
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
        k = a.k_env * a.k_dung * (1 + a.k_T * max(self.T_amb_C - 20.0, 0.0))   # [Vi20]
        d = {n: v * k for n, v in d.items()}
        d["start_stop"] += a.v_ss_tho * self.N_ss
        return d

    def dV(self):
        return sum(self.breakdown().values())
