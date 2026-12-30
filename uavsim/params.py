"""Toàn bộ tham số mô hình, theo mo_hinh.md v1.1.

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
    eta_cr: float = 0.60        # 🔵 0,60–0,70, η_prop·η_motor·η_ESC, [We24], [Da20], [R16], [MP25]
    P_cruise_ref: float = 690.0  # W, công suất đẩy hành trình đọc từ Q25 Fig. 5 (🟡), dùng để suy ra C_D0
    P_hover: float = 2850.0     # W, 🟡 Q25 Fig. 5
    T_transition: float = 60.0  # s, 🟢 Q25 §2.4
    # Công suất các pha thẳng đứng, theo bội số của P_hover (nên vẫn đổi theo khối lượng và mật độ không khí), v1.3.
    # "QH24": bảng 6.5 của luận văn [39, 2024]: cất cánh 80–90 A ở 47 V (tối đa 4230 W; Q25 Fig. 5 đọc được 4240 W), chuyển tiếp tối đa 5264 W, hạ cánh 65–75 A ở 46 V (trung bình 3036, tối đa 3450 W).
    # "Q25": P_hover·(T/W)^1,5 như trước v1.3 (cất cánh 3983 W, không có đỉnh chuyển tiếp, hạ cánh 2850 W); dùng để tái tạo Q25 và để so
    tai: str = "QH24"
    k_cat: float = 4230.0 / 2850.0    # 🟢 [38, 2025, Hình 5], [39, 2024, Bảng 6.5]
    k_tiep: float = 5264.0 / 2850.0   # 🟢 [39, 2024, Bảng 6.5]
    t_tiep: float = 5.0               # s, 🔵 0–10, ⚪ luận văn không ghi đỉnh kéo dài bao lâu
    k_ha: float = 3036.0 / 2850.0     # 🟢 trung bình khi hạ cánh, 66 A × 46 V, [39, 2024, Bảng 6.5]
    k_ha_dinh: float = 3450.0 / 2850.0  # 🟢 đỉnh khi hạ cánh, [39, 2024, Bảng 6.5]
    t_ha_dinh: float = 5.0            # s, 🔵 0–25, ⚪; đặt ở cuối lúc hạ, khi pin cạn nhất (thiên về an toàn)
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
    H2_giu: float = 0.03        # phần bình còn lại thì tắt FC có kiểm soát rồi bay nốt bằng pin, ⚪ giả thiết, cùng mức 97% của điều kiện cho bay; để stack không bị thiếu khí (thiếu khí làm hỏng stack nhanh, [Lu20]). 0 khi tái tạo Q25
    # Đường phân cực fit trên Q25 Fig. 6 (🟡, scripts/fit_phan_cuc.py), dạng [Do24] Eq. 25 sửa ln(1+I/i0)
    E0: float = 34.345
    A: float = 2.479
    i0: float = 0.752
    R: float = 0.0
    m_conc: float = 0.218
    n_conc: float = 0.229
    I_max: float = 12.2         # A, biên số liệu Fig. 6
    V_min: float = 24.0         # V mỗi stack, 🟢 [Pro300] §3.3: không kéo dưới 24 V hoặc quá 300 W; bộ điều khiển tự ngắt ở 22 V (§2.1). 🔵 22–24; 0 = bỏ giới hạn, như trước 29/12/2026
    P_aux: float = 10.0         # W mỗi stack, 🔵 10–30, Q25 §2.5; [Om21]; [Do24]
    k_purge: float = 0.0        # 🔵 0–0,056, Q25; [DBF26] §5, Fig. 19 (mô phỏng, chưa kiểm chứng đủ)
    gamma_alt: float = 1.0      # 🔵 1–2, đầu trên 🟡 từ [13] Pratt 2007 (0,8 V đo được / 0,4 V động học thuần)
    k_amb: float = 1.0          # 🔵 0,97–1,02 so với 25 °C, RH 50%; 🟡 [12] Table 3–4, Fig. 6a (244–257 W ở 9 A)


@dataclass(frozen=True)
class Battery:
    """§5.2. LiPo 6S1P 32 Ah."""
    n_series: int = 6
    Q0: float = 32.0            # Ah, 🟢 Q25 §2.6
    SOC0: float = 1.0           # 🟢 Q25 Table 5
    # Ω của cả pack mới ở 25 °C, SOC 50%, dòng nhỏ, gần ổn định (dòng kéo dài cỡ lúc hạ cánh, 30 s trở lên). Danh nghĩa 12 = 10,7 của sáu cell + 1,3 của dây và đầu nối.
    # Cell: [Me25] LiHV cùng loại, xả liên tục 1C ở SOC 30–40%, 28–30 °C được 9,3 mΩ cho sáu cell 32 Ah; quy về 25 °C, SOC 50% bằng công thức §5.3 thành 10,7. 🔵 9–26 cho sáu cell:
    # 26 = cell LiPo 22 Ah của [Tor] (6,4 mΩ mỗi cell, xung 9 s). Đo cả pack, quy về 6S 32 Ah: 10 ([DN23]), 12–14 ([Ho24])
    R0: float = 0.012
    ocv: str = "LiHV"           # "LiHV": đo trên cell LiHV 4,35 V [Me25] (v1.0); "CR06": đường LiPo tối đa 4,10 V, chỉ để tái tạo Q25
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
    E_ct: float = 65470.0       # J/mol, 🟢 [Tr14] Eq. 1; 🔵 50000–70000: [Wg13] tác giả ghi 50–60, tự khớp 56–70 trên cell 40 Ah mới và già
    E_s: float = 9700.0         # J/mol, 🔵 5000–15000: 9,7 đọc từ [Tr14] Fig. 9 trong đoạn −13…25 °C (đoạn 25…55 °C chỉ 5,0); [Wg13] 5 (mới), 9 và 15 (đã già)
    f_day: float = 0.11         # phần dây, mối hàn, đầu nối trong R0 của pack mới: 1,3 / 12 mΩ, 🔵 0,5–3 mΩ; không già, không đổi theo nhiệt độ. 🟡 tính tay: hai dây đồng 8 AWG (2,1 mΩ/m) dài 0,25 m là 1,05, cộng đầu nối và mối hàn
    f_ct: float = 0.50          # 🔵 0,37–0,79: tỉ phần chuyển điện tích trong điện trở của CELL ở 25 °C: [Wg13] 0,42 (mới), 0,55 (già); [DOE] 0,37; [Me25] 0,59; [Tr14] 0,79
    T_ref: float = 298.15       # K, nhiệt độ tham chiếu của R0 và [Tr14]
    bv: bool = True             # phần chuyển điện tích theo Butler–Volmer (v1.0); False = tỉ lệ thuận với dòng như trước, chỉ đúng khi dòng nhỏ
    n_bv: float = 4.0           # 🔵 3–5,5: số bậc 2RT/F, khớp số đo (ket_qua/khop_dien_ap_pin.txt): [Wg13] 4,5 (cell mới), 5,2 (cell già), 0–25 °C, tới 4,25C; [DOE] khoảng 3
    k_soc: float = 0.18         # 🔵 0,10–0,27: R_ct tăng thêm bao nhiêu khi SOC đi từ 50% xuống 30%, 🟡 tính từ [Wg13] Fig. 8, 9, 11. Dưới 30% tăng theo bình phương: ở 20% và 10% cho +40% và +72%, số đo trung bình +41% và +75%. Từ 50 tới 70% không đổi
    k_cao: float = 0.38         # 🔵 0–0,86: R_ct tăng thêm bao nhiêu khi SOC đi từ 70% lên 100% (theo bình phương), 🟡 cùng nguồn: trung bình ba cell +16% ở 90%, +38% ở 100%; cell mới gần 0, cell già lúc lạnh tới 0,86
    f_cham: float = 0.0         # phần sụt áp của cell hình thành chậm (phân cực nồng độ), 🔵 0–0,5; 0 = có ngay toàn bộ, thiên về an toàn cho đỉnh ngắn. Chỉ bật cho pin "thật" ở nc3 phần 6–7
    tau_cham: float = 20.0      # s, 🔵 10–40, hằng số thời gian của phần chậm. Với hai khoảng này điện trở ở giây 10 bằng 0,78–1 lần ở giây 30; đo trên cell LiHV [Me25]: 0,73 / 0,75 / 0,86 / 0,93 ở 1 / 2 / 5 / 9C (khop_dien_ap_pin.txt mục C)
    dT0: float = 0.0            # K, 🔵 tham số kịch bản: pack lúc cất cánh nóng hơn môi trường bao nhiêu
    dT_quanh: float = 0.0       # K, 🔵 tham số kịch bản 0–30: không khí quanh pin ấm hơn ngoài trời khi fuel cell chạy (dẫn khí thải của stack qua khoang pin, §8.6)


@dataclass(frozen=True)
class FCAging:
    """§6.1. Đếm điều kiện vận hành, hệ số trên mỗi cell."""
    v_ss: float = 13.79         # µV/chu kỳ, 🔵 0,164–13,79, [7] Table 1, [8] Fig. 12
    v_low: float = 8.662        # µV/h, 🟢 [7] Table 1
    v_mid: float = 3.5          # µV/h, 🔵 1–6, ⚪ giả thiết của đề tài; đối chiếu [Vi20], [HNEI10] (mo_hinh §6.1)
    v_high: float = 10.00       # µV/h, 🟢 [7] Table 1
    v_chg: float = 0.4185       # µV/chu kỳ idle↔định mức, 🟢 [7] Table 1. 🔵 stack hở catốt, tải kiểu drone: khoảng 1,4–3 ([Yo24]); chu kỳ chậm 2,4 h: khoảng 46 (tự tính từ ba cell tốt của [Ph19]), 116–164 nếu tính cả năm cell; mo_hinh §6.1. Mọi mục đều được nhân k_dung, nên muốn thử số đo trực tiếp thì phải chia nó cho k_dung trước
    chg_mode: str = "tuong_doi"  # 🔵 dạng mô hình: "tuong_doi" (danh nghĩa) hoặc "kW" (đầu dưới, [14] Eq. 21)
    v_chg_kW: float = 0.04185   # µV/kW mỗi cell, 🟢 [Hu20] Table II (dùng khi chg_mode="kW")
    low_frac: float = 0.2       # 🟢 [Hu20] Table II (bài tính theo công suất định mức)
    high_frac: float = 0.8      # 🟢 [Hu20] Table II (như trên)
    vung: str = "P_max"         # mốc của hai ngưỡng trên: "P_max" = công suất lớn nhất hiện tại của stack (v1.0, lựa chọn của đề tài; [Sh25] dùng công suất lớn nhất của hệ); "P_dm" = 300 W cố định như trước
    be_rong: float = 0.0        # 🔵 0–0,15: nửa bề rộng vùng chuyển dần từ tốc độ già "tải trung bình" sang "tải cao"; 0 = nhảy bậc như [Hu20]
    m_chg: float = 1.0          # 🔵 1–2: hại của một lần đổi tải ∝ (biên độ / P định mức)^m; [7], [8] chỉ thử biên độ đầy đủ
    v_ss_tho: float = 0.0       # µV mỗi lần tắt không kiểm soát, cộng thẳng, không nhân k_dung; 82–123 theo [Yo24] (V_SS_KHONG_KIEM_SOAT)
    k_env: float = 1.0          # 🔵 1,0–1,72, [8] §3.2, [7] Eq. 5
    # Bổ sung từ số đo trên stack hở catốt (v0.8, mo_hinh §6.1). k_dung và v_ngay đi thành BỘ, xem FC_SETS
    k_dung: float = 0.52        # 🟡 hệ số cho phần khi chạy, để tổng khớp [Vi20] sau khi đã trừ phần cất giữ và tính 1000 h ở 30 °C
    v_ngay: float = 61.0        # µV/cell mỗi ngày cất giữ ở tải trung bình (3/7–5/7 I_max), 🟡 [Zh14] sau phục hồi 61; [Pa21] 61–66 khi so cùng mức tải
    # Phần già khi cất phụ thuộc dòng: [Zh14] Table 1 (µV/h của stack, 0–7 A), chia cho trung bình 3–5 A. () = trừ đều mọi dòng
    g_kho: tuple = (68, 48, 110, 123, 168, 193, 228, 419)       # 🟢 [Zh14] Table 1, sau khi chạy phục hồi (trạng thái của stack được dùng đều)
    k_T: float = 0.12           # 1/K, 🟡 để TỔNG tốc độ già ở 30 °C gấp 1,75 lần ở 20 °C như [Vi20] Table 2; đi thành bộ với k_dung, v_ngay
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
    r_Q: tuple = (1.1, 3.3, 5.2, 7.0)            # % tăng điện trở cho mỗi 1% mất dung lượng ở T_cyc; 🟡 khớp [DOE], cận dưới
    # 🔵 1–7: nhân r_Q, áp cho phần cell. 1 = [DOE] (3,3 ở 25 °C, đo sau 120 s, cận dưới); 2,8 = cell LiPo LCO 22 Ah [Tor] (trung vị 9,2; tứ phân vị 7,8–11,5; khop_lao_hoa_pin.txt mục E), danh nghĩa vì cùng loại và cùng cỡ pin;
    # 4 và 7 = cell NMC 40 Ah đã già của [Wg13] (13 và 23)
    he_so_r: float = 2.8
    gay_o: str = "tong"         # điểm gãy áp cho "tong" (cất + sạc xả) hoặc "chu_ky" (chỉ phần sạc xả); số đo chỉ có điểm gãy khi sạc xả
    # Kịch bản cất giữ giữa hai nhiệm vụ (chưa có số liệu thật của đội bay)
    ngay_moi_chuyen: float = 1.0  # 🔵 0,3–7 ngày từ nhiệm vụ này tới nhiệm vụ sau
    SOC_store: float = -1.0     # mức sạc khi cất; âm = cất nguyên trạng sau hạ cánh, sạc đầy ngay trước chuyến sau (v1.0)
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
    n_p: int = 2                # 🔵 1–4, siêu tham số thiết kế; danh nghĩa 2 (mo_hinh §5.4, §8.6)
    C_cell: float = 350.0       # F, 🟢 [DS]
    ESR_cell: float = 3.2e-3    # Ω, 🟢 [DS] (giá trị tối đa ban đầu)
    m_cell: float = 0.065       # kg, 🟢 BCAP0350 P270 S18 [43, 2019]; bản E270 T11 trước đây ghi 0,060
    I_max_cell: float = 170.0   # A, 🟢 [DS] dòng tối đa tuyệt đối
    R_ca: float = 10.9          # K/W, 🟢 [DS]
    C_th: float = 60.0          # J/K, 🟢 [DS]
    V_hold: float = 2.52        # V/cell, 🔵 điện áp giữ khi chờ và khi hành trình; tối đa 2,70 [DS]
    V_min_cell: float = 1.26    # V/cell, 🟡 xả tới một nửa V_hold (75% năng lượng)
    eta_dcdc: float = 0.95      # 🔵 0,90–0,985; hãng ghi trên 97% [42, 2026], lấy thấp hơn vì tải thay đổi
    m_dcdc: float = 0.325       # kg, 🟢 BrightLoop BB SP, hai chiều [42, 2026]; trước v1.3 lấy 0,52 của [Vic]
    P_dc_max: float = 1700.0    # W phía bus, 🟢 [42, 2026]
    I_dc_max: float = 90.0      # A phía siêu tụ, 🟢 [42, 2026]
    P_chg: float = 50.0         # W phía bus, tham số điều khiển: công suất nạp lại từ FC
    C_lim: float = 4.0          # C (theo Q0), tham số điều khiển: siêu tụ đỡ phần dòng pin vượt mức này
    C_lim_ha: float = None      # C, như C_lim nhưng cho lúc hạ cánh; None: dùng C_lim cho cả chuyến
    # Lão hoá, 🟢 [Kv15] Table II (cất giữ) và Table III (k_rms, tau_rms)
    T_ref_life: float = 1470.0  # h ở 2,7 V, 65 °C
    theta_ref: float = 65.0     # °C
    theta0: float = 7.7         # K, 🔵 7,7–13,1; đo trên đúng BCAP0350: 7,9–13,1 ([Hahn])
    V_ref: float = 2.7          # V
    V0: float = 0.089           # V, 🔵 0,089–0,2 ([Kv15]; [Kr14]); đo trên đúng BCAP0350: 0,100–0,171 ([Hahn])
    K_low: float = 0.029
    k_rms: float = 68.0         # s/V, 🔵 0–68; chỉ fit trên cell 2600–3000 F
    tau_rms: float = 45.0       # s
    tau_loc: float = 0.0        # s, tham số điều khiển: > 0 thì khi hành trình siêu tụ gánh phần công suất đổi nhanh hơn tau_loc (cách dùng này đã thử và không lợi, xem _rac)
    # Giờ nằm đất giữa hai nhiệm vụ; âm = lấy theo bata.ngay_moi_chuyen như pin và FC (v1.0; trước đó mặc định 0 nên siêu tụ gần như không già)
    t_ground_h: float = -1.0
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


# Bốn bộ hệ số lão hoá FC (v1.0, cách tính ở mo_hinh §6.1, kiểm trong scripts/kiem_lao_hoa_fc_sieu_tu.py).
# chuan, vua_ra_kho, khong_cat_giu cho [Vi20] 63–67 mV (đo 67 mV sau 5165 h, 1000 h ở 30 °C) và tốc độ ở 30 °C gấp 1,75 lần ở 20 °C.
# chay_gia_nhanh chỉ khớp 67 mV nếu bỏ phần cất trong lúc [Vi20] chạy; mô phỏng vẫn cộng phần cất nên bộ này cho 87 mV: đầu bi quan.
_G_MOI = (98, 126, 198, 198, 228, 296, 459, 871)      # [Zh14] Table 1, µV/h của cả stack ở 0–7 A, vừa lấy ra khỏi kho
_G_HOI = (68, 48, 110, 123, 168, 193, 228, 419)       # như trên, sau 6 tuần chạy phục hồi
FC_SETS = {
    # Danh nghĩa: hai stack độc lập khớp nhau khi so cùng mức tải và cùng trạng thái đã chạy phục hồi ([Zh14] 61, [Pa21] 61–66)
    "chuan": {"fca.k_dung": 0.52, "fca.v_ngay": 61.0, "fca.k_T": 0.12, "fca.g_kho": _G_HOI},
    # Đầu bi quan: stack vừa lấy ra khỏi kho, chưa chạy phục hồi. Chỉ một stack đo ([Zh14])
    "vua_ra_kho": {"fca.k_dung": 0.36, "fca.v_ngay": 92.0, "fca.k_T": 0.18, "fca.g_kho": _G_MOI},
    # Giả thiết khác: khi đang được dùng đều ([Vi20] nghỉ 2 h một lần) thì chưa tính già do cất, nên phần khi chạy lớn hơn
    "chay_gia_nhanh": {"fca.k_dung": 0.84, "fca.v_ngay": 61.0, "fca.k_T": 0.075, "fca.g_kho": _G_HOI},
    # Chỉ để so sánh và lập bảng: trái với cả hai stack đã đo
    "khong_cat_giu": {"fca.k_dung": 0.84, "fca.v_ngay": 0.0, "fca.k_T": 0.075, "fca.g_kho": _G_HOI},
    # Như v0.3–v0.7 (Chen/Pei nguyên gốc), để tái tạo kết quả cũ
    "cu": {"fca.k_dung": 1.0, "fca.v_ngay": 0.0, "fca.k_T": 0.0, "fca.vung": "P_dm"},
}
# Cấu hình để tái tạo Q25 (dùng cùng Scenario(ha_canh="Q25")): pin đẳng nhiệt 25 °C, OCV LiPo, điện trở hằng, lão hoá như v0.3
Q25_SET = {"aero.tai": "Q25", "fc.H2_giu": 0.0, "fc.V_min": 0.0, "batt.on": False, "batt.bv": False, "bata.model": "CA15", "bat.ocv": "CR06", **FC_SETS["cu"]}
# Tắt máy không kiểm soát (không xả điện áp, không khí vào anode) ở stack hở catốt: 🔵 µV mỗi lần bật/tắt,
# tính từ [Yo24] Fig. 1: 82 và 123 (tải không đổi), 96 (tải đổi kiểu drone); xem ket_qua/kiem_lao_hoa_fc_sieu_tu.txt
V_SS_KHONG_KIEM_SOAT = (82.0, 100.0, 123.0)


# Khoảng của các siêu tham số 🔵, để tham khảo (chưa đầy đủ). Bộ hệ số thật sự quét ở mo_hinh.md §8.10 là bảng K trong scripts/nc7_do_nhay.py.
HYPER = {
    "aero.e": (0.60, 0.77, "lin"),
    "aero.eta_cr": (0.60, 0.70, "lin"),
    "aero.P_avionics": (15.0, 45.0, "lin"),
    "fc.P_aux": (10.0, 30.0, "lin"),
    "fc.k_purge": (0.0, 0.056, "lin"),
    "fc.gamma_alt": (1.0, 2.0, "lin"),
    "fc.k_amb": (0.97, 1.02, "lin"),
    "bat.R0": (0.009, 0.026, "lin"),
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
    "batt.E_s": (5000.0, 15000.0, "lin"),
    "batt.E_ct": (50000.0, 70000.0, "lin"),
    "batt.f_day": (0.04, 0.25, "lin"),
    "batt.f_ct": (0.37, 0.79, "lin"),
    "batt.n_bv": (3.0, 5.5, "lin"),
    "batt.k_soc": (0.10, 0.27, "lin"),
    "batt.k_cao": (0.0, 0.86, "lin"),
    "bata.he_so_r": (1.0, 7.0, "lin"),
}
