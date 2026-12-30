"""§5.4 siêu tụ Maxwell BCAP0350, chuỗi n_s cell × n_p nhánh, nối bus qua DC/DC hai chiều.

Điện: C nối tiếp ESR. Nhiệt: một khối mỗi cell (R_ca, C_th của datasheet). Lão hoá: [Kv15] Eq. 3–5, 8–11.
"""
import math
from dataclasses import replace


def rate_SoA(sc, V_cell, T_C, I_rms=0.0):
    """🟢 [Kv15] Eq. 8: dSoA/dt (1/h). V_cell: điện áp trên C (V); T_C: nhiệt độ vỏ (°C); I_rms: A mỗi cell."""
    return (1.0 / sc.T_ref_life * 2 ** ((T_C - sc.theta_ref) / sc.theta0)
            * (2 ** ((V_cell - sc.V_ref) / sc.V0) + sc.K_low)
            * math.exp(sc.k_rms * I_rms / sc.C_cell))


def with_supercap(p, n_p, add_mass=True, **kw):
    """Bật siêu tụ n_p nhánh. add_mass=True: cộng khối lượng cell + DC/DC vào máy bay (vượt MTOW 22 kg của Q25)."""
    sc = replace(p.sc, on=True, n_p=n_p, **kw)
    mx = sc.mass if add_mass else 0.0
    return replace(p, sc=sc, plat=replace(p.plat, m_extra=mx))


class SupercapBank:
    def __init__(self, p, SoA=0.0, T_amb=288.15):
        sc = self.sc = p.sc
        self.C = sc.C_cell * (0.95 - 0.15 * SoA) * sc.n_p / sc.n_s                  # 🟢 [Kv15] Eq. 4
        self.R = sc.ESR_cell / max(1 - 0.3 * SoA, 0.05) * sc.n_s / sc.n_p           # 🟢 [Kv15] Eq. 5
        self.V = sc.V_hold * sc.n_s         # nạp đầy trên mặt đất trước khi cất cánh
        self.V_min = sc.V_min_cell * sc.n_s
        self.T = T_amb
        self.I2f = 0.0                      # A² mỗi cell, bình phương dòng đã lọc ([Kv15] Eq. 9–11)
        self.dSoA = 0.0
        self.I_cell_max, self.T_max, self.V_seen_min = 0.0, T_amb, self.V

    def step(self, P_bus, dt, T_amb):
        """P_bus > 0: xả ra bus; < 0: nạp từ bus (W phía bus). Trả về công suất phía bus thực hiện được (W, trung bình)."""
        sc = self.sc
        P_bus = max(min(P_bus, sc.P_dc_max), -sc.P_dc_max)                          # giới hạn của DC/DC [42, 2026]
        n = max(1, int(math.ceil(dt / 0.1)))
        h, E = dt / n, 0.0
        eta = sc.eta_dcdc
        V_hold = sc.V_hold * sc.n_s
        for _ in range(n):
            I = 0.0
            if P_bus > 0:
                p = P_bus / eta
                d = self.V ** 2 - 4 * self.R * p
                I = (self.V - math.sqrt(d)) / (2 * self.R) if d > 0 else math.inf
                # giới hạn: điện áp cực ≥ V_min và dòng tối đa tuyệt đối của cell
                I = max(min(I, (self.V - self.V_min) / self.R, sc.I_max_cell * sc.n_p, sc.I_dc_max), 0.0)
            elif P_bus < 0:
                p = P_bus * eta
                I = (self.V - math.sqrt(self.V ** 2 - 4 * self.R * p)) / (2 * self.R)
                I = min(max(I, (self.V - V_hold) * self.C / h, -sc.I_dc_max), 0.0)                # không nạp quá V_hold
            P_term = (self.V - self.R * I) * I
            E += (P_term * eta if I > 0 else P_term / eta) * h
            Ic = I / sc.n_p
            self.dSoA += rate_SoA(sc, self.V / sc.n_s, self.T - 273.15, math.sqrt(self.I2f)) * h / 3600
            self.V -= I * h / self.C
            self.I2f += (Ic * Ic - self.I2f) * h / sc.tau_rms
            R_cell = self.R * sc.n_p / sc.n_s
            self.T += (Ic * Ic * R_cell - (self.T - T_amb) / sc.R_ca) * h / sc.C_th
            self.I_cell_max = max(self.I_cell_max, abs(Ic))
            self.T_max = max(self.T_max, self.T)
            self.V_seen_min = min(self.V_seen_min, self.V)
        return E / dt
