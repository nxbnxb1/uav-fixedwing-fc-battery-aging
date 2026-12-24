"""§5.2 pin LiPo 6S và §6.2 lão hoá pin."""
import math
import numpy as np
from .params import R_GAS


# 🟢 Điện áp hở mạch mỗi cell LiHV theo SOC 0; 0,05; …; 1: đường xả 0,1C ở 26 °C của cell Melasta SLPBA842124HV (LCO/graphite dạng túi 6,5 Ah,
# sạc 4,35 V, [Me25] doi:10.5281/zenodo.15553919), cộng lại sụt áp I·R 4 mV. Đối chiếu với cell LCO 4,4 V của CALCE: ket_qua/khop_dien_ap_pin.txt
OCV_LIHV = (3.000, 3.637, 3.689, 3.715, 3.739, 3.757, 3.770, 3.780, 3.793, 3.809, 3.829, 3.856, 3.894, 3.933, 3.964, 4.000, 4.071, 4.110, 4.162, 4.221, 4.332)


def v_oc_cell(soc, loai="LiHV"):
    """V mỗi cell. "LiHV": bảng trên; "CR06": 🟡 [CR06] Eq. 2 (cell LiPo 850 mAh, tối đa 4,10 V), chỉ để tái tạo Q25."""
    soc = np.clip(soc, 0.0, 1.0)   # ngoài [0, 1] đường cong không có nghĩa; hết pin được báo ở sim (t_bat_empty_s)
    if loai == "CR06":
        return (-1.031 * np.exp(-35 * soc) + 3.685 + 0.2156 * soc
                - 0.1178 * soc ** 2 + 0.3201 * soc ** 3)
    return np.interp(soc, np.linspace(0, 1, len(OCV_LIHV)), OCV_LIHV)


