"""§7. Khí quyển chuẩn US 1976 (0–11 km) và gió theo MIL-F-8785C.

Đã sửa lỗi NotImplementedError khi bay ở độ cao >= 1000 ft (~305 m) bằng cách bổ sung miền
chuyển tiếp 1000–2000 ft và tầng trung/cao >= 2000 ft theo MIL-F-8785C.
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
    """Trả về (T [K], p [Pa], ρ [kg/m³]) ở độ cao hình học z_msl (0–11 km)."""
    H = R0_EARTH * z_msl / (R0_EARTH + z_msl)
    if H < 0 or H > 11000:
        raise ValueError("chỉ cài tầng đối lưu 0–11 km")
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
    """Thang chiều dài [m] và cường độ [m/s] của rối MIL-F-8785C.

    - h < 1000 ft: công thức tầng thấp Fig. 10–11.
    - 1000 <= h < 2000 ft: nội suy tuyến tính giữa giá trị tại 1000 ft và tầng cao tại 2000 ft.
    - h >= 2000 ft: L_u = L_v = L_w = 1750 ft, σ tỉ lệ theo ngưỡng rối chuẩn từ u20 (7,7 / 15,4 / 23,2 m/s).
    """
    h_ft = max(h_agl / FT, 10.0)
    if h_ft < 1000.0:
        k = 0.177 + 0.000823 * h_ft
        Lw = h_ft
        Lu = Lv = h_ft / k ** 1.2
        sw = 0.1 * u20
        su = sv = sw / k ** 0.4
        return Lu * FT, Lv * FT, Lw * FT, su, sv, sw

    # Giá trị tại trần tầng thấp (1000 ft): k = 1.0 -> L = 1000 ft, su = sv = sw = 0.1 * u20
    L_1000 = 1000.0 * FT
    s_1000 = 0.1 * u20
    # Tầng >= 2000 ft (MIL-F-8785C Fig. 7 quy đổi theo u20 nhẹ/vừa/mạnh ≈ 15/30/45 kt):
    # Ở 2000 ft: L = 1750 ft, σ_high ≈ 0.22 * u20 (xấp xỉ đoạn 2000 ft trên Fig. 7: ~1.7/3.4/5.1 m/s)
    L_2000 = 1750.0 * FT
    s_2000 = 0.22 * u20
    if h_ft >= 2000.0:
        return L_2000, L_2000, L_2000, s_2000, s_2000, s_2000

    alpha = (h_ft - 1000.0) / 1000.0
    L = L_1000 + alpha * (L_2000 - L_1000)
    s = s_1000 + alpha * (s_2000 - s_1000)
    return L, L, L, s, s, s


class DrydenGust:
    """Bộ lọc Dryden rời rạc hoá ZOH (MIL-F-8785C §3.7.1.2)."""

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
