# Mô hình hệ thống: UAV cánh bằng VTOL lai PEMFC + pin (phiên bản 0.2)

*12/12/2026. v0.2 thay các mục 🔴 của v0.1 bằng giá trị có nguồn hoặc siêu tham số, theo [HUONG_DAN.md](HUONG_DAN.md).*

**Phạm vi:** động học bay 3-DOF chất điểm, hệ nguồn, lão hoá và môi trường.
**Nền tảng:** Mugin EV-350 theo Quintana 2025 (Q25).

**Nhãn** (định nghĩa đầy đủ trong [HUONG_DAN.md](HUONG_DAN.md)):

| Nhãn | Nghĩa |
|---|---|
| 🟢 | Lấy trực tiếp từ bài đã đọc toàn văn |
| 🟡 | Suy ra hoặc hiệu chỉnh từ số liệu có nguồn (có ghi cách tính) |
| 🔵 | Siêu tham số: khoảng giá trị có nguồn ở cả hai đầu, bắt buộc phân tích độ nhạy |
| ⚪ | Chưa xử lý, không được còn trong kết quả cuối |

Mã bài: xem [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md). Các nguồn mới của v0.2 nằm trong mục **E** của tệp đó, ví dụ [NS12] (Nita & Scholz 2012), [R16] (Russell 2016), [CA15] (Cordoba-Arenas 2015).

---

## 0. Sơ đồ tổng thể

```
Kịch bản nhiệm vụ ──► Động học bay 3-DOF (+ gió, khí quyển) ──► P_load(t)
                                                                   │
                                     EMS (sẽ thiết kế) ──► P_fc,ref(t)
                                                                   │
            PEMFC (3×300 W) ── DC/DC ──┐                           │
                                       ├── Bus DC ──► động cơ đẩy + VTOL + điện tử
            Pin LiPo 6S 32 Ah ─────────┘
                    │                          │
          Lão hoá pin: ΔQ, ΔR, SOH_bat   Lão hoá FC: ΔV, SOH_fc, RUL
                    └──── phản hồi về mô hình nguồn (dung lượng, điện trở, điện áp) ────┘
```

## 1. Nền tảng Mugin EV-350

| Tham số | Giá trị | Nguồn |
|---|---|---|
| MTOW m | 22 kg | 🟢 Q25 §2.3 |
| Khối lượng rỗng | 6,7 kg | 🟢 Q25 Table 1 |
| Diện tích cánh S / sải cánh b | 1 m² / 3,5 m | 🟢 Q25 Table 1 |
| AR = b²/S | 12,25 | 🟡 tính từ Table 1 |
| Vận tốc hành trình / tối đa / thất tốc | 21 / 30 / 15 m/s | 🟢 Q25 Table 1 |
| C_L,max = 2mg/(ρ₀V_stall²S) | 1,57 | 🟡 Q25 Table 1; giả thiết V_stall ứng với MTOW, mực nước biển. [aero] cũng tính ra giá trị này |
| Cấu hình đẩy | 4 rotor nâng 24″ (MS8014) + 1 pusher 21″ (AT7215) | 🟢 Q25 Table 1 |
| Diện tích đĩa rotor nâng A = 4·π(0,3048)² | 1,167 m² | 🟡 tính từ đường kính 24″ |
| Nhiệm vụ chuẩn | khởi động 0,75W/30 s → cất cánh 1,25W/10 s → hover 1,0W/10 s → chuyển tiếp 60 s → hành trình 3 h → hạ cánh 0,6W/20 s | 🟢 Q25 §2.4 |
| Độ cao hành trình | ⚪ Q25 không nêu. Đề xuất coi là **tham số kịch bản**: quét 100–1000 m AGL, vùng mô hình Dryden tầng thấp áp dụng được (§7) | ⚪ |

## 2. Động học bay 3-DOF

