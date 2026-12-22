"""Toàn bộ tham số mô hình, theo mo_hinh.md v0.15.

Mỗi tham số ghi nhãn và nguồn giống trong mo_hinh.md:
  🟢 lấy trực tiếp từ bài đã đọc toàn văn
  🟡 suy ra từ số liệu có nguồn
  🔵 siêu tham số: giá trị danh nghĩa + khoảng (HYPER) để phân tích độ nhạy
Không thêm tham số mới vào đây nếu chưa ghi lý do và nguồn vào mo_hinh.md (HUONG_DAN.md §1).
"""
from dataclasses import dataclass, field, replace

G0 = 9.80665          # m/s², [US76]
R_GAS = 8.314462618   # J/(mol·K)
F_FARADAY = 96485.332  # C/mol
M_H2 = 2.01588        # g/mol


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
    m_extra: float = 0.0        # kg, khối lượng thêm so với Q25 (siêu tụ, DC/DC); m vẫn là khối lượng dùng để hiệu chỉnh C_D0, P_hover

    @property
    def AR(self):               # 🟡 12,25
        return self.b ** 2 / self.S

    @property
    def W(self):
        return self.m * G0

    @property
    def m_tot(self):
        return self.m + self.m_extra

    @property
    def W_tot(self):
        return self.m_tot * G0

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
    e: float = 0.70             # 🔵 0,60–0,77, [NS12]
    eta_cr: float = 0.60        # 🔵 0,60–0,70, η_prop·η_motor·η_ESC, [We24], [Da20], [R16], [MP24]
    P_cruise_ref: float = 690.0  # W, công suất đẩy hành trình đọc từ Q25 Fig. 5 (🟡), dùng để suy ra C_D0
    P_hover: float = 2850.0     # W, 🟡 Q25 Fig. 5
    T_transition: float = 60.0  # s, 🟢 Q25 §2.4
    P_avionics: float = 25.0    # W, 🔵 15–45, [Da18] + datasheet Jetson Orin NX
    P_payload: float = 0.0      # W, tham số kịch bản 1–3 W, [Da18]


@dataclass(frozen=True)
class FuelCell:
    """§5.1. PEMFC 3 × 300 W, open-cathode."""
    n_stack: int = 3            # 🟢 Q25 §2.5
    P_rated: float = 300.0      # W mỗi stack, 🟢 Q25 §2.5
    n_cell: int = 40            # 🟢 Q25 Eq. 3
    eta_dc: float = 0.97        # 🟡 Q25 §2.7 (873/900)
    H2_mass: float = 104.0      # g, 🟢 Q25 Table 5
    # Đường phân cực fit trên Q25 Fig. 6 (🟡, scripts/fit_phan_cuc.py), dạng [Do24] Eq. 25 sửa ln(1+I/i0)
    E0: float = 34.345
    A: float = 2.479
    i0: float = 0.752
    R: float = 0.0
    m_conc: float = 0.218
    n_conc: float = 0.229
    I_max: float = 12.2         # A, biên số liệu Fig. 6
    P_aux: float = 10.0         # W mỗi stack, 🔵 10–30, Q25 §2.5; [Om21]; [Do24]
    k_purge: float = 0.0        # 🔵 0–0,056, Q25; [DBF26] Table 6
    gamma_alt: float = 1.0      # 🔵 1–1,8, [13] Pratt 2007
    k_amb: float = 1.0          # 🔵 0,95–1,05, [12] Mus 2025


@dataclass(frozen=True)
class Battery:
    """§5.2. LiPo 6S1P 32 Ah."""
    n_series: int = 6
    Q0: float = 32.0            # Ah, 🟢 Q25 §2.6
    SOC0: float = 1.0           # 🟢 Q25 Table 5
    R0: float = 0.015           # Ω, 🔵 0,010–0,023, [DN23], [Ho24]
    SOC_min: float = 0.30       # 🔵 0,30–0,40, [Ku18], G23
    SOC_max: float = 0.90       # 🟢 G23 (khi sạc từ FC trong lúc bay)
    eta_charge: float = 0.95    # 🟢 Q25 Eq. 6
    T_cell: float = 298.15      # K, 🟢 giả thiết 25 °C của Q25; chỉ dùng khi BatThermal.on = False


