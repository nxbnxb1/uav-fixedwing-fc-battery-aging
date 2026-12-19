"""§5.2 pin LiPo 6S, §5.3 mô hình nhiệt & R(T), §6.2 lão hoá [CA15] (đã sửa lỗi kẹp biên SOC trên)."""
import math
import numpy as np
from .params import R_GAS


def v_oc_cell(soc):
    """🟡 [CR06] Eq. 2 (cell LiPo 850 mAh). Kẹp SOC về [0, 1] để tránh nổ hàm mũ khi SOC < 0."""
    s = np.clip(soc, 0.0, 1.0)
    return (-1.031 * np.exp(-35.0 * s) + 3.685 + 0.2156 * s
            - 0.1178 * s ** 2 + 0.3201 * s ** 3)


class BatteryPack:
    """Mô hình R-int (🟢 G23 Eq. 6; [Sa25]); SOC theo 🟢 Q25 Eq. 6."""

    def __init__(self, p, T_amb=None):
        self.b = p.bat
        self.th = p.batt
        self.Q = p.bat.Q0          # Ah, giảm theo lão hoá
        self.R25 = p.bat.R0        # Ω ở T_ref, tăng theo lão hoá
        self.soc = p.bat.SOC0
        T0 = p.bat.T_cell if T_amb is None else T_amb
        self.T = T0 + p.batt.dT0 if p.batt.on else p.bat.T_cell

    @property
    def R(self):
        """R(T) §5.3: phần chuyển điện tích theo E_ct ([Tr14]), phần còn lại theo E_s."""
        th = self.th
        if not th.on:
            return self.R25
        x = 1.0 / self.T - 1.0 / th.T_ref
        return self.R25 * (th.f_ct * math.exp(th.E_ct / R_GAS * x)
                           + (1 - th.f_ct) * math.exp(th.E_s / R_GAS * x))

    def heat(self, I):
        """Nhiệt sinh (W), I > 0 khi xả: I²R − I·T·n_s·dU/dT."""
        return I * I * self.R - I * self.T * self.b.n_series * self.th.dUdT

    def step_thermal(self, I, T_amb, dt):
        """§5.3: m·c_p·dT/dt = Q_gen − h·A·(T − T_amb)."""
        th = self.th
        if not th.on:
            return
        self.T += (self.heat(I) - th.h * th.A * (self.T - T_amb)) * dt / (th.m * th.cp)

    def V_oc(self, soc=None):
        return float(self.b.n_series * v_oc_cell(self.soc if soc is None else soc))

    def P_max_discharge(self):
        V = self.V_oc()
        return V * V / (4.0 * self.R)

    def current_for(self, P):
        """Dòng (A, dương khi xả) cho công suất ở cực P: P = V_oc·I − R·I². Trả về (I, khả_thi)."""
        V = self.V_oc()
        disc = V * V - 4.0 * self.R * P
        if disc < 0.0:
            return V / (2.0 * self.R), False
        return (V - math.sqrt(disc)) / (2.0 * self.R), True

    def power_for(self, I):
        return self.V_oc() * I - self.R * I * I

    def V_term(self, I):
        return self.V_oc() - self.R * I

    def efficiency(self, I):
        """Hiệu suất tức thời của pin (xả: V_term/V_oc; sạc: η_charge * V_oc/V_term)."""
        V = self.V_oc()
        Vt = self.V_term(I)
        if I > 0:
            return max(Vt / V, 0.0) if V > 0 else 0.0
        if I < 0:
            return self.b.eta_charge * (V / Vt) if Vt > 0 else 0.0
        return 1.0

    def step(self, I, dt):
        eta = 1.0 if I >= 0 else self.b.eta_charge
        self.soc = float(np.clip(self.soc - eta * I * dt / (3600.0 * self.Q), 0.0, 1.0))


def ca15_aC(ratio, soc_min):
    """🟢 [CA15] Eq. 12."""
    return 137.0 + 420.0 * ratio ** 0.34 + 9610.0 * (soc_min - 0.25) ** 3


