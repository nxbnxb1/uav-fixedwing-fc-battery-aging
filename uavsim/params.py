"""Toàn bộ tham số mô hình, theo mo_hinh.md v0.4 + mở rộng Siêu tụ (SC) & lão hoá trong khi bay.

Mỗi tham số ghi nhãn nguồn:
  🟢 lấy trực tiếp từ bài đã đọc toàn văn
  🟡 suy ra từ số liệu có nguồn
  🔵 siêu tham số: giá trị danh nghĩa + khoảng (HYPER) để phân tích độ nhạy
"""
from dataclasses import dataclass, field, replace

G0 = 9.80665           # m/s², [US76]
R_GAS = 8.314462618    # J/(mol·K)
F_FARADAY = 96485.332  # C/mol
M_H2 = 2.01588         # g/mol


@dataclass(frozen=True)
class Platform:
    """§1. Mugin EV-350 theo Q25."""
    m: float = 22.0             # kg, MTOW, 🟢 Q25 §2.3
    S: float = 1.0              # m², 🟢 Q25 Table 1
    b: float = 3.5              # m, 🟢 Q25 Table 1
    V_cruise: float = 21.0      # m/s, 🟢 Q25 Table 1
    V_max: float = 30.0         # m/s, 🟢 Q25 Table 1
    V_stall: float = 15.0       # m/s, 🟢 Q25 Table 1
    D_rotor: float = 24 * 0.0254  # m, 4 rotor nâng 24", 🟢 Q25 Table 1
    n_rotor: int = 4

    @property
    def AR(self):               # 🟡 12,25
        return self.b ** 2 / self.S

    @property
    def W(self):
        return self.m * G0

    @property
    def CL_max(self):           # 🟡 2mg/(ρ₀V_stall²S) = 1,57
        return 2 * self.W / (1.225 * self.V_stall ** 2 * self.S)

    @property
    def A_disk(self):           # 🟡 1,167 m²
        import math
        return self.n_rotor * math.pi * (self.D_rotor / 2) ** 2


@dataclass(frozen=True)
class Aero:
    """§3–4. Khí động và công suất."""
    e: float = 0.70              # 🔵 0,60–0,77, [NS12]
    eta_cr: float = 0.60         # 🔵 0,60–0,70, η_prop·η_motor·η_ESC
    P_cruise_ref: float = 690.0  # W, công suất đẩy hành trình đọc từ Q25 Fig. 5 (🟡)
    P_hover: float = 2850.0      # W, 🟡 Q25 Fig. 5
    T_transition: float = 60.0   # s, 🟢 Q25 §2.4
    P_avionics: float = 25.0     # W, 🔵 15–45
    P_payload: float = 0.0       # W, tham số kịch bản


@dataclass(frozen=True)
class FuelCell:
    """§5.1. PEMFC 3 × 300 W, open-cathode."""
    n_stack: int = 3             # 🟢 Q25 §2.5
    P_rated: float = 300.0       # W mỗi stack, 🟢 Q25 §2.5
    n_cell: int = 40             # 🟢 Q25 Eq. 3
    eta_dc: float = 0.97         # 🟡 Q25 §2.7 (873/900)
    H2_mass: float = 104.0       # g, 🟢 Q25 Table 5
    # Đường phân cực fit trên Q25 Fig. 6 (🟡)
    E0: float = 34.345
    A: float = 2.479
    i0: float = 0.752
    R: float = 0.0
    m_conc: float = 0.218
    n_conc: float = 0.229
    I_max: float = 12.2          # A, biên số liệu Fig. 6
    P_aux: float = 10.0          # W mỗi stack, 🔵 10–30
    k_purge: float = 0.0         # 🔵 0–0,056
    gamma_alt: float = 1.0       # 🔵 1–1,8, [14]
    k_amb: float = 1.0           # 🔵 0,95–1,05, [13]
    LHV_H2: float = 120000.0     # J/g (nhiệt trị thấp H₂ chuẩn = 120 MJ/kg)


@dataclass(frozen=True)
class Battery:
    """§5.2. LiPo 6S1P 32 Ah."""
    n_series: int = 6
    Q0: float = 32.0             # Ah, 🟢 Q25 §2.6
    SOC0: float = 1.0            # 🟢 Q25 Table 5
    R0: float = 0.015            # Ω ở 25 °C, 🔵 0,010–0,023
    SOC_min: float = 0.30        # 🔵 0,30–0,40
    SOC_max: float = 0.90        # 🟢 G23
    eta_charge: float = 0.95     # 🟢 Q25 Eq. 6
    T_cell: float = 298.15       # K, dùng khi BatThermal.on = False