class BatteryPack:
    """V = V_oc(SOC) − I·R_s(T) − η_ct(I, T). SOC theo 🟢 Q25 Eq. 6.

    η_ct = n_s·v_T·asinh(I·R_ct/(n_s·v_T)), v_T = n_bv·2RT/F (Butler–Volmer đối xứng; dòng nhỏ thì về I·R_ct) khi batt.bv = True.
    R25 (cả pack, 25 °C, dòng nhỏ, SOC 50–70%) = phần dây và đầu nối R_day (không già, không đổi theo nhiệt độ) + phần cell; phần cell chia R_s / R_ct theo f_ct,
    đổi theo nhiệt độ, và R_ct tăng khi SOC < 50% hoặc > 70% (§5.3, khớp với [Wg13]).
    """

    def __init__(self, p, T_amb=None):
        self.b = p.bat
        self.th = p.batt
        self.Q = p.bat.Q0          # Ah, giảm theo lão hoá
        self.R25 = p.bat.R0        # Ω ở T_ref, tăng theo lão hoá
        self.R_day = p.batt.f_day * p.bat.R0 if p.batt.on else 0.0
        self.soc = p.bat.SOC0
        T0 = p.bat.T_cell if T_amb is None else T_amb
        self.T = T0 + p.batt.dT0 if p.batt.on else p.bat.T_cell
        x = np.linspace(0, 1, 1001)
        self._voc = (self.b.n_series * v_oc_cell(x, self.b.ocv)).tolist()
        self.I_cham = 0.0          # A, dòng đã lọc bậc một, cho phần sụt áp hình thành chậm (batt.f_cham)

    def _tach(self):
        """(R_s, R_ct, n_s·v_T) ở nhiệt độ hiện tại."""
        th = self.th
        if not th.on:
            return self.R25, 0.0, 1.0
        x = 1.0 / self.T - 1.0 / th.T_ref
        cell = max(self.R25 - self.R_day, 0.0)
        rc = cell * th.f_ct * (1.0 + th.k_soc * (max(0.5 - self.soc, 0.0) / 0.2) ** 2 + th.k_cao * (max(self.soc - 0.7, 0.0) / 0.3) ** 2)
        return (self.R_day + cell * (1 - th.f_ct) * math.exp(th.E_s / R_GAS * x), rc * math.exp(th.E_ct / R_GAS * x),
                self.b.n_series * th.n_bv * 2 * R_GAS * self.T / 96485.0)

    @property
    def R(self):
        """Điện trở khi dòng nhỏ, R(T) §5.3."""
        rs, rc, _ = self._tach()
        return rs + rc

    def _nhanh(self):
        """(sụt áp chậm đã có sẵn V, R_s, R_ct, n_s·v_T của phần đáp ứng ngay). f_cham = 0 thì phần chậm bằng 0 và mọi thứ như công thức gốc."""
        rs, rc, v = self._tach()
        f = self.th.f_cham
        if f == 0.0:
            return 0.0, rs, rc, v
        s, J = rs - self.R_day, self.I_cham
        return f * (J * s + (v * math.asinh(J * rc / v) if self.th.bv else J * rc)), self.R_day + (1 - f) * s, (1 - f) * rc, (1 - f) * v

    def sut_ap(self, I):
        """Sụt áp của pack (V) ở dòng I (A, dương khi xả)."""
        d, rs, rc, v = self._nhanh()
        return d + I * rs + (v * math.asinh(I * rc / v) if self.th.bv else I * rc)

    def heat(self, I):
        """Nhiệt sinh (W), I > 0 khi xả: I·(V_oc − V) − I·T·n_s·dU/dT (dạng Bernardi, dấu theo [Sp23])."""
        return I * self.sut_ap(I) - I * self.T * self.b.n_series * self.th.dUdT

    def step_thermal(self, I, T_amb, dt):
        """§5.3: m·c_p·dT/dt = Q_gen − h·A·(T − T_amb). Euler hiện; ổn định vì dt ≪ m·c_p/(h·A) ≈ 4900 s."""
        th = self.th
        if not th.on:
            return
        self.T += (self.heat(I) - th.h * th.A * (self.T - T_amb)) * dt / (th.m * th.cp)

    def V_oc(self, soc=None):
        x = min(max(self.soc if soc is None else soc, 0.0), 1.0) * 1000
        i = min(int(x), 999)
        return self._voc[i] + (x - i) * (self._voc[i + 1] - self._voc[i])

    def V_term(self, I):
        return self.V_oc() - self.sut_ap(I)

    def current_for(self, P):
        """Dòng (A, dương khi xả) cho công suất ở cực P = I·V(I). Trả về (I, khả_thi).

        I·V(I) lõm, nên Newton từ I = P/V_oc (bên trái nghiệm) tiến đơn điệu tới nghiệm, không vọt lố.
        """
        d0, rs, rc, v = self._nhanh()
        V0 = self.V_oc() - d0
        if not self.th.bv or rc == 0.0:
            R = rs + rc
            disc = V0 * V0 - 4 * R * P
            return (V0 / (2 * R), False) if disc < 0 else ((V0 - math.sqrt(disc)) / (2 * R), True)
        I = Ic = P / V0
        for _ in range(60):
            y = I * rc / v
            V = V0 - I * rs - v * math.asinh(y)
            f, d = I * V - P, V - I * (rs + rc / math.sqrt(1 + y * y))
            if d <= 0:                                             # quá đỉnh công suất: không đáp ứng được, trả dòng ở đỉnh
                a, b = Ic, I
                for _ in range(40):
                    m = 0.5 * (a + b)
                    y = m * rc / v
                    a, b = (m, b) if V0 - m * rs - v * math.asinh(y) > m * (rs + rc / math.sqrt(1 + y * y)) else (a, m)
                return a, False
            Ic = I
            dI = -f / d
            I += dI
            if abs(dI) < 1e-6 * (1 + abs(I)):
                return I, True
        return I, False

    def step(self, I, dt):
        eta = 1.0 if I >= 0 else self.b.eta_charge
        self.soc -= eta * I * dt / (3600 * self.Q)
        if self.th.f_cham > 0.0:
            self.I_cham += (I - self.I_cham) * (1.0 - math.exp(-dt / self.th.tau_cham))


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
        self.phan_cell = 1.0 - p.batt.f_day if p.batt.on else 1.0     # dây nối không già (§5.3)
        self.S_loss = 0.0      # %
        self.R_inc = 0.0       # %

    def apply_mission(self, Ah_pack, soc_min, ratio, cr_eq, T=None, T_R=None, n=1, Ah_nap=0.0, SOC_end=None):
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
        Ah_n = (Ah_pack + Ah_nap) * a.Q_cell_ref / self.b.Q0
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
        """Ω của cả pack ở 25 °C, dòng nhỏ."""
        return self.b.R0 * (1 + self.phan_cell * self.R_inc / 100)