**Lựa chọn:** viết cân bằng lực theo **vận tốc tương đối với không khí** (V_a, γ_a, ψ), và cộng gió vào phương trình vị trí.
- **Lý do:** lực khí động phụ thuộc V_a, nên viết theo V_a thì công suất tính đúng khi có gió.
- **Nguồn:** 🟢 [BM] Beard & McLain Eq. (2.8), (9.8), (9.29). Đây là cách [BM] khuyến nghị cho mô hình chất điểm có gió.
- Phương trình lực lấy từ 🟢 G23 Eq. 1–2.

```
ẋ = V_a cosγ_a cosψ + w_n          ẏ = V_a cosγ_a sinψ + w_e          ḣ = V_a sinγ_a − w_d
V̇_a = (T cosα − D − m g sinγ_a) / m
γ̇_a = [(T sinα + L) cosφ − m g cosγ_a] / (m V_a)
ψ̇   = (T sinα + L) sinφ / (m V_a cosγ_a)
```

- Hạn chế: khi gió đổi theo thời gian hoặc không gian, cân bằng lực theo V_a còn thiếu số hạng đạo hàm của gió. Theo cách làm của [BM] §4.4, gió giật Dryden chỉ được đưa vào V_a và α trong lực khí động (🟢 MIL-F-8785C §3.7.5).
- **Giới hạn** (🟡 khung của G23 Table 3, thay giá trị vận tốc bằng của EV-350): V_a ∈ [15, 30] m/s; γ ∈ ±20°; φ ∈ ±45°; α ∈ [−5°, 16°].

**Chế độ dùng cho EMS: chuẩn tĩnh** (🟡).
- Với quỹ đạo tham chiếu (V_a, γ_a, ψ̇) cho trước, giải đại số ra (T, α, φ), rồi tính P_load.
- Lý do 1: Q25 dựng profile công suất theo đúng cách này, từ phương trình bay và dữ liệu motor–cánh quạt (§2.4).
- Lý do 2: theo [Ma18] §III.D, với mô hình chất điểm chỉ nên cập nhật gió giật ở tần số f ≤ 2V/(60c̄). Với c̄ = b/AR ≈ 0,29 m và V = 21 m/s, f ≈ 2,4 Hz. Thang thời gian của EMS là vài giây đến vài giờ, nên bỏ qua động học góc không làm sai P_load đáng kể.
- Muốn kiểm tra phản hồi gió thì tích phân đầy đủ hệ trên.

## 3. Lực khí động

```
L = ½ρV_a²S·C_L,   D = ½ρV_a²S·C_D                        (🟢 G23 Eq. 3)
C_D = C_D0 + K·C_L²,   K = 1/(π e AR)                       (🟢 dạng polar parabol: [We24] Eq. 4; [NS12])
```

Không có số liệu khí động công bố nào cho Mugin (đã tìm, xem [aero] trong tong_quan mục E). Vì vậy dùng **hai siêu tham số** cộng **một ràng buộc hiệu chỉnh**.

| Tham số | Danh nghĩa | Khoảng | Nguồn |
|---|---|---|---|
| e (hệ số Oswald) | 0,70 | 🔵 0,60–0,77 | **0,77**: [NS12] Eq. 39a (e_theo·k_e,F·k_e,D0, Table 3, d_F/b = 0,059). **0,60**: [NS12] Eq. 39b với C_D0 ≈ 0,04–0,05. **0,70** (danh nghĩa): công thức Raymer cho cánh thẳng, [NS12] Eq. 32 |
| η_tot,cr = η_prop·η_motor·η_ESC khi hành trình | 0,60 | 🔵 0,60–0,70 | **0,70**: [We24] §3.2 (VTOL drone CASCADE). **0,60**: η_prop ≈ 0,75 ([Da20], cánh quạt 13–16″ gần J thiết kế) × η_m+ESC ≈ 0,80–0,87 ([R16] Fig. 35; [MP24] §3.6). Danh nghĩa 0,60 vì cho C_D0 nằm trong khoảng kiểm chứng độc lập bên dưới |
| C_D0 | 0,049 | 🟡 suy ra từ (e, η_tot) | Ràng buộc: công suất hành trình Q25 ≈ 690 W ở 21 m/s, MTOW (đọc từ Q25 Fig. 5) |