def ca15_aR(soc_min, cr_eq):
    """🟢 [CA15] Eq. 23."""
    s = soc_min - 0.25
    return 3.2053e5 + 1.3674e9 * s ** 5.45 + 3.6342e3 * math.exp(0.9179 * (5.0 - cr_eq) + 1.8277 * s)


class BatDegradation:
    """[CA15]: S_loss[%] = a_C·exp(−E_S/RT)·Ah_n^0,48;  R_inc[%] = a_R·exp(−E_R/RT)·Ah_n.

    Sửa lỗi: kẹp soc_min vào đúng miền hợp lệ [0.25, 0.45] của [CA15] Table 1 để tránh đa thức
    bậc 5.45 nổ 200–400x ở các chuyến bay nông (SOC_min cao).
    """

    def __init__(self, p):
        self.a = p.bata
        self.b = p.bat
        self.S_loss = 0.0      # %
        self.R_inc = 0.0       # %

    def copy(self):
        c = BatDegradation.__new__(BatDegradation)
        c.a = self.a
        c.b = self.b
        c.S_loss = self.S_loss
        c.R_inc = self.R_inc
        return c

    def apply_mission(self, Ah_pack, soc_min, ratio, cr_eq, T=None, T_R=None):
        """T: nhiệt độ tương đương cho mất dung lượng; T_R: cho tăng điện trở."""
        if Ah_pack <= 0.0:
            return
        a = self.a
        T = self.b.T_cell if T is None else T
        T_R = T if T_R is None else T_R
        soc_c = min(max(soc_min, 0.25), a.clamp_soc_hi)
        if a.Ratio >= 0:
            ratio = a.Ratio
        ratio = min(max(ratio, 0.0), 1.0)
        Ah_n = Ah_pack * a.Q_cell_ref / self.b.Q0
        kS = ca15_aC(ratio, soc_c) * math.exp(-a.Ea_S / (R_GAS * T))
        Ah_eq = (self.S_loss / kS) ** (1.0 / a.z_S) if self.S_loss > 0 else 0.0
        self.S_loss = kS * (Ah_eq + Ah_n) ** a.z_S
        self.R_inc += ca15_aR(soc_c, cr_eq) * math.exp(-a.Ea_R / (R_GAS * T_R)) * Ah_n

    @property
    def SOH_Q(self):
        return 1.0 - self.S_loss / self.a.S_EoL

    @property
    def SOH_R(self):
        return 1.0 - self.R_inc / self.a.R_EoL

    @property
    def SOH(self):
        return min(self.SOH_Q, self.SOH_R)

    def Q(self):
        return max(self.b.Q0 * (1.0 - self.S_loss / 100.0), 0.1 * self.b.Q0)

    def R(self):
        return self.b.R0 * (1.0 + self.R_inc / 100.0)


def arrhenius_T_eq(w, T, Ea):
    """Nhiệt độ tương đương theo Arrhenius, trọng số w = |I|·dt."""
    w = np.asarray(w, float)
    T = np.asarray(T, float)
    if w.sum() <= 0:
        return float(T.mean())
    k = np.sum(w * np.exp(-Ea / (R_GAS * T))) / w.sum()
    return float(-Ea / (R_GAS * np.log(k)))


# ---- Wang 2011 [10]: chỉ dùng để kiểm chứng (tái tạo Q25 Fig. 17–18), §6.2 ----
_WANG_C = np.array([0.5, 2.0, 6.0, 10.0])
_WANG_B = np.array([31630.0, 21681.0, 12934.0, 15512.0])


def wang2011_qloss(Ah_discharge_pack, c_rate, T=298.15, Q_pack=32.0):
    """Q_loss[%] = B(C)·exp(−(31700 − 370,3·C)/RT)·Ah^0,55; 🟢 [10] Eq. 7, Table 3."""
    B = np.interp(c_rate, _WANG_C, _WANG_B)
    Ea = 31700.0 - 370.3 * c_rate
    Ah_n = Ah_discharge_pack * 2.0 / Q_pack
    return B * np.exp(-Ea / (R_GAS * T)) * Ah_n ** 0.55
