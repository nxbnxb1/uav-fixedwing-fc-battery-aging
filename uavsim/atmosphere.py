"""§7. Khí quyển chuẩn US 1976 (0–11 km) và gió theo MIL-F-8785C.

Khí quyển dùng độ cao MSL; gió rối dùng độ cao AGL (mo_hinh.md §7).
"""
import math
import numpy as np
from scipy.signal import cont2discrete

R0_EARTH = 6356766.0     # m, [US76]
T0, P0 = 288.15, 101325.0
RHO0 = 1.225
M0, R_STAR = 0.0289644, 8.31432   # [US76]
FT = 0.3048


def isa(z_msl, dT=0.0):
    """Trả về (T [K], p [Pa], ρ [kg/m³]) ở độ cao hình học z_msl.

    🟢 [US76] Eq. 18, 23, 33a, 42; dT: dịch nhiệt độ ngày nóng/lạnh ở cùng p (🔵 tham số kịch bản).
    """
    H = R0_EARTH * z_msl / (R0_EARTH + z_msl)
    if H > 11000:
        raise ValueError("chỉ cài tầng 0–11 km")
    T_std = T0 - 0.0065 * H
    p = P0 * (T_std / T0) ** 5.25588
    T = T_std + dT
    rho = p * M0 / (R_STAR * T)
    return T, p, rho


def mean_wind(h_agl, u20):
    """Gió nền theo log, 🟢 MIL-F-8785C §3.7.3.2, z₀ = 2 ft. u20: gió ở 20 ft (m/s)."""
    z0 = 2 * FT
    h = max(h_agl, z0 * 1.01)
    return u20 * math.log(h / z0) / math.log(20 * FT / z0)


def dryden_low_alt(h_agl, u20):
    """Thang chiều dài [m] và cường độ [m/s] của rối tầng thấp (h < 1000 ft AGL).

    🟢 MIL-F-8785C §3.7.3.4, Fig. 10–11. u20 = 15/30/45 kt cho rối nhẹ/vừa/mạnh.
    """
    h_ft = h_agl / FT
    if not (10 <= h_ft < 1000):
        raise NotImplementedError("Dryden tầng 1000–2000 ft và > 2000 ft cần σ theo Fig. 7 của tiêu chuẩn, chưa cài")
    k = 0.177 + 0.000823 * h_ft
    Lw = h_ft
    Lu = Lv = h_ft / k ** 1.2
    sw = 0.1 * u20
    su = sv = sw / k ** 0.4
    return Lu * FT, Lv * FT, Lw * FT, su, sv, sw


class DrydenGust:
    """Bộ lọc Dryden rời rạc hoá ZOH (🟢 MIL-F-8785C §3.7.1.2; [Ma18] Eq. 9; [BM] §4.4).

    Nhiễu trắng liên tục mật độ phổ π (quy ước của tiêu chuẩn với hệ số √(L/πV)) được rời rạc thành
    nhiễu chuẩn phương sai π/dt, để đầu ra có độ lệch chuẩn σ.
    """

    def __init__(self, h_agl, u20, V, dt, seed=0):
        Lu, Lv, Lw, su, sv, sw = dryden_low_alt(h_agl, u20)
        self.dt = dt
        self.rng = np.random.default_rng(seed)
        self.sys = []
        for L, s, kind in ((Lu, su, "u"), (Lv, sv, "vw"), (Lw, sw, "vw")):
            tau = L / V
            if kind == "u":
                num, den = [s * math.sqrt(2 * L / (math.pi * V))], [tau, 1]
            else:
                K = s * math.sqrt(L / (math.pi * V))
                num, den = [K * math.sqrt(3) * tau, K], [tau ** 2, 2 * tau, 1]
            A, B, C, D, _ = cont2discrete(_tf2ss(num, den), dt, method="zoh")
            self.sys.append([A, B, C, D, np.zeros(A.shape[0])])

    def step(self):
        out = []
        for s in self.sys:
            A, B, C, D, x = s
            w = self.rng.normal(0.0, math.sqrt(math.pi / self.dt))
            y = (C @ x + D[:, 0] * w).item()
            s[4] = A @ x + B[:, 0] * w
            out.append(y)
        return tuple(out)  # (u_g, v_g, w_g) trong hệ trục thân, m/s


def _tf2ss(num, den):
    from scipy.signal import tf2ss
    return tf2ss(num, den)