**Cách suy ra C_D0** (🟡):
- C_L,cr = 0,799; D = η_tot·690/21; C_D0 = C_D − C_L²/(π e AR).

| | e = 0,60 | e = 0,70 | e = 0,77 |
|---|---|---|---|
| η_tot = 0,60 | 0,045 | **0,049** | 0,052 |
| η_tot = 0,65 | 0,051 | 0,055 | 0,058 |
| η_tot = 0,70 | 0,058 | 0,062 | 0,064 |

- **Kiểm chứng độc lập:** C_D0 ≈ 0,045–0,055.
  - [We24] Table 2: C_D0 = 0,050 đo trong hầm gió cho UAV cánh bằng 5,5 kg.
  - [Re22] Table 4.3: khung VTOL (boom + rotor dừng) cộng thêm ΔC_D ≈ 0,005–0,01 so với máy bay sạch.
  - Các ô có η_tot = 0,70 vượt khoảng này. Do đó η_tot gần 0,60–0,65 nhất quán hơn.
- Ở đúng điểm hành trình chuẩn, P_load luôn bằng 690 W bất kể (e, η). Hai siêu tham số chỉ ảnh hưởng khi bay **lệch điểm thiết kế** (đổi tốc độ, leo, vòng). Phân tích độ nhạy tập trung vào các pha đó.
- Q25 không nói 690 W đã gồm điện tử hay chưa. Nếu đã gồm khoảng 15–45 W (§4), C_D0 giảm khoảng 2–7%; mức này nằm trong khoảng độ nhạy.

## 4. Công suất yêu cầu

**Pha bay bằng (pusher):**
```
P_prop = T·V_a / η_tot,cr                       (🟡 G23 Eq. 9; bài in "×η" là lỗi đánh máy, phải là chia)
```
- Hiệu suất cánh quạt thay đổi theo hệ số tiến J ([BS11] Eq. 4–7; [Da20]). Ở v0.2 coi η_tot là hằng số.
- Lý do: không có bản đồ hiệu suất của cánh quạt 21″ đang dùng.
- Nếu cần, dạng η_ESC phụ thuộc điểm làm việc có trong [RN22] Table 1.

**Pha VTOL** (🟢 lý thuyết động lượng + figure of merit, [R16] mục hover):
```
P_VTOL = T^1.5 / (FM·η_m,ESC·√(2ρA))   ⇒   P_VTOL = P_hover·(T/W)^1.5·√(ρ₀/ρ),   P_hover = 2850 W
```
- P_hover lấy từ Q25 Fig. 5 (🟡).
- Kiểm tra (🟡): công suất lý tưởng W^1.5/√(2ρ₀A) = 1874 W, nên FM·η_m,ESC = 0,657.
  - Giá trị này khớp với FM ≈ 0,70–0,75 ([R16] Fig. 42, đo tới 0,72) nhân η_m+ESC ≈ 0,88–0,90 ([MP24] §3.6, motor U8 + cánh quạt 26″).
  - Như vậy dạng mũ 1,5 của v0.1 nay có cơ sở lý thuyết, không chỉ là fit thực nghiệm.
- Sai số khi tái tạo Q25 Fig. 5:

| Pha | T/W | Đọc từ Fig. 5 | Mô hình | Sai số |
|---|---|---|---|---|
| Khởi động | 0,75 | ≈ 1850 W | 1851 W | 0% |
| Cất cánh | 1,25 | ≈ 4240 W | 3983 W | −6% |
| Hạ cánh | 0,60 | ≈ 1380 W | 1324 W | −4% |

- **Chuyển tiếp** 60 s: công suất giảm dần từ khoảng 2850 W về khoảng 690 W theo hình dạng Q25 Fig. 5b (🟢).

**Phụ tải điện tử** (🔵):
- Q25 nêu kiến trúc gồm Jetson Orin NX và CUAV V5+ nhưng không cho công suất.