@dataclass(frozen=True)
class BatThermal:
    """§5.3. Mô hình nhiệt một khối của pack pin và R(T)."""
    on: bool = True
    m: float = 3.42              # kg
    A: float = 0.0955            # m²
    cp: float = 1100.0           # J/(kg·K), 🔵 912–1168
    h: float = 8.0               # W/(m²·K), 🔵 8–18
    dUdT: float = 0.0            # V/K mỗi cell, 🔵 −1,0e-3…+0,3e-3
    E_ct: float = 65470.0        # J/mol
    E_s: float = 6000.0          # J/mol, 🔵 5000–8000
    f_ct: float = 0.36           # 🔵 0,25–0,80
    T_ref: float = 298.15        # K
    dT0: float = 0.0             # K


@dataclass(frozen=True)
class FCAging:
    """§6.1. Đếm điều kiện vận hành PEMFC, hệ số trên mỗi cell."""
    v_ss: float = 13.79          # µV/chu kỳ, 🔵 0,164–13,79, [8] Table 1, [9] Fig. 12
    v_low: float = 8.662         # µV/h, 🟢 [8] Table 1
    v_mid: float = 3.5           # µV/h, 🔵 1–6, [De24] Table 3.1
    v_high: float = 10.00        # µV/h, 🟢 [8] Table 1
    v_chg: float = 0.4185        # µV/chu kỳ idle↔định mức, 🟢 [8] Table 1
    chg_mode: str = "tuong_doi"  # 🔵 "tuong_doi" hoặc "kW"
    v_chg_kW: float = 0.04185    # µV/kW mỗi cell, 🟢 [Hu20] Table II
    low_frac: float = 0.2        # 🟢 [Hu20] Table II
    high_frac: float = 0.8       # 🟢 [Hu20] Table II
    k_env: float = 1.0           # 🔵 1,0–1,72, [9] §3.2, [8] Eq. 5
    dV_EoL: float = 59.5e3       # µV/cell (~10% sụt áp), 🟡 [9] §3.2, [8] Table 2, [15] Table 5
    # ⚪ Tỉ phần điện trở nội tăng thêm theo lão hoá FC (0 = giữ đúng công thức sụt áp thuần [8])
    k_R_aging: float = 0.0       # Ω/V sụt áp trên mỗi stack


@dataclass(frozen=True)
class BatAging:
    """§6.2. Cordoba-Arenas 2015 [CA15]."""
    Ea_S: float = 22406.0        # J/mol, 🟢 [CA15] Eq. 10–12
    z_S: float = 0.48            # 🟢 [CA15]
    Ea_R: float = 51800.0        # J/mol, 🟢 [CA15] Eq. 20–23
    Q_cell_ref: float = 15.0     # Ah, 🟢 [CA15]
    S_EoL: float = 20.0          # %, 🟢 Q25, [15]
    R_EoL: float = 100.0         # %, ⚪ chưa có ngưỡng số trong kho ([R26]/[Bi23] mới nêu cơ chế giới hạn theo R)
    Ratio: float = -1.0          # 🔵 0–1; <0 = tự tính theo nhiệm vụ ([CA15] Table 1)
    clamp_soc_hi: float = 0.45   # 🟢 [CA15] Table 1 (miền hợp lệ SOC_min 25–45%)


@dataclass(frozen=True)
class SuperCap:
    """Siêu tụ EDLC (⚪ giá trị tạm; cần đọc datasheet/bài báo toàn văn để thay thế và gắn nhãn)."""
    n_series: int = 10           # ⚪ chưa có nguồn trong tong_quan_tai_lieu / ghi_chu_doc_toan_van
    C0: float = 65.0             # F, ⚪ chưa có nguồn
    R0: float = 0.008            # Ω, ⚪ chưa có nguồn
    V_cell_max: float = 2.70     # V/cell, ⚪ chưa có nguồn
    V_cell_min: float = 1.35     # V/cell, ⚪ chưa có nguồn
    SOC0: float = 0.80           # ⚪ giả định kịch bản
    I_max: float = 150.0         # A, ⚪ chưa có nguồn
    eta_dc: float = 0.96         # ⚪ chưa có nguồn (P23 mới nêu DC/DC 500 W, chưa ghi hiệu suất)
    R_leak: float = 5000.0       # Ω, ⚪ chưa có nguồn
    T_cell: float = 298.15       # K, 🟢 nhiệt độ tham chiếu chuẩn 25 °C

    @property
    def V_max(self):
        return self.n_series * self.V_cell_max

    @property
    def V_min(self):
        return self.n_series * self.V_cell_min