class LCODegradation:
    """§6.3. Lão hoá pin LCO/graphite dạng túi, khớp với dữ liệu đo mở (CALCE PLN, DOE, PL).

    q_cal: do cất giữ (thời gian, nhiệt độ, SOC); q_cyc: do sạc xả (EFC, nhiệt độ, độ sâu xả).
    Hai phần cộng nhau; khi tổng vượt q_knee thì phần tiếp theo nhanh gấp m_knee lần. Điện trở CELL tăng tỉ lệ với mất dung lượng (R_inc, %); dây nối không già.
    Điều kiện đổi giữa các nhiệm vụ: dùng thời gian / EFC tương đương (🟡, như BatDegradation).
    """

    def __init__(self, p):
        self.a, self.b = p.bata, p.bat
        self.phan_cell = 1.0 - p.batt.f_day if p.batt.on else 1.0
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
        g = q if a.gay_o == "tong" else self.q_cyc                # phần được so với điểm gãy
        moi = q if g <= a.q_knee else q + (a.m_knee - 1) * (g - a.q_knee)
        moi = min(moi, 100.0)
        self.R_inc += a.he_so_r * float(np.interp(T_C, a.T_cyc, a.r_Q)) * max(moi - self.S_loss, 0.0)
        self.S_loss = max(moi, self.S_loss)

    def apply_mission(self, Ah_pack, soc_min, ratio, cr_eq, T=None, T_R=None, n=1, Ah_nap=0.0, SOC_end=None):
        """Ah_pack: tổng sạc + xả trong lúc bay của n nhiệm vụ; Ah_nap: phần sạc lại dưới đất. Mỗi nhiệm vụ kèm ngay_moi_chuyen ngày cất.

        SOC_store < 0: cất nguyên mức sạc lúc hạ cánh (SOC_end), sạc đầy ngay trước chuyến sau. SOC_store ≥ 0 mà thấp hơn SOC_end
        thì phải xả bớt để cất rồi sạc lại, phần đó cũng tính là sạc xả.
        """
        a = self.a
        T_C = (self.b.T_cell if T is None else T) - 273.15
        SOC_end = soc_min if SOC_end is None else SOC_end
        cat = SOC_end if a.SOC_store < 0 else a.SOC_store
        self.cat_kho(n * a.ngay_moi_chuyen, a.T_store, cat)
        them = 2 * max(SOC_end - cat, 0.0) * self.b.Q0 * n
        self.chu_ky((Ah_pack + Ah_nap + them) / (2 * self.b.Q0), self.b.SOC0 - min(soc_min, cat if them else 1.0), T_C)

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


# ---- Wang 2011 [9]: chỉ dùng để kiểm chứng (tái tạo Q25 Fig. 17–18), §6.2 ----
_WANG_C = np.array([0.5, 2.0, 6.0, 10.0])
_WANG_B = np.array([31630.0, 21681.0, 12934.0, 15512.0])   # 🟢 [9] Table 3


def wang2011_qloss(Ah_discharge_pack, c_rate, T=298.15, Q_pack=32.0):
    """Q_loss[%] = B(C)·exp(−(31700 − 370,3·C)/RT)·Ah^0,55; 🟢 [9] Eq. 7, Table 3.

    Ah chỉ tính throughput xả, quy về cell 2 Ah: Ah_n = Ah_xả,pack·2/Q_pack. B nội suy tuyến tính theo C.
    """
    B = np.interp(c_rate, _WANG_C, _WANG_B)
    Ea = 31700 - 370.3 * c_rate
    Ah_n = Ah_discharge_pack * 2.0 / Q_pack
    return B * np.exp(-Ea / (R_GAS * T)) * Ah_n ** 0.55