| Thành phần | Khoảng | Nguồn |
|---|---|---|
| Autopilot + thu thập dữ liệu | ≈ 5 W | 🟢 [Da18] Table 2, §III.A |
| Jetson Orin NX | 10–40 W tuỳ chế độ | 🟢 trang sản phẩm NVIDIA (datasheet) |
| **P_avionics** | **🔵 15–45 W**, danh nghĩa 25 W (Orin chế độ 15 W + autopilot 5 W + dự phòng 5 W) | tổng hai dòng trên |
| Payload (camera) | 1–3 W | 🟢 [Da18] Table 2 (camera Sony 0,73 W, FLIR 3,3 W). Coi là tham số kịch bản |

```
P_load = P_prop (hoặc P_VTOL) + P_avionics + P_payload
```

## 5. Hệ nguồn

**Cấu hình** (🟢 Q25 §2.1): kiến trúc active. FC đi qua DC/DC lập trình được; pin nối thẳng vào bus.
```
P_load = η_dc·P_fc,net + P_bat,     P_fc,net = V_st·I_st − P_aux,fc            (🟢 [Do24] Eq. 3)
```

### 5.1 PEMFC

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Số stack × công suất | 3 × 300 W | 🟢 Q25 §2.5 |
| η_dc | 0,97 (873/900) | 🟡 Q25 §2.7 |
| Số cell mỗi stack | 40 | 🟢 Q25 Eq. 3 |
| H₂ mang theo | 104 g | 🟢 Q25 Table 5 |
| P_aux,fc mỗi stack (quạt, van purge, bộ điều khiển) | 🔵 10–30 W, danh nghĩa 10 W | **10 W**: mức tối thiểu đo không tải, Q25 §2.5. **30 W**: tỉ lệ 10% công suất danh định theo H-500 (36,5–52 W trên 500 W, [Om21] §2.2; [Do24] §2). Áp tỉ lệ này cho stack 300 W là giả thiết, nên để ở dạng siêu tham số |
| H₂ tổn thất do purge / ngắn mạch | 🔵 0–5,6% | **0%**: Q25 không tính. **5,6%**: [DBF26] Table 6 (stack open-cathode 1 kW) |

**Đường phân cực một stack** (🟡):
- Dạng Larminie–Dicks theo 🟢 [Do24] Eq. 25. Ở đây thay ln(i) bằng ln(1 + i/i₀) để V(0) hữu hạn: dạng gốc phân kỳ khi i → 0, [fc] đã kiểm tra.
- Fit trên 12 điểm đọc từ Q25 Fig. 6 (25 °C, RH 50%, H₂ 0,7 bar):
```
V_st,0(I) = E0 − A·ln(1 + I/i0) − R·I − m·exp(n·I)
E0 = 34,345 V   A = 2,479 V   i0 = 0,752 A   R = 0 Ω   m = 0,218 V   n = 0,229 A⁻¹
```
- **RMSE 0,25 V** (≈ 0,9%), sai số lớn nhất 0,54 V tại 0,7 A. P_max trên [0; 12,2] A là 289 W.
- R chạm biên 0, vì số hạng mũ đã hấp thụ tổn thất ohm. Các tham số **chỉ là tham số fit đường cong**, không mang ý nghĩa vật lý riêng lẻ.
- Bộ tham số Aerostack 300 W ([Do24] Table 3, từ Verstraete 2014) cho RMSE 1,55 V trên cùng số liệu, nên không dùng.
- Script fit sẽ được đưa vào thư mục code khi bắt đầu viết mô phỏng.

**H₂ tiêu thụ** (🟢 Q25 Eq. 3; 🟡 đối chiếu Faraday):
```
ṁ_H2 = (1 + k_purge) · n_cell · I_st · M_H2/(2F),     M_H2/(2F) = 6,27·10⁻⁴ g/(A·min)
```
- Q25 viết ṁ = a·n_cell·P/v với a = 6,3·10⁻⁴; hai cách viết tương đương.
- Viết theo I tránh phải đọc P/v, vì Q25 không ghi rõ n_cell nằm ở tử số.