@dataclass(frozen=True)
class BatThermal:
    """§5.3. Mô hình nhiệt một khối của pack và R(T)."""
    on: bool = True             # False = đẳng nhiệt T_cell như v0.3 (dùng để tái tạo Q25)
    m: float = 3.42             # kg, 🟢 [Tat]
    A: float = 0.0955           # m², 🟡 bề mặt hộp 218×121×63 mm, [Tat]
    cp: float = 1100.0          # J/(kg·K), 🔵 912–1168, [St22]; đối chiếu [Ma99]
    h: float = 8.0              # W/(m²·K), 🔵 8–18 trong thân ([Al18], [Sp23]); 48 = kịch bản gió cưỡng bức
    dUdT: float = 0.0           # V/K mỗi cell, 🔵 −1,0e-3…+0,3e-3 ([Sp23] Fig. 4); 0 = bỏ nhiệt thuận nghịch
    E_ct: float = 65470.0       # J/mol, 🟢 [Tr14] Eq. 1
    E_s: float = 6000.0         # J/mol, 🔵 5000–8000, 🟡 đọc [Tr14] Fig. 9
    f_ct: float = 0.36          # 🔵 0,25–0,8, tỉ phần R_ct trong R0 ở 25 °C (mo_hinh §5.3)
    T_ref: float = 298.15       # K, nhiệt độ tham chiếu của R0 và [Tr14]
    dT0: float = 0.0            # K, 🔵 tham số kịch bản: pack lúc cất cánh nóng hơn môi trường bao nhiêu


@dataclass(frozen=True)
class FCAging:
    """§6.1. Đếm điều kiện vận hành, hệ số trên mỗi cell."""
    v_ss: float = 13.79         # µV/chu kỳ, 🔵 0,164–13,79, [7] Table 1, [8] Fig. 12
    v_low: float = 8.662        # µV/h, 🟢 [7] Table 1
    v_mid: float = 3.5          # µV/h, 🔵 1–6, [De24] Table 3.1
    v_high: float = 10.00       # µV/h, 🟢 [7] Table 1
    v_chg: float = 0.4185       # µV/chu kỳ idle↔định mức, 🟢 [7] Table 1
    chg_mode: str = "tuong_doi"  # 🔵 dạng mô hình: "tuong_doi" (danh nghĩa) hoặc "kW" (đầu dưới, [14] Eq. 21)
    v_chg_kW: float = 0.04185   # µV/kW mỗi cell, 🟢 [Hu20] Table II (dùng khi chg_mode="kW")
    low_frac: float = 0.2       # 🟢 [Hu20] Table II
    high_frac: float = 0.8      # 🟢 [Hu20] Table II
    k_env: float = 1.0          # 🔵 1,0–1,72, [8] §3.2, [7] Eq. 5
    # Bổ sung từ số đo trên stack hở catốt (v0.8, mo_hinh §6.1). k_dung và v_ngay đi thành BỘ, xem FC_SETS
    k_dung: float = 0.46        # 🟡 hệ số cho phần khi chạy, để tổng khớp [Vi20] sau khi đã trừ phần cất giữ
    v_ngay: float = 96.0        # µV/cell mỗi ngày cất giữ, 🟡 [Pa21]: mất 62 W trong 2 năm ở 20 °C; [Zh14] độc lập cho 92 ở 3–5 A; 🔵 61–96
    # Phần già khi cất phụ thuộc dòng: [Zh14] Table 1 (µV/h của stack, 0–7 A), chia cho trung bình 3–5 A. () = trừ đều mọi dòng
    g_kho: tuple = (98, 126, 198, 198, 228, 296, 459, 871)      # 🟢 [Zh14], khi vừa lấy ra khỏi kho
    k_T: float = 0.075          # 1/K, 🟡 [Vi20] Table 2: ở 30 °C suy giảm nhanh gấp 1,75 lần ở 20 °C; không giảm khi dưới 20 °C
    dV_EoL: float = 59.5e3      # µV/cell, 🟡 10% điện áp cell tại 12,2 A (Q25 Fig. 6); [14] Table 5 dùng 60 mV


