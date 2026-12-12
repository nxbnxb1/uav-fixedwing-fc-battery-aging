"""§5.2 pin LiPo 6S và §6.2 lão hoá pin."""
import math
import numpy as np
from .params import R_GAS


def v_oc_cell(soc):
    """🟡 [CR06] Eq. 2 (cell LiPo 850 mAh). Tối đa ≈ 4,10 V; mục mở ⚪ #1 (datasheet pack thật)."""
    return (-1.031 * np.exp(-35 * soc) + 3.685 + 0.2156 * soc
            - 0.1178 * soc ** 2 + 0.3201 * soc ** 3)


class BatteryPack:
    """Mô hình R-int (🟢 G23 Eq. 6; [Sa25]); SOC theo 🟢 Q25 Eq. 6."""

    def __init__(self, p):
        self.b = p.bat
        self.Q = p.bat.Q0          # Ah, giảm theo lão hoá
        self.R = p.bat.R0          # Ω, tăng theo lão hoá
        self.soc = p.bat.SOC0

    def V_oc(self, soc=None):
        return self.b.n_series * v_oc_cell(self.soc if soc is None else soc)

    def current_for(self, P):
        """Dòng (A, dương khi xả) cho công suất ở cực P: P = V_oc·I − R·I². Trả về (I, khả_thi)."""
        V = self.V_oc()
        disc = V * V - 4 * self.R * P
        if disc < 0:
            return V / (2 * self.R), False
        return (V - math.sqrt(disc)) / (2 * self.R), True

    def V_term(self, I):
        return self.V_oc() - self.R * I

    def step(self, I, dt):
        eta = 1.0 if I >= 0 else self.b.eta_charge
        self.soc -= eta * I * dt / (3600 * self.Q)


def ca15_aC(ratio, soc_min):
    """🟢 [CA15] Eq. 12."""
    return 137 + 420 * ratio ** 0.34 + 9610 * (soc_min - 0.25) ** 3


def ca15_aR(soc_min, cr_eq):
    """🟢 [CA15] Eq. 23."""
    s = soc_min - 0.25
    return 3.2053e5 + 1.3674e9 * s ** 5.45 + 3.6342e3 * math.exp(0.9179 * (5 - cr_eq) + 1.8277 * s)


class BatDegradation:
    """[CA15]: S_loss[%] = a_C·exp(−E_S/RT)·Ah_n^0,48;  R_inc[%] = a_R·exp(−E_R/RT)·Ah_n.

    Khi a_C đổi giữa các nhiệm vụ, dùng phương pháp throughput tương đương (🟡): tìm Ah_eq cho ra S_loss
    hiện tại với a_C mới rồi cộng tiếp. R_inc tuyến tính theo Ah nên cộng trực tiếp.
    Ah_n = Ah_pack·15/32, Ah là throughput sạc + xả (🟡 §6.2).
    """

    def __init__(self, p):
        self.a = p.bata
        self.b = p.bat
        self.S_loss = 0.0      # %
        self.R_inc = 0.0       # %

    def apply_mission(self, Ah_pack, soc_min, ratio, cr_eq, T=None):
        a = self.a
        T = self.b.T_cell if T is None else T
        if soc_min < 0.25:
            soc_min = 0.25   # ngoài miền hợp lệ của [CA15] Table 1; kẹp và báo ở kết quả nhiệm vụ
        if a.Ratio >= 0:
            ratio = a.Ratio
        Ah_n = Ah_pack * a.Q_cell_ref / self.b.Q0
        kS = ca15_aC(ratio, soc_min) * math.exp(-a.Ea_S / (R_GAS * T))
        Ah_eq = (self.S_loss / kS) ** (1 / a.z_S) if self.S_loss > 0 else 0.0
        self.S_loss = kS * (Ah_eq + Ah_n) ** a.z_S
        self.R_inc += ca15_aR(soc_min, cr_eq) * math.exp(-a.Ea_R / (R_GAS * T)) * Ah_n

    @property
    def SOH(self):
        return 1 - self.S_loss / self.a.S_EoL

    def Q(self):
        return self.b.Q0 * (1 - self.S_loss / 100)

    def R(self):
        return self.b.R0 * (1 + self.R_inc / 100)


# ---- Wang 2011 [10]: chỉ dùng để kiểm chứng (tái tạo Q25 Fig. 17–18), §6.2 ----
_WANG_C = np.array([0.5, 2.0, 6.0, 10.0])
_WANG_B = np.array([31630.0, 21681.0, 12934.0, 15512.0])   # 🟢 [10] Table 3


def wang2011_qloss(Ah_discharge_pack, c_rate, T=298.15, Q_pack=32.0):
    """Q_loss[%] = B(C)·exp(−(31700 − 370,3·C)/RT)·Ah^0,55; 🟢 [10] Eq. 7, Table 3.

    Ah chỉ tính throughput xả, quy về cell 2 Ah: Ah_n = Ah_xả,pack·2/Q_pack. B nội suy tuyến tính theo C.
    """
    B = np.interp(c_rate, _WANG_C, _WANG_B)
    Ea = 31700 - 370.3 * c_rate
    Ah_n = Ah_discharge_pack * 2.0 / Q_pack
    return B * np.exp(-Ea / (R_GAS * T)) * Ah_n ** 0.55