**Ảnh hưởng độ cao** (🟡 [At17] Fig. 12):
- Quy dòng điện về mực nước biển: I_eff = I·p₀/p_amb, rồi tra V_st,0(I_eff).
- Theo [At17], suy giảm theo độ cao chủ yếu do áp suất riêng phần O₂ giảm.
- Hạn chế: [At17] đo trên **một cell**, và quy luật này là suy luận từ hình, bài không fit thành công thức.
- Ở 1000 m, p₀/p = 1,13. Với EV-350 bay thấp, ảnh hưởng này nhỏ, nhưng vẫn giữ để nhất quán với khoảng trống nghiên cứu số 5.
- Công suất quạt tỉ lệ ρ/ρ₀ (🟢 [DBF26] Eq. 16).

### 5.2 Pin LiPo 6S1P

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Điện áp danh định / dung lượng / năng lượng | 22,8 V / 32 Ah / 729,6 Wh | 🟢 Q25 §2.6 |
| SOC ban đầu | 100% | 🟢 Q25 Table 5 |
| Cấu trúc mô hình | R-int: V_OC(SOC) phụ thuộc SOC, R hằng số | 🟢 G23 Eq. 6. [Sa25] (pack 6S 16 Ah, §3–4) xác nhận R chỉ thay đổi ≤ 9% quanh giá trị trung bình, và V_OC(SOC) là yếu tố quan trọng nhất |

```
SOC(t) = SOC₀ − ∫ η_bat·i_bat dτ / Q(t)                  (🟢 Q25 Eq. 6; η = 1 khi xả, 0,95 khi sạc)
V_bat = 6·v_OC(SOC) − R_pack·I_bat
```

- **v_OC(SOC) mỗi cell** (🟡 [CR06] Eq. 2, cell LiPo 850 mAh):
  ```
  v_OC = −1,031·e^(−35·SOC) + 3,685 + 0,2156·SOC − 0,1178·SOC² + 0,3201·SOC³
  ```
  - ⚪ Đường cong này cho tối đa 4,10 V/cell, tức 24,6 V cho 6S. Điện áp danh định 22,8 V (3,8 V/cell) của Q25 có thể là pin LiHV.
  - Cần datasheet của pack thật để fit lại theo phương pháp [TD09] Eq. 6–8. Trong lúc chờ, dùng hình dạng [CR06].
- **R_pack** (🔵 10–23 mΩ, danh nghĩa 15 mΩ):
  - **10 mΩ**: pack 4S 10 Ah đo được 20,7 mΩ ([DN23] Table 2), tức 5,2 mΩ/cell; quy về 32 Ah theo tỉ lệ 1/Q rồi nhân 6 cell.
  - **23 mΩ**: pack 6S2P khoảng 43 Ah có R0 = 17,3 mΩ ([Ho24] Table 8); quy về 32 Ah theo tỉ lệ 43/32.
  - Quy đổi theo 1/Q là giả thiết, nên để ở dạng siêu tham số.
  - Hình dạng R tăng mạnh khi SOC < 20% ([CR06] Eq. 3; [ZZL19] Fig. 5) nằm ngoài vùng vận hành SOC ≥ 30%, nên bỏ qua.
- **Giới hạn SOC_min** (🔵 0,30–0,40):
  - **0,30**: ngưỡng hạ cánh trong [Ku18].
  - **0,40**: G23 (§2.3).
  - SOC_max = 0,9 (🟢 G23) khi pin được sạc từ FC trong lúc bay.
- **Nhiệt độ pin:** cố định 25 °C (🟢 giả thiết của Q25). Hạn chế: ở nhiệt độ thấp R tăng, mới có bằng chứng định tính ([ZZL19]; [Ho24] §8.1).

## 6. Lão hoá

### 6.1 Lão hoá PEMFC: mô hình đếm điều kiện vận hành

```
ΔV_cell = v_ss·N_ss + v_low·t_low + v_chg·N_chg,eq + v_mid·t_mid + v_high·t_high
SOH_fc = 1 − ΔV_cell/ΔV_EoL
V_st(I) = V_st,0(I) − n_cell·ΔV_cell                       (phản hồi về mô hình nguồn)
```