@dataclass(frozen=True)
class SCThermal:
    """Mô hình nhiệt một khối cho siêu tụ và R_sc(T) (⚪ toàn bộ chưa có nguồn trong kho tài liệu)."""
    on: bool = True
    m: float = 1.6               # kg, ⚪
    A: float = 0.060             # m², ⚪
    cp: float = 1000.0           # J/(kg·K), ⚪
    h: float = 10.0              # W/(m²·K), ⚪
    Ea_R: float = 18000.0        # J/mol, ⚪
    T_ref: float = 298.15        # K
    dT0: float = 0.0             # K


@dataclass(frozen=True)
class SCAging:
    """Lão hoá siêu tụ theo Eyring-Arrhenius (⚪ toàn bộ hệ số chưa có nguồn trong kho tài liệu)."""
    Ea_deg: float = 50000.0      # J/mol, ⚪
    beta_V: float = 6.93         # 1/V, ⚪
    V_cell_ref: float = 2.50     # V/cell, ⚪
    T_ref: float = 298.15        # K
    I_ref: float = 30.0          # A, ⚪
    c_cyc: float = 0.5           # ⚪
    k_C: float = 0.0045          # %/h^z_C, ⚪
    z_C: float = 0.5             # ⚪
    k_R: float = 0.0020          # %/h, ⚪
    C_EoL: float = 20.0          # %, ⚪
    R_EoL: float = 100.0         # %, ⚪


@dataclass(frozen=True)
class Params:
    plat: Platform = field(default_factory=Platform)
    aero: Aero = field(default_factory=Aero)
    fc: FuelCell = field(default_factory=FuelCell)
    bat: Battery = field(default_factory=Battery)
    fca: FCAging = field(default_factory=FCAging)
    bata: BatAging = field(default_factory=BatAging)
    batt: BatThermal = field(default_factory=BatThermal)
    sc: SuperCap = field(default_factory=SuperCap)
    sct: SCThermal = field(default_factory=SCThermal)
    sca: SCAging = field(default_factory=SCAging)

    def with_(self, **kw):
        """Đổi tham số theo dạng 'nhom.ten', ví dụ p.with_(**{'aero.e': 0.6})."""
        groups = {}
        for k, v in kw.items():
            g, n = k.split(".")
            groups.setdefault(g, {})[n] = v
        return replace(self, **{g: replace(getattr(self, g), **d) for g, d in groups.items()})


# Khoảng siêu tham số 🔵 cho phân tích độ nhạy (mo_hinh.md §8.4).
HYPER = {
    "aero.e": (0.60, 0.77, "lin"),
    "aero.eta_cr": (0.60, 0.70, "lin"),
    "aero.P_avionics": (15.0, 45.0, "lin"),
    "fc.P_aux": (10.0, 30.0, "lin"),
    "fc.k_purge": (0.0, 0.056, "lin"),
    "fc.gamma_alt": (1.0, 1.8, "lin"),
    "fc.k_amb": (0.95, 1.05, "lin"),
    "bat.R0": (0.010, 0.023, "lin"),
    "bat.SOC_min": (0.30, 0.40, "lin"),
    "fca.v_ss": (0.164, 13.79, "log"),
    "fca.v_mid": (1.0, 6.0, "lin"),
    "fca.chg_mode": ("kW", "tuong_doi", "cat"),
    "fca.k_env": (1.0, 1.72, "lin"),
    "bata.Ratio": (0.0, 1.0, "lin"),
    "batt.cp": (912.0, 1168.0, "lin"),
    "batt.h": (8.0, 18.0, "lin"),
    "batt.dUdT": (-1.0e-3, 0.3e-3, "lin"),
    "batt.E_s": (5000.0, 8000.0, "lin"),
    "batt.f_ct": (0.25, 0.80, "lin"),
    # ⚪ Chưa mở rộng HYPER cho sc.* vì chưa có nguồn khoảng giá trị trong tong_quan_tai_lieu / ghi_chu_doc_toan_van
}