@dataclass(frozen=True)
class BatAging:
    """§6.2 (CA15) và §6.3 (LCO). model chọn mô hình dùng trong mô phỏng vòng đời."""
    model: str = "LCO"          # "LCO": khớp dữ liệu cell LCO dạng túi (§6.3); "CA15": Cordoba-Arenas 2015, cell NMC-LMO (§6.2)
    # --- LCO, khớp bằng scripts/khop_lao_hoa_pin.py (ket_qua/khop_lao_hoa_pin.txt) ---
    # Bốn hệ số cất giữ đi thành BỘ (CAL_SETS): đổi z_cal mà không đổi ba số kia là sai
    kc: float = 2.358           # % sau 100 ngày cất ở 25 °C, SOC 50%; 🟡 khớp [PLN]
    Ea_cal: float = 27800.0     # J/mol, 🟡 khớp [PLN] (25 và 50 °C)
    b_soc: float = 0.45         # 🟡 khớp [PLN]
    z_cal: float = 0.50         # 🔵 0,5 / 0,75 / 1,0: dữ liệu chỉ dài 8 tháng nên chưa phân biệt chắc chắn được
    k_cyc: tuple = (1.75, 2.18, 3.56, 6.45)      # % sau 100 chu kỳ đầy ở T_cyc; 🟡 khớp [DOE], không ép Arrhenius ([Di18])
    T_cyc: tuple = (10.0, 25.0, 45.0, 60.0)      # °C
    z_cyc: float = 0.63         # 🟡 khớp [DOE]
    n_dod: float = 2.0          # 🔵 1–3: phần chu kỳ ∝ DoD^n, 🟡 từ [PL] (§6.3)
    q_knee: float = 10.0        # %, 🔵 8–20: mức mất dung lượng bắt đầu sụt nhanh; [DOE], [Tor]
    m_knee: float = 8.0         # 🔵 4–17: sau điểm gãy nhanh gấp mấy lần; [DOE]
    r_Q: tuple = (1.1, 3.3, 5.2, 7.0)            # % tăng điện trở cho mỗi 1% mất dung lượng ở T_cyc; 🟡 khớp [DOE]
    # Kịch bản cất giữ giữa hai nhiệm vụ (chưa có số liệu thật của đội bay)
    ngay_moi_chuyen: float = 1.0  # 🔵 0,3–7 ngày từ nhiệm vụ này tới nhiệm vụ sau
    SOC_store: float = 0.5      # 🔵 0,5–1,0
    T_store: float = 25.0       # °C, 🔵 15–45
    # --- CA15 ---
    Ea_S: float = 22406.0       # J/mol, 🟢 [CA15] Eq. 10–12
    z_S: float = 0.48           # 🟢 [CA15]
    Ea_R: float = 51800.0       # J/mol, 🟢 [CA15] Eq. 20–23
    Q_cell_ref: float = 15.0    # Ah, cell pouch của [CA15]
    S_EoL: float = 20.0         # %, mất 20% dung lượng
    Ratio: float = -1.0         # 🔵 0–1; giá trị âm = tính từ nhiệm vụ (tỉ lệ thời gian SOC giảm ròng, §6.2)
    soc_min_lo: float = 0.25    # 🟢 [CA15] Table 1: miền SOC_min đã thử 25–45%
    soc_min_hi: float = 0.45    # 🟢 [CA15] Table 1; ngoài miền thì kẹp về biên (🟡 §6.2, không ngoại suy đa thức)


@dataclass(frozen=True)
class Supercap:
    """§5.4. Siêu tụ Maxwell BCAP0350 qua DC/DC. Mặc định tắt: Q25 không có siêu tụ. [DS] = datasheet Maxwell BC 1017105.4."""
    on: bool = False
    n_s: int = 10               # 🟡 2,52 V/cell ở bus 25,2 V
    n_p: int = 2                # 🔵 1–3, siêu tham số thiết kế; danh nghĩa 2 (mo_hinh §8.11)
    C_cell: float = 350.0       # F, 🟢 [DS]
    ESR_cell: float = 3.2e-3    # Ω, 🟢 [DS] (giá trị tối đa ban đầu)
    m_cell: float = 0.060       # kg, 🟢 [DS]
    I_max_cell: float = 170.0   # A, 🟢 [DS] dòng tối đa tuyệt đối
    R_ca: float = 10.9          # K/W, 🟢 [DS]
    C_th: float = 60.0          # J/K, 🟢 [DS]
    V_hold: float = 2.52        # V/cell, 🔵 điện áp giữ khi chờ và khi hành trình; tối đa 2,70 [DS]
    V_min_cell: float = 1.26    # V/cell, 🟡 xả tới một nửa V_hold (75% năng lượng)
    eta_dcdc: float = 0.90      # ⚪ giả thiết, chưa có nguồn cho bộ DC/DC cụ thể
    m_dcdc: float = 0.0         # kg, ⚪ chưa có nguồn; 0 = chưa tính
    P_chg: float = 50.0         # W phía bus, tham số điều khiển: công suất nạp lại từ FC
    C_lim: float = 4.0          # C (theo Q0), tham số điều khiển: siêu tụ đỡ phần dòng pin vượt mức này
    # Lão hoá, 🟢 [Kv15] Table III
    T_ref_life: float = 1470.0  # h ở 2,7 V, 65 °C
    theta_ref: float = 65.0     # °C
    theta0: float = 7.7         # K, 🔵 7,7–13,1; đo trên đúng BCAP0350: 7,9–13,1 ([Hahn])
    V_ref: float = 2.7          # V
    V0: float = 0.089           # V, 🔵 0,089–0,2 ([Kv15]; [Kr14]); đo trên đúng BCAP0350: 0,100–0,171 ([Hahn])
    K_low: float = 0.029
    k_rms: float = 68.0         # s/V, 🔵 0–68; chỉ fit trên cell 2600–3000 F
    tau_rms: float = 45.0       # s
    tau_loc: float = 0.0        # s, tham số điều khiển: > 0 thì khi hành trình siêu tụ gánh phần công suất đổi nhanh hơn tau_loc (§8.17)
    # Thời gian nằm đất giữa hai nhiệm vụ (kịch bản, chưa có số liệu): 0 = chỉ tính lão hoá khi bay
    t_ground_h: float = 0.0
    V_store: float = 2.52       # V/cell khi cất kho
    T_store: float = 25.0       # °C

    @property
    def mass(self):
        return self.n_s * self.n_p * self.m_cell + self.m_dcdc