**Chỗ lệch hệ số giữa Q25 và G23 đã giải quyết được.** Nguyên nhân là nhầm đơn vị và nguồn, không phải hai phép đo khác nhau ([fc] mục E):
- Chen 2015 ghi các tốc độ tính trên mỗi cell, cho **mỗi chu kỳ** hoặc **mỗi giờ**.
- Các giá trị 0,0441 µV/ΔkW (F16, xe 4,8 kW, nguồn gốc không giải thích: [De24] §3.3.3), 0,04185 µV/kW ([Hu20] Table II, bằng 0,4185/10 kW) và 1,79 µV/kW ([Sh25] Table III, không ghi nguồn) đều là cách quy đổi về theo kW. Chúng gắn với stack 5–100 kW và mâu thuẫn nhau.
- Giá trị 0,4815 µV/(kW/s) của G23 Table 1 không có trong nguồn mở nào khác. Có thể là đảo chữ số của 0,4185, nhưng đó chỉ là phỏng đoán, **không dùng**.

| Hệ số | Giá trị | Nguồn |
|---|---|---|
| v_ss (start-stop, không purge N₂) | 13,79 µV/chu kỳ | 🟢 Chen 2015 qua [De24] Table 3.1, [Sh25] Table III, [Al17] §2. Chọn giá trị không purge vì stack UAV không có purge N₂, và với stack open-cathode nhỏ start-stop không kiểm soát là nguyên nhân chính gây hỏng ([SG14]) |
| v_low (P < 0,2·P_max) | 8,662 µV/h | 🟢 [De24] Table 3.1; [Hu20] Table II. G23 ghi 8,622, là lỗi chép |
| v_high (P ≥ 0,8·P_max) | 10 µV/h | 🟢 [De24]; [Hu20]; [Sh25] |
| v_mid (0,2 ≤ P/P_max < 0,8) | 🔵 1–6 µV/h, danh nghĩa 3,5 | 🟢 [De24] Table 3.1 (tổng hợp de Bruijn 2008, Wu 2008). Giá trị 4,881 µV/h của Q25 nằm trong khoảng nhưng chưa kiểm chứng được |
| v_chg (chuyển tải) | 🔵 xem dưới | |
| Ngưỡng vùng công suất | 0,2 / 0,8 P_max | 🟢 [Hu20] Table II, [Sh25] Eq. 13–16: đi cùng các tốc độ của Chen. Ngưỡng P_max/3 của Q25 đi với hệ số 4,881 chưa kiểm chứng, nên không dùng |
| ΔV_EoL | 10% điện áp cell danh định ≈ 70 mV/cell | 🟢 [Wa19] Eq. 7, [Hu20], [Sh25]. 0,7 V/cell là điện áp cơ sở của Pei ([De24] §3.3). "ΔV = 0,7 V" trong Q25 nhiều khả năng là lỗi: đó là cả điện áp cell, 10% phải là 0,07 V |

**Chuyển tải, siêu tham số dạng mô hình** (🔵, quét cả hai đầu):
- Chen định nghĩa 0,419 µV cho **một chu kỳ idle → định mức → idle**, tức Σ|ΔP| = 2·P_rated ([De24] Table 3.1; [Al17] ghi 0,4185).
- **Đầu trên, quy đổi tương đối:** N_chg,eq = Σ|ΔP|/(2·P_rated), v_chg = 0,419 µV. Giả thiết: hư hại tỉ lệ với biên độ dao động tải tương đối.
- **Đầu dưới, quy đổi tuyệt đối:** v_chg = 0,04185 µV/kW × Σ|ΔP| ([Hu20] Table II). Với stack 300 W, giá trị này nhỏ hơn đầu trên khoảng 33 lần.
- Đây là hệ số **quan trọng nhất cho EMS**, vì EMS điều khiển trực tiếp độ dao động tải của FC. Kết luận của nghiên cứu phải được kiểm tra ở cả hai đầu.

### 6.2 Lão hoá pin

