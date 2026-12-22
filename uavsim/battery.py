"""§5.2 pin LiPo 6S và §6.2 lão hoá pin."""
import math
import numpy as np
from .params import R_GAS


def v_oc_cell(soc):
    """🟡 [CR06] Eq. 2 (cell LiPo 850 mAh). Tối đa ≈ 4,10 V; mục mở ⚪ #1 (datasheet pack thật)."""
    soc = np.clip(soc, 0.0, 1.0)   # ngoài [0, 1] đường cong không có nghĩa; hết pin được báo ở sim (t_bat_empty_s)
    return (-1.031 * np.exp(-35 * soc) + 3.685 + 0.2156 * soc
            - 0.1178 * soc ** 2 + 0.3201 * soc ** 3)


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
        """Nhiệt sinh (W), I > 0 khi xả: Joule I²R − I·T·n_s·dU/dT (dạng Bernardi, [Bx20] Eq. 5 sửa dấu và thừa số T)."""
        return I * I * self.R - I * self.T * self.b.n_series * self.th.dUdT

    def step_thermal(self, I, T_amb, dt):
        """§5.3: m·c_p·dT/dt = Q_gen − h·A·(T − T_amb). Euler hiện; ổn định vì dt ≪ m·c_p/(h·A) ≈ 4900 s."""
        th = self.th
        if not th.on:
            return
        self.T += (self.heat(I) - th.h * th.A * (self.T - T_amb)) * dt / (th.m * th.cp)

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

    def apply_mission(self, Ah_pack, soc_min, ratio, cr_eq, T=None, T_R=None, n=1):
        """T: nhiệt độ tương đương cho mất dung lượng; T_R: cho tăng điện trở (mặc định = T)."""
        a = self.a
        T = self.b.T_cell if T is None else T
        T_R = T if T_R is None else T_R
        # [CA15] Table 1 chỉ thử SOC_min 25–45%. Ngoài miền đó, đa thức (soc_min − 0,25)^5,45 của Eq. 23
        # tăng rất nhanh (SOC_min 0,94 cho a_R lớn gấp hàng trăm lần), nên kẹp về biên thay vì ngoại suy.
        # Lỗi do bạn Quốc Anh phát hiện (PR #2).
        soc_min = min(max(soc_min, a.soc_min_lo), a.soc_min_hi)
        if a.Ratio >= 0:
            ratio = a.Ratio
        Ah_n = Ah_pack * a.Q_cell_ref / self.b.Q0
        kS = ca15_aC(ratio, soc_min) * math.exp(-a.Ea_S / (R_GAS * T))
        Ah_eq = (self.S_loss / kS) ** (1 / a.z_S) if self.S_loss > 0 else 0.0
        self.S_loss = kS * (Ah_eq + Ah_n) ** a.z_S
        self.R_inc += ca15_aR(soc_min, cr_eq) * math.exp(-a.Ea_R / (R_GAS * T_R)) * Ah_n

    @property
    def SOH(self):
        return 1 - self.S_loss / self.a.S_EoL

    def Q(self):
        return self.b.Q0 * (1 - self.S_loss / 100)

    def R(self):
        return self.b.R0 * (1 + self.R_inc / 100)


class LCODegradation:
    """§6.3. Lão hoá pin LCO/graphite dạng túi, khớp với dữ liệu đo mở (CALCE PLN, DOE, PL).

    q_cal: do cất giữ (thời gian, nhiệt độ, SOC); q_cyc: do sạc xả (EFC, nhiệt độ, độ sâu xả).
    Hai phần cộng nhau; khi tổng vượt q_knee thì phần tiếp theo nhanh gấp m_knee lần. Điện trở tăng tỉ lệ với mất dung lượng.
    Điều kiện đổi giữa các nhiệm vụ: dùng thời gian / EFC tương đương (🟡, như BatDegradation).
    """

    def __init__(self, p):
        self.a, self.b = p.bata, p.bat
        self.q_cal = self.q_cyc = 0.0      # %
        self.S_loss = self.R_inc = 0.0     # %

    @staticmethod
    def _cong(q, k, x, z):
        return k * ((q / k) ** (1 / z) + x) ** z if k > 0 else q

    def cat_kho(self, ngay, T_C, soc):
        a = self.a
        k = a.kc * math.exp(-a.Ea_cal / R_GAS * (1 / (T_C + 273.15) - 1 / 298.15)) * math.exp(a.b_soc * (soc - 0.5))
        self.q_cal = self._cong(self.q_cal, k, ngay / 100, a.z_cal)
        self._tong(T_C)

    def chu_ky(self, efc, dod, T_C):
        a = self.a
        k = float(np.interp(T_C, a.T_cyc, a.k_cyc)) * min(max(dod, 0.0), 1.0) ** a.n_dod
        self.q_cyc = self._cong(self.q_cyc, k, efc / 100, a.z_cyc)
        self._tong(T_C)

    def _tong(self, T_C):
        a = self.a
        q = self.q_cal + self.q_cyc
        moi = q if q <= a.q_knee else a.q_knee + a.m_knee * (q - a.q_knee)
        moi = min(moi, 100.0)
        self.R_inc += float(np.interp(T_C, a.T_cyc, a.r_Q)) * max(moi - self.S_loss, 0.0)
        self.S_loss = max(moi, self.S_loss)

    def apply_mission(self, Ah_pack, soc_min, ratio, cr_eq, T=None, T_R=None, n=1):
        """Ah_pack: tổng sạc + xả của n nhiệm vụ. Mỗi nhiệm vụ kèm ngay_moi_chuyen ngày cất giữ."""
        a = self.a
        T_C = (self.b.T_cell if T is None else T) - 273.15
        self.cat_kho(n * a.ngay_moi_chuyen, a.T_store, a.SOC_store)
        self.chu_ky(Ah_pack / (2 * self.b.Q0), self.b.SOC0 - soc_min, T_C)

    SOH = BatDegradation.SOH
    Q = BatDegradation.Q
    R = BatDegradation.R


def arrhenius_T_eq(w, T, Ea):
    """Nhiệt độ tương đương theo Arrhenius, trọng số w = |I|·dt (🟡 §5.3).

    [CA15] cho tốc độ lão hoá theo Ah tỉ lệ exp(−E_a/RT); lấy trung bình exp(−E_a/RT) theo throughput rồi
    đổi ngược ra T. Đúng cho R_inc (tuyến tính theo Ah), gần đúng cho S_loss (mũ 0,48).
    """
    w = np.asarray(w, float)
    T = np.asarray(T, float)
    if w.sum() <= 0:
        return float(T.mean())
    k = np.sum(w * np.exp(-Ea / (R_GAS * T))) / w.sum()
    return float(-Ea / (R_GAS * np.log(k)))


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