@dataclass(frozen=True)
class Params:
    plat: Platform = field(default_factory=Platform)
    aero: Aero = field(default_factory=Aero)
    fc: FuelCell = field(default_factory=FuelCell)
    bat: Battery = field(default_factory=Battery)
    fca: FCAging = field(default_factory=FCAging)
    bata: BatAging = field(default_factory=BatAging)
    batt: BatThermal = field(default_factory=BatThermal)
    sc: Supercap = field(default_factory=Supercap)

    def with_(self, **kw):
        """Đổi tham số theo dạng 'nhom.ten', ví dụ p.with_(**{'aero.e': 0.6})."""
        groups = {}
        for k, v in kw.items():
            g, n = k.split(".")
            groups.setdefault(g, {})[n] = v
        return replace(self, **{g: replace(getattr(self, g), **d) for g, d in groups.items()})


# Ba bộ hệ số cất giữ khớp gần tốt như nhau (RMSE 0,57 / 0,61 / 0,68 %), ket_qua/khop_lao_hoa_pin.txt
CAL_SETS = {z: {"bata.z_cal": z, "bata.kc": k, "bata.Ea_cal": e, "bata.b_soc": b}
            for z, k, e, b in ((0.5, 2.358, 27800.0, 0.45), (0.75, 1.186, 40600.0, 0.81), (1.0, 0.627, 53600.0, 1.26))}


# Lão hoá FC: hai cách chia phần "khi chạy" và "cất giữ" đều khớp [Vi20]; "cu" là mô hình trước v0.8 (tái tạo kết quả đã lưu)
FC_SETS = {
    "co_cat_giu": {"fca.k_dung": 0.46, "fca.v_ngay": 96.0, "fca.k_T": 0.075},
    # [Zh14] Horizon H-300 cất 4,5 năm: 92 µV/cell/ngày ở 3–5 A khi mới lấy ra (khớp 96 của [Pa21]), còn 61 sau 6 tuần chạy phục hồi.
    # k_dung tính lại để tổng vẫn khớp [Vi20]: (67,1 − 0,365·61)/70
    "cat_giu_phuc_hoi": {"fca.k_dung": 0.64, "fca.v_ngay": 61.0, "fca.k_T": 0.075,
                         "fca.g_kho": (68, 48, 110, 123, 168, 193, 228, 419)},
    # chỉ để so sánh và để lập bảng: hai stack độc lập đều già khi cất
    "khong_cat_giu": {"fca.k_dung": 1.0, "fca.v_ngay": 0.0, "fca.k_T": 0.075},
    "cu": {"fca.k_dung": 1.0, "fca.v_ngay": 0.0, "fca.k_T": 0.0},
}
# Tắt máy không kiểm soát (không xả điện áp, không khí vào anode) ở stack hở catốt: 🔵 40–120 µV mỗi lần bật/tắt, đọc [Yo24] Fig. 1a
V_SS_KHONG_KIEM_SOAT = (40.0, 80.0, 120.0)


# Khoảng siêu tham số 🔵 cho phân tích độ nhạy (mo_hinh.md §8.4). "log" = quét thang logarit.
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
    "bata.n_dod": (1.0, 3.0, "lin"),
    "bata.q_knee": (8.0, 20.0, "lin"),
    "batt.cp": (912.0, 1168.0, "lin"),
    "batt.h": (8.0, 18.0, "lin"),
    "batt.dUdT": (-1.0e-3, 0.3e-3, "lin"),
    "batt.E_s": (5000.0, 8000.0, "lin"),
    "batt.f_ct": (0.25, 0.80, "lin"),
}