**Lựa chọn:** thay Wang 2011 (graphite–LFP) bằng **Cordoba-Arenas 2015** ([CA15]).
- Cùng dạng Arrhenius theo Ah, nhưng fit trên **cell pouch 15 Ah NMC-LMO/graphite**: hoá học oxit lớp, gần LiPo hơn LFP.
- Thử với xung xả 5C.
- Có kèm **luật tăng điện trở** (v0.1 chưa có).

```
S_loss[%] = a_C·exp(−22406/(R_g T))·Ah_n^0,48                         (🟢 [CA15] Eq. 10–12)
a_C = 137 + 420·Ratio^0,34 + 9610·(SOC_min − 0,25)³
R_inc[%] = a_R·exp(−51800/(R_g T))·Ah_n                               (🟢 [CA15] Eq. 20–23)
a_R = 3,2053e5 + 1,3674e9·(SOC_min − 0,25)^5,45 + 3,6342e3·exp[0,9179·(5 − CR_eq) + 1,8277·(SOC_min − 0,25)]
Q = Q₀(1 − S_loss/100),   R_pack = R₀(1 + R_inc/100),   SOH_bat = 1 − S_loss/20%
```

- **Ah_n = Ah_pack·15/32** (🟡): Ah ở đây là tổng throughput sạc + xả (∫|I|dt). Quy về cell 15 Ah theo cùng nguyên tắc Q25 Eq. 10 chuẩn hoá theo dung lượng cell.
- **SOC_min:** SOC thấp nhất của nhiệm vụ. Mô hình hợp lệ khi SOC ≥ 25% ([CA15] Table 1), khớp với giới hạn SOC_min ≥ 0,30 ở §5.2.
- **Ratio** (🔵 0–1, đúng miền của [CA15] Table 1):
  - Trong bài, Ratio là tỉ lệ thời gian xe chạy chế độ "charge-depleting".
  - Với UAV, ánh xạ sang tỉ lệ thời gian SOC giảm ròng. Cách ánh xạ này là lựa chọn của chúng ta, nên quét cả miền.
- **CR_eq:** C-rate sạc khi pin được FC sạc trong lúc bay; CR_eq = 0 nếu không sạc ([CA15] Eq. 23).
- **Hạn chế:** mô hình fit ở 30–45 °C; chạy ở 25 °C là **ngoại suy nhẹ**. Hoá học là NMC-LMO, không phải LCO.
- **Wang 2011** vẫn giữ, nhưng **chỉ để kiểm chứng**: dùng để tái tạo Q25 Fig. 17–18 (§8), vì Q25 và G23 dùng mô hình này. Chỗ lệch E_a (370,3 hay 307,3) chỉ cần giải quyết cho mục đích đó (bài 10).
- **Phương án thay thế để phân tích độ nhạy:** mô hình LCO-pouch của [Sx20] Ch. 3 Eq. 3.2. Mô hình NREL ([Sm17]) đầy đủ hơn (lịch + chu kỳ), nhưng cần hàm thế anode U₋(SOC) mà bài không cho. Để dành cho bản sau.

## 7. Môi trường

| Thành phần | Mô hình | Nguồn |
|---|---|---|
| Khí quyển 0–11 km | T = 288,15 − 0,0065H; p = 101325·(T/288,15)^5,25588; ρ = p·M₀/(R*T); H = r₀Z/(r₀ + Z) | 🟢 [US76] Table 2, 4; Eq. 18, 23, 33a, 42 (công thức gộp tính từ các phương trình gốc) |
| Ngày nóng / lạnh | Dịch T ở cùng p | 🔵 lựa chọn mô hình hoá, không thuộc tiêu chuẩn. Dùng làm tham số kịch bản |
| Gió nền theo độ cao | u_w = u₂₀·ln(h/z₀)/ln(20/z₀), z₀ = 2 ft (0,61 m) | 🟢 MIL-F-8785C §3.7.3.2 |
| Gió rối | Dryden, bộ lọc H_u, H_v, H_w, rời rạc hoá bằng ZOH | 🟢 MIL-F-8785C §3.7.1.2; [Ma18] Eq. 9, §V.A; [BM] §4.4 |
| Tham số rối, h < 1000 ft AGL (305 m) | L_w = h; L_u = L_v = h/(0,177 + 0,000823h)^1,2 [ft]; σ_w = 0,1·u₂₀; σ_u = σ_v = σ_w/(0,177 + 0,000823h)^0,4 | 🟢 MIL-F-8785C §3.7.3.4, Fig. 10–11 |
| Cường độ rối | u₂₀ = 15 / 30 / 45 kt (nhẹ / vừa / mạnh) | 🟢 MIL-F-8785C Fig. 9. **Tham số kịch bản** |
| h > 2000 ft | L = 1750 ft, σ theo Fig. 7 | 🟢 MIL-F-8785C §3.7.2 |
| 1000–2000 ft | Tiêu chuẩn không quy định; dùng dạng MIL-F-8785B: L_u = L_v = 1750^(2/3)·h^(1/3), không có khoảng trống | 🟢 [Ma18] §III |
| Tần số cập nhật gió giật | f ≤ 2V/(60c̄) ≈ 2,4 Hz | 🟢 [Ma18] §III.D; 🟡 c̄ = 0,29 m |
| Độ cao → FC | xem §5.1 | 🟡 [At17] |

- Khí quyển dùng độ cao so với mực nước biển (MSL); gió rối dùng độ cao so với mặt đất (AGL). Cần phân biệt trong code.
- Ví dụ (🟡) cho bảng tham chiếu [BM] Table 4.1 (từ Langelaan 2010) ở 50 m: rối nhẹ L_u = 200 m, σ_u = 1,06 m/s, σ_w = 0,7 m/s. Giá trị này khớp với công thức MIL-F-8785C.

## 8. Kiểm chứng mô hình

1. **Tái tạo Q25 Fig. 5.** Sai số mục tiêu < 5% mỗi pha. Riêng cất cánh đang lệch −6% (§4).
2. **Kiểm tra H₂** (🟡 tính lại với đường phân cực fit):
   - 690 W trên bus cần 711 W từ FC, tức 237 W mỗi stack. Từ đường fit, điểm làm việc là 9,03 A và 26,25 V.
   - Lượng H₂: 3 × 40 × 9,03 × 6,27·10⁻⁴ ≈ 0,68 g/min.
   - Như vậy 104 g chỉ đủ khoảng **153 phút** nếu FC cấp toàn bộ công suất hành trình, chưa kể P_aux,fc và tổn thất purge. Phần còn lại của 3 h phải do pin bù.
   - Q25 không nói rõ chỗ này. Cần kiểm tra khi chạy mô phỏng.
3. **Tái tạo xu hướng Q25 Fig. 17–18** bằng mô hình Wang 2011 (giống Q25), rồi so với mô hình [CA15] mới.
4. **Phân tích độ nhạy** với tất cả siêu tham số 🔵. Liệt kê:
   - e, η_tot,cr, P_avionics, P_aux,fc, k_purge
   - R_pack, SOC_min, v_mid, dạng v_chg, Ratio

## 9. Những điểm còn mở

| # | Mục | Trạng thái | Cách giải quyết |
|---|---|---|---|
| 1 | V_OC(SOC) của pack 32 Ah, có phải LiHV không | ⚪ | Datasheet pack (Tattu/Mugin): bạn có không? |
| 2 | Độ cao hành trình | ⚪ | Tham số kịch bản; cần biết nhiệm vụ mục tiêu của nhóm |
| 3 | Xác nhận định nghĩa chu kỳ chuyển tải và công suất định mức trong Chen 2015 (10 kW hay 60 kW, [Wa19] ghi khác [De24]) | đang là 🔵 | Bài 8, bài 9 |
| 4 | Mô hình lão hoá pin sát hơn (NMC 20 Ah, có cả lịch lẫn chu kỳ) | tuỳ chọn | Bài 13 (de Hoog 2017) |
| 5 | C_D0 có nguồn trực tiếp cho UAV cánh bằng 10–40 kg | tuỳ chọn | Bài 11 (Götten 2021) |
