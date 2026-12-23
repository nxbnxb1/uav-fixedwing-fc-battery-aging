# Mô hình hệ thống: UAV cánh bằng VTOL lai PEMFC + pin + siêu tụ (phiên bản 0.18)

*22/12/2026. v0.18: so với quy hoạch động biết trước tải (§8.23). v0.17: thử giả thuyết ngược của [Wa19], FC già chậm dần thì nên bám tải (§8.22). v0.16: bản đồ quyết định cất cánh khi pin già (§8.21). v0.15: thử mức gánh tính theo chuyến với sai số cảm biến và gió mạnh, bản tính lại khi bay (§8.20). v0.14: kiểm tra độ chắc của "FC êm" theo tham số đặt tay, độ dài chuyến, nhiệt độ; mức gánh của pin tính theo chuyến và mức già (§8.19). v0.13: tự đo mức già trước mỗi chuyến và công thức đặt mức pin chừa lại, có sai số cảm biến (§8.18). v0.12: phần FC già do cất kho sụt nhiều hơn khi dòng lớn (§6.1); vì vậy dự trữ pin của "FC êm" phải tăng theo mức già (§8.15, §8.16). v0.11: lão hoá FC khi cất kho được xác nhận bằng stack thứ hai (Horizon H-300, cất 4,5 năm, [Zh14]); khoảng 61–96 µV/cell/ngày thay cho 0–96 (§6.1, §8.13, §8.15). v0.10: bay trong gió đo thật bằng UAV cánh bằng và Dryden, thêm gió đứng và bộ điều khiển TECS (§7.1, §8.16); siêu tụ ở nhiều cách dùng (§8.17); lịch thay tính lại, cả ba linh kiện đều già khi cất kho (§8.15). v0.9: cho pin gánh một phần tải suốt chuyến (§8.14), lịch thay linh kiện theo tiêu chí còn bay được (§8.15), giá stack rời (§8.10). v0.8: lão hoá FC kiểm bằng số đo trên stack hở catốt, thêm phần cất giữ, nhiệt độ môi trường, tắt máy không kiểm soát (§6.1); siêu tụ kiểm bằng số đo trên đúng BCAP0350 (§8.9); ước lượng khi nào thay linh kiện (§8.13). v0.7: mô hình lão hoá pin mới khớp từ số đo trên cell LCO dạng túi (§6.3), tuổi thọ pin khi bay UAV (§8.12); **đính chính** kết luận "[CA15] lạc quan 4–5 lần" (§8.9). v0.6: cài siêu tụ vào `uavsim`, bay thử có/không siêu tụ (§8.11), cấu hình danh nghĩa 10S2P giữ pin dưới 4C. v0.5 (21/12): chọn siêu tụ Maxwell BCAP0350, chuỗi 10S qua DC/DC, mô hình lão hoá [Kv15] (§5.4). v0.4.3: so mô hình lão hoá với số đo (§8.9): pin [CA15] lạc quan khoảng 4–5 lần so với cell LCO, FC quá lạc quan cho stack hở catốt nhỏ; thêm giá linh kiện (§8.10). v0.4.2: bay thử ở các mức lão hoá cho sẵn (§8.8); kẹp v_oc(SOC) về [0, 1], báo thời gian pin cạn. v0.4.1: kẹp SOC_min vào miền 25–45% của [CA15] ở cả hai phía (lỗi do bạn Quốc Anh phát hiện); lão hoá pin tuyệt đối ở nhiệm vụ 2 h giảm mạnh, §8.7 cập nhật. 13/12/2026. v0.4: cài mô hình nhiệt pin và R(T) vào code (§5.3, §8.7); sửa dấu số hạng nhiệt thuận nghịch; pin mặc định lấy nhiệt độ môi trường ISA thay cho 25 °C cố định. v0.3.2: đọc bài 16–20; thêm R(T) của pin theo Arrhenius từ [Tr14], kiểm tra điều kiện một khối nhiệt bằng số Biot với k của [Ma99]; các bài EMS UAV 16–18 không có mô hình lão hoá dùng được. v0.3.1: xác định pack pin (Tattu 6S HV 32 Ah), thêm §5.3 mô hình nhiệt pin (đề xuất, chưa cài code). v0.3: cài đặt code mô phỏng (`uavsim/`), thêm §8.5 lựa chọn khi cài đặt và §8.6 kết quả chạy đầu tiên. v0.2.3: đọc bài [14] Zhou 2021; viết lại đầu dưới của hệ số chuyển tải; hệ số 4,881 µV/h của Q25 không có nguồn. v0.2.2: thêm bài [11] Götten 2021 (C_D0), [12] Mus 2025 và [13] Pratt 2007 (môi trường → FC); [10] de Hoog 2017 đã đọc nhưng không dùng. v0.2.1: chốt hệ số lão hoá FC và pin sau khi đọc bài gốc [7] Chen 2015, [8] Pei 2008, [9] Wang 2011. v0.2 thay các mục 🔴 của v0.1 bằng giá trị có nguồn hoặc siêu tham số, theo [HUONG_DAN.md](HUONG_DAN.md).*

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
- **Giới hạn** (🟡 khung của G23 Table 3, thay giá trị vận tốc bằng của EV-350): V_a ∈ [15, 30] m/s; γ ∈ ±20°; φ ∈ ±45°; α ∈ [−5°, 16°]. Riêng ±20° trong G23 là giới hạn của góc chúc ngóc θ = α + γ (Table 3, Eq. 2), không phải của γ; G23 không cho giới hạn riêng cho góc quỹ đạo, nên γ ∈ ±20° là lựa chọn của chúng ta.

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

- **Kiểm chứng độc lập:** C_D0 ≈ 0,045–0,055. Đây là dải nhóm chọn quanh [We24] và UAV 1 của [11], không phải khoảng do [11] đưa ra.
  - [We24] Table 2: C_D0 = 0,050 đo trong hầm gió cho UAV cánh bằng 5,5 kg.
  - [Re22] Table 4.3: khung VTOL (boom + rotor dừng) cộng thêm ΔC_D ≈ 0,005–0,01 so với máy bay sạch.
  - [11] Table 3 (CFD toàn cấu hình, 10 UAV cánh bằng 25–630 kg, có càng và turret): C_D0 = 0,030–0,062, trung bình khoảng 0,043. UAV 1 có cỡ gần nhất (25 kg, S = 1 m², AR 10,9, Re 0,5·10⁶): **C_D0 = 0,052–0,053**. Càng và turret chiếm 36–60% lực cản ký sinh trong [11] (trung bình 47%); chưa rõ EV-350 có mang hai bộ phận này không, nên đây chỉ là đối chiếu về bậc độ lớn. Bài không có cấu hình VTOL và không cho e hay η, nên hai siêu tham số giữ nguyên.
  - Các ô có η_tot = 0,70 và ô η_tot = 0,65, e = 0,77 vượt dải đã chọn. Do đó η_tot gần 0,60–0,65 nhất quán hơn với [We24] và UAV 1. Riêng [11] không loại được η_tot = 0,70, vì 0,058 và 0,062 vẫn nằm trong khoảng 0,030–0,062 của bài.
- Ở đúng điểm hành trình chuẩn, P_load luôn bằng 690 W bất kể (e, η). Hai siêu tham số chỉ ảnh hưởng khi bay **lệch điểm thiết kế** (đổi tốc độ, leo, vòng). Phân tích độ nhạy tập trung vào các pha đó.
- Q25 không nói 690 W đã gồm điện tử hay chưa. Nếu đã gồm khoảng 15–45 W (§4), C_D0 giảm khoảng 2–7%; mức này nằm trong khoảng độ nhạy.

## 4. Công suất yêu cầu

**Pha bay bằng (pusher):**
```
P_prop = T·V_a / η_tot,cr                       (🟡 G23 Eq. 9: P_prop = T·V/(η_prop·η_motor); thêm η_ESC vào η_tot)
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
- Script fit: [scripts/fit_phan_cuc.py](scripts/fit_phan_cuc.py).

**H₂ tiêu thụ** (🟢 Q25 Eq. 3; 🟡 đối chiếu Faraday):
```
ṁ_H2 = (1 + k_purge) · n_cell · I_st · M_H2/(2F),     M_H2/(2F) = 6,27·10⁻⁴ g/(A·min)
```
- Q25 viết ṁ = a·n_cell·P/v với a = 6,3·10⁻⁴; hai cách viết tương đương.
- Viết theo I tránh phải đọc P/v, vì Q25 không ghi rõ n_cell nằm ở tử số.

**Ảnh hưởng độ cao** (🔵):
```
I_eff = I·(p₀/p_amb)^γ,   V_st = V_st,0(I_eff),   γ ∈ [1; 1,8], danh nghĩa 1
```
- **γ = 1:** [13] Eq. 5 và 7 (Butler–Volmer, i₀ ∝ p_O2 với y = 1). Với dạng Tafel, nhân dòng với p₀/p cho kết quả **đúng hoàn toàn** cho tổn thất kích hoạt. Khớp với suy luận từ [At17] Fig. 12.
- **γ = 1,8:** khi giảm áp từ 101 xuống 70 kPa, mặt đáp ứng ANOVA của [13] (Fig. 2, tại 50 Ω và 9,5 SLPM) cho mức giảm 0,035 V/cell (suy ra từ 15,4 → 14,6 V, 23 cell; bài in nhầm "0,35"). Mức này gấp khoảng 2 lần mức [13] nêu khi giảm cùng áp riêng phần O₂ (33%) bằng nồng độ (15,4 → 15,0 V; 0,017 V/cell). Con số 1,8 là so với 0,019 V/cell, không có trong [13]: 🟡 tính lại được bằng (RT/αF)·ln(101,3/70) nếu giả định α = 0,5 và T = 298 K. Phần dư được tác giả quy cho khuếch tán Knudsen trong lớp xúc tác. Đầu khoảng này độ tin cậy thấp: chỉ một điểm, ở khoảng 24 mA/cm², trên stack thụ động nhỏ; chính [13] ghi chênh lệch giữa ảnh hưởng của áp suất và của nồng độ còn nằm trong sai số thí nghiệm (tr. 442), nên số liệu này chưa loại trừ γ = 1.
- **Hạn chế:** cách nhân này áp cả lên tổn thất ohm, trong khi [13] coi R_cell không phụ thuộc áp suất. Vì vậy ở dòng cao, mô hình có thể phạt quá tay.
- **Độ lớn:** ở 1000 m, p₀/p = 1,13. [13] cho khoảng 1,6% điện áp (ước tính từ ANOVA). Trong vùng 100–1000 m, ảnh hưởng của áp suất nhỏ hơn mức chênh công suất net 4,1–5,3% giữa RH 9% và 75% ở 35 °C ([12] Table 3, đã gồm quạt). Nhưng từ 0 đến 25 °C các điều kiện của [12] chỉ lệch nhau khoảng 1% ở 9 A (đọc từ Fig. 6a), nhỏ hơn ảnh hưởng của áp suất ở 1000 m.

**Nhiệt độ và độ ẩm môi trường** (🔵 [12], stack open-cathode H3 Dynamics 250 W, 37 cell, đo ở 0–35 °C, RH 9–81%):
- **Hệ số nhân công suất net k_amb ∈ [0,95; 1,05]**, danh nghĩa 1 (điểm chuẩn 25 °C, RH 50%). Khoảng này rộng gấp khoảng hai lần mức [12] đo được ở 9 A: so với điểm chuẩn (khoảng 252 W, đọc từ Fig. 6a) chỉ là 0,97–1,02 (🟡).
  - Ở dòng định mức, công suất net dao động 244–257 W (suy ra từ V_cell ở [12] Table 4; khớp mức chênh 13,03 W = 5,34% ở Table 3).
  - Đầu dưới ứng với 35 °C khô (RH 9%), đầu trên với 35 °C ẩm (RH 75%).
  - Ở 12 °C, RH 36% và 81% cho hiệu năng gần như nhau (khoảng RH thử hẹp hơn ở 35 °C). Ở 0 °C và 25 °C chỉ thử một mức RH nên không có số liệu.
- **Quạt:** [12] Eq. 3: P_fan = 0,415 + 28,23·PWM^2,391 W, tối đa khoảng 28,6 W.
  - Ở 0 °C và 12 °C quạt tốn < 2 W; ở 25 °C tốn < 5 W (khoảng 3,6 W tại 9 A, đọc từ Fig. 7a); ở 35 °C và 9 A tốn 12–15 W, tức 4,5–5,9% công suất thô (Fig. 7a).
  - Giá trị này nằm trong khoảng siêu tham số P_aux,fc = 10–30 W ở bảng trên. Mức tối thiểu 10 W của Q25 còn gồm bộ điều khiển và van. Mức chênh công suất net của [12] đã gồm quạt, nên không vừa giảm k_amb vừa tăng P_aux,fc cho cùng một ngày nóng.
- **Mâu thuẫn chưa giải quyết** (⚪): [DBF26] Eq. 16 cho P_fan ∝ ρ/ρ₀ ở **cùng tốc độ quạt**. Nhưng để giữ cùng lưu lượng khối làm mát, quạt phải quay nhanh hơn khi không khí loãng hơn; theo định luật đồng dạng của quạt, P_fan ∝ (ρ₀/ρ)², tức ×1,22 ở 1000 m. Kết luận này là tính toán của chúng ta, không có trong bài nào đã đọc. Ảnh hưởng chỉ đáng kể khi trời nóng, vì ở ≤ 25 °C quạt tốn < 5 W.
- **Nhiệt độ stack ở tải cao:** 40–45 °C ([12] Fig. 8a). Dùng nếu cần mô hình nhiệt.

### 5.2 Pin LiPo 6S1P

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Điện áp danh định / dung lượng / năng lượng | 22,8 V / 32 Ah / 729,6 Wh | 🟢 Q25 §2.6 |
| Pack cụ thể | Tattu 6S1P HV 32000 mAh 22,8 V 10C | 🟡 Q25 không nêu hãng. Đây là pack duy nhất tìm được khớp đúng cả bốn số 6S / 22,8 V / 32 Ah / 729,6 Wh ([Tat]) |
| Khối lượng / kích thước | 3420 g; 218 × 121 × 63 mm | 🟢 [Tat]. Một trang bán lẻ ghi 3575 g, nhưng trang đó không mở được nên không dùng |
| Điện áp sạc tối đa | 4,35 V/cell (LiHV), tức 26,1 V | 🟢 [Tat] (dòng Tattu HV). Xác nhận pack là **LiHV**: đường v_OC của [CR06] (tối đa 4,10 V) chưa đúng ở vùng SOC cao |
| C-rate liên tục | 10C | 🟢 [Tat]. Nhà sản xuất không công bố điện trở trong và giới hạn nhiệt độ |
| SOC ban đầu | 100% | 🟢 Q25 Table 5 |
| Cấu trúc mô hình | R-int: V_OC(SOC) phụ thuộc SOC, R hằng số | Dạng R-int và V_OC(SOC): 🟢 G23 Eq. 6. R hằng số theo SOC, chung cho sạc và xả: 🟡 đơn giản hoá của chúng ta; G23 dùng R phụ thuộc SOC và tách R_dis (xả), R_chg (sạc) (Eq. 6, Fig. 5b). [Sa25] (pack 6S 16 Ah, §3–4) xác nhận R chỉ thay đổi ≤ 9% quanh giá trị trung bình, và V_OC(SOC) là yếu tố quan trọng nhất |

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
  - **0,40**: G23 (Table 3; Sec. 4.2, Eq. 24).
  - SOC_max = 0,9 (🟢 G23) khi pin được sạc từ FC trong lúc bay. Khoảng [0,4; 0,9] của G23 là ràng buộc an toàn tự đặt trong bài toán EMS cho pack Li-ion 80 V 20 Ah, bài không nêu lý do hay thử nghiệm; đây không phải giới hạn đo được cho pack 6S LiHV.
- **Nhiệt độ pin:** v0.3 cố định 25 °C (🟢 giả thiết của Q25). Từ v0.4 dùng mô hình nhiệt ở §5.3 (`batt.on = True`); tắt đi (`batt.on = False`) để tái tạo Q25.

### 5.3 Mô hình nhiệt pin (v0.4, đã cài trong `uavsim/battery.py`)

**Lý do cần:** lão hoá pin trong [CA15] phụ thuộc nhiệt độ theo Arrhenius, nhưng Q25 và K26 đều cố định 25 °C, còn G23 không có mô hình nhiệt pin và không cho biết giá trị T_c dùng trong Eq. 7. Tính từ E_a của [CA15] (🟡): pin nóng thêm 5 K làm tốc độ mất dung lượng tăng khoảng 16% và tốc độ tăng điện trở tăng khoảng 41%.

**Dạng mô hình: một khối nhiệt (lumped)** (🟢 [Al18]; số hạng nhiệt thuận nghịch theo [Sp23]):
```
m·c_p·dT/dt = I²·R(T) − I·T·n_s·(dU/dT) − h·A·(T − T_amb)      (I > 0 khi xả)
```
- **Dấu của số hạng thuận nghịch** (sửa ở v0.4): theo dạng Bernardi, khi xả nhiệt thuận nghịch là −I·T·dU/dT, nên dU/dT âm (SOC thấp, [Sp23] Fig. 4) làm pin **nóng thêm**. Bản v0.3.1 ghi dấu cộng là sai.
- Lý do chọn một khối: hằng số thời gian của pack lớn hơn nhiều so với các pha VTOL (xem ước lượng dưới), và không có số liệu để dựng mô hình nhiều nút.
- Kiểm tra số Biot (🟡): Bi = h·L/k, với L = 31,5 mm (nửa bề dày pack 63 mm) và k xuyên lớp = 3,4 W/(m·K) ([Ma99] Table IVa, kết luận; chồng điện cực có điện phân, không gồm vỏ cell; suy ra từ k = α·ρ·c_p, chỉ α là đo). h = 8 cho Bi ≈ 0,07 < 0,1, nên một khối chấp nhận được với điều kiện k hiệu dụng của pack ≥ 2,52 W/(m·K). Ở đầu trên của khoảng, h = 18 cho Bi ≈ 0,17 > 0,1 ngay cả với k = 3,4, nên một khối chỉ là gần đúng. Với h = 48 (gió cưỡng bức) thì Bi ≈ 0,44: chênh nhiệt trong pack không còn bỏ qua được, mô hình một khối sẽ đánh giá thấp nhiệt độ lõi. k thực của pack 6 cell còn thấp hơn vì có mặt tiếp xúc giữa các cell, nên trường hợp gió cưỡng bức phải ghi rõ là hạn chế.
- Số hạng thuận nghịch I·T·dU/dT để **tuỳ chọn**: [Sp23] §4.2 cho thấy nó chỉ đáng kể ở dòng thấp (≤ 2C); ở 4,5C nhiệt Joule chiếm ưu thế.

| Tham số | Giá trị | Nguồn |
|---|---|---|
| m | 3,42 kg | 🟢 [Tat] |
| A | 0,0955 m² (toàn bộ bề mặt hộp 218 × 121 × 63 mm) | 🟡 tính từ [Tat]. Phần mặt tiếp xúc giá đỡ sẽ làm A thực nhỏ hơn |
| c_p | 🔵 912–1168 J/(kg·K), danh nghĩa 1100 | [St22] Table 6, Fig. 4a (tổng hợp các phép đo): **1168** là trung vị cell pouch (12 phép đo); **912** là trung vị cell trụ; cell pouch LCO duy nhất đo được **1091 ± 45**. Danh nghĩa 1100 gần giá trị LCO pouch. Đối chiếu độc lập: [Ma99] Table III đo cell 18650 LCO bằng nhiệt lượng kế đoạn nhiệt được **1040 ± 34** ở 3,75 V và **960 ± 18** ở 2,75 V (từ nhiệt độ phòng đến khoảng 315 K ≈ 42 °C; bài không đo c_p theo nhiệt độ), nằm trong khoảng trên. Chênh khoảng 8% theo SOC nhỏ hơn bề rộng khoảng, nên chưa đưa c_p(SOC) vào |
| h trong thân, ít gió | 🔵 8–18 W/(m²·K), danh nghĩa 8 | **8,09**: đối lưu tự nhiên, đã tách bức xạ ([Al18] §7.1). **18**: buồng có thông gió ([Sp23] §3.1) |
| h khi có luồng gió cưỡng bức | ≈ 48 W/(m²·K) | 🟢 [Al18] §7.2 (có quạt). Dùng nếu pack đặt ở chỗ có luồng gió cánh quạt. Vị trí pin trên Mugin là **tham số kịch bản** |
| dU/dT mỗi cell | 🔵 −1,0 đến +0,3 mV/K theo SOC | 🟢 [Sp23] §4.1, Fig. 4 (cell pouch LCO 6,55 Ah): âm mạnh ở SOC thấp, khoảng 0 quanh 60%, dương ở 70–80% |
| R(T) | R(T) = R0·[f_ct·e^{(E_ct/R_g)(1/T − 1/T_ref)} + (1 − f_ct)·e^{(E_s/R_g)(1/T − 1/T_ref)}], T_ref = 298,15 K | Xem các dòng dưới. R0 là điện trở pack ở 25 °C của §5.2 |
| E_ct (điện trở chuyển điện tích) | 65,47 kJ/mol | 🟢 [Tr14] Eq. 1, §4.1: fit Arrhenius R² = 0,999, cell pouch LiPo Kokam 4,8 Ah, 50% SOC, −13 đến 55 °C |
| E_s (điện trở nối tiếp) | 🔵 5–8 kJ/mol, danh nghĩa 6 | 🟡 [Tr14] không in E_s. Đọc từ Fig. 9: R_s ≈ 2,83 mΩ ở −13 °C, 1,60 ở 25 °C, 1,33 ở 55 °C. Fit hai đoạn cho 7,9 (−13→55 °C) và 5,0 kJ/mol (25→55 °C). Ảnh hưởng nhỏ vì phần này yếu theo nhiệt độ |
| f_ct (tỉ phần R_ct trong R0 ở 25 °C) | 🔵 0,25–0,8, danh nghĩa 0,36 | 🟡 Đầu trên: [Tr14] Fig. 9 ở 25 °C có R_ct ≈ 6 mΩ, R_s ≈ 1,6 mΩ, nên R_ct/(R_s + R_ct) ≈ 0,79 cho riêng cell (chưa tính R_SEI vì hình không vẽ). Đầu dưới: R0 của pack (10–23 mΩ, §5.2) gồm cả dây nối, mối hàn, BMS, gần như không phụ thuộc nhiệt độ. Quy cell Kokam theo dung lượng (7,6 mΩ × 4,8/32 × 6 cell ≈ 6,8 mΩ) rồi nhân 0,79 → phần R_ct ≈ 5,4 mΩ; chia cho R0 = 23 → 0,23 (làm tròn 0,25), chia cho 15 (danh nghĩa) → 0,36 |
| T_amb | từ khí quyển §7 (+ dT ngày nóng/lạnh) | 🟢 [US76] |

**Hạn chế của R(T):** [Tr14] đo EIS không tải (≥ 0,1 Hz, không có phần khuếch tán), chỉ ở 50% SOC; R_ct tăng theo hàm mũ khi SOC giảm ([Tr14] Fig. 7) nhưng chưa có số để đưa R(SOC) vào. Cell Kokam là LiPo pouch như pack Tattu nhưng không phải LiHV.

**Hệ quả R(T)** (🟡, f_ct danh nghĩa 0,36): nóng thêm 5 K làm R giảm khoảng 15% (0,85·R0), nóng thêm 10 K giảm khoảng 26%; lạnh đi 10 K làm R tăng khoảng 60%. Với f_ct = 0,79 các con số là −29%, −47%, +120%. Như vậy nóng lên vừa làm lão hoá nhanh hơn ([CA15]) vừa giảm sụt áp và nhiệt Joule: hai hiệu ứng ngược chiều, chính là lý do cần mô hình nhiệt ghép vào EMS.

**Ước lượng độ lớn** (🟡, R = 15–23 mΩ, h = 8):
- Hằng số thời gian m·c_p/(h·A) ≈ 4900 s, nên các pha VTOL (tổng khoảng 130 s) gần như **đoạn nhiệt**.
- Nhiệt sinh ra ở các pha VTOL của nhiệm vụ chuẩn ≈ 12–18 kJ nếu pin cấp gần hết công suất VTOL (FC tăng công suất chậm), tức pack nóng thêm **khoảng 3–5 K**.
- Khi hết H₂ và pin gánh hành trình (khoảng 33 A), nhiệt sinh khoảng 16 W. Sau 40 phút pack nóng thêm **khoảng 8 K**. Như vậy nhiệt độ quan trọng nhất ở phần cuối các nhiệm vụ dài, đúng lúc SOC thấp.

**Hạn chế:**
- Chưa có bài nào kiểm chứng mô hình nhiệt của **pack LiPo UAV trong lúc bay**.
  - [TAR24] chỉ có số đo trong buồng nhiệt: pack 3S tăng 22,6 → 36,7 °C trong 5 phút, nhưng không ghi dòng điện.
  - [Bi23] có nhiệt độ theo profile eVTOL, nhưng là cell trụ 18650 và chỉ có trong bộ dữ liệu.
- Các giá trị h đo trên cell trong phòng thí nghiệm, không đo trên UAV, nên để ở dạng siêu tham số.
- Mô hình nhiệt của FC: v0.4 chưa thêm. [12] Fig. 8a cho stack ở 40–45 °C khi tải cao; hệ số lão hoá của [7] không có phần phụ thuộc nhiệt độ.

### 5.4 Siêu tụ (v0.6, đã cài trong `uavsim/supercap.py`, mặc định tắt)

Đề tài có siêu tụ (quyết định 21/12/2026). Máy bay gốc của [Q25] không có siêu tụ, nên đây là **thay đổi thiết kế** so với [Q25]: mọi kết quả phải so cả hai cấu hình có và không có siêu tụ.

**Siêu tụ cần làm gì (tính từ mô hình v0.4.3, nhiệm vụ 2 h, EMS bám tải, pack 32 Ah):**

| Ngưỡng dòng pin muốn giữ | Năng lượng pin vượt ngưỡng | Công suất vượt lớn nhất | Thời gian vượt |
|---|---|---|---|
| 2C | 8,91 Wh | 1847 W | 49 s |
| 3C | 3,23 Wh | 1173 W | 10 s |
| 4C | 1,35 Wh | 499 W | 10 s |

- Toàn bộ phần vượt nằm ở **pha cất cánh** (10 s, tải 4008 W); hạ cánh chỉ 1350 W nên không vượt 2C.
- Năng lượng pin cấp trong cả các pha VTOL là khoảng 45,6 Wh: siêu tụ không thể thay pin ở các pha này, chỉ **cắt đỉnh** lúc cất cánh. Hành trình 2 h đủ thời gian để FC nạp lại siêu tụ.
- Ý nghĩa với câu hỏi nghiên cứu: ở §8.8, pin có điện trở gấp đôi ở 15 °C sụt xuống 2,60 V/cell lúc cất cánh. Cắt đỉnh bằng siêu tụ là một cách vận hành pin đã lão hoá.

**Chọn cell: Maxwell BCAP0350 (2,7 V, 350 F), dòng BC.**

Lý do (theo thứ tự quan trọng):
1. **Có mô hình lão hoá đủ toán, thực nghiệm, kết quả cho đúng công nghệ này.** [Kv15] fit luật lão hoá trên 23 thử nghiệm lưu kho của nhiều phòng thí nghiệm trên cell Maxwell 350 / 2600 / 3000 F (Table I; R² = 96%), và mô hình chu kỳ có dòng hiệu dụng trên 8 thử nghiệm (R² = 71%). Đây là bộ dữ liệu lão hoá siêu tụ có nguồn đầy đủ nhất đã đọc được. Hãng khác (Skeleton, LICAP, tụ lai lithium) chưa có nghiên cứu lão hoá đã đọc toàn văn.
2. **Cỡ cell phải nhỏ.** Chỉ cần khoảng 1,4–3,2 Wh. Cell 3000 F chứa khoảng 3 Wh nhưng nặng khoảng 0,5 kg; chuỗi 10 cell để đạt điện áp bus sẽ nặng khoảng 5 kg, quá nặng cho UAV 22 kg. Dùng ít cell lớn qua DC/DC hạ áp thì dòng rất lớn (1,2 kW ở 1,35 V là gần 900 A). Cell 350 F (60 g) cho phép chuỗi 10 cell nhẹ.
3. **Datasheet đủ thông số cho mô hình điện và nhiệt** (datasheet Maxwell BC, doc. 1017105.4, đã đọc toàn văn):

| Thông số BCAP0350 | Giá trị | Ghi chú |
|---|---|---|
| Điện dung định mức | 350 F | 🟢 datasheet |
| ESR DC tối đa ban đầu | 3,2 mΩ | 🟢 datasheet |
| Điện áp định mức / tối đa tuyệt đối | 2,70 V / 2,85 V (≤ 1 s) | 🟢 datasheet |
| Dòng tối đa tuyệt đối | 170 A | 🟢 datasheet |
| Dòng liên tục (ΔT = 15 °C / 40 °C) | 21 / 34 A_RMS | 🟢 datasheet |
| Khối lượng | 60 g | 🟢 datasheet |
| R_th vỏ–môi trường, C_th | 10,9 °C/W; 60 J/°C | 🟢 datasheet |
| Nhiệt độ làm việc (vỏ cell) | −40 đến 65 °C | 🟢 datasheet |
| Tuổi thọ | 1500 h ở 2,7 V / 65 °C; 10 năm ở 2,7 V / 25 °C; 500.000 chu kỳ ở 25 °C | 🟢 datasheet; hết tuổi thọ khi −20% điện dung hoặc +100% ESR |

**Cấu hình: chuỗi 10 cell nối tiếp (10S), nối vào bus qua bộ DC/DC hai chiều.**
- 10S ở điện áp bus tối đa 25,2 V → 2,52 V/cell, thấp hơn định mức 0,18 V. Theo [Kv15] (V₀ = 89 mV) tuổi thọ lưu kho gấp khoảng 4 lần so với giữ ở 2,7 V.
- Nối thẳng song song với pin (thụ động) thì siêu tụ chỉ dùng được phần điện áp pin dao động 21–25,2 V, tức khoảng 30% năng lượng, và chia dòng theo trở kháng nên không điều khiển được. Vì vậy chọn **bán chủ động** (DC/DC), cho phép xả từ 25,2 xuống 12,6 V (dùng được 75% năng lượng).
- **Số chuỗi song song** (tính có tổn hao ESR, `scripts/co_sieu_tu.py`, kết quả ở `ket_qua/co_sieu_tu.txt`; hiệu suất DC/DC 0,9 là giả thiết):

| Mục tiêu | Siêu tụ mới | SoA = 1 theo [Kv15] (C 80%, ESR ×1,43) | Hết tuổi thọ theo datasheet (C 80%, ESR ×2) |
|---|---|---|---|
| Pin dưới 4C | 1P (0,6 kg) đủ | 1P đủ | 1P hụt chút ít (giữ 9,0 trên 9,8 s); 2P đủ |
| Pin dưới 3C | 2P (1,2 kg) đủ | 2P **hụt** (8,1 trên 9,9 s); 3P (1,8 kg) đủ | 2P **hụt** (7,3 trên 9,9 s); 3P đủ |

- Bảng trên **chưa tính khối lượng siêu tụ** và chỉ xét pin mới. Khi bay thử đủ cả hai (§8.11), cấu hình danh nghĩa được chọn là **10S2P, giữ pin dưới 4C**.
- *Đính chính 22/12/2026:* bản trước ghi 10S2P đủ giữ pin dưới 3C đến hết tuổi thọ. Điều đó sai vì chưa trừ tổn hao ESR.
- Số chuỗi (1P, 2P, 3P) là **siêu tham số thiết kế** 🔵: đánh đổi khối lượng (bớt H₂ hoặc tải) với mức giảm dòng pin. Khối lượng trên chỉ là cell, chưa gồm DC/DC, khung, mạch cân bằng.
- Dòng lớn nhất trong các trường hợp đủ là khoảng 45 A mỗi cell, dưới giới hạn 170 A; tăng nhiệt I²·ESR·t/C_th khoảng 1–2 K mỗi lần cất cánh.
- ⚪ Chưa có nguồn: hiệu suất và khối lượng DC/DC, mạch cân bằng cell. Để là siêu tham số đến khi có datasheet bộ DC/DC cụ thể.
- ⚪ Chưa kiểm được mã đang bán: datasheet ghi BCAP0350 E270 T11; theo kết quả tra cứu, mã BCAP0350 P270 S18 đang bán khoảng 10,6 USD/cell (DigiKey chặn truy cập tự động nên chưa mở được trang).

**Mô hình lão hoá đề xuất ([Kv15] Eq. 8–11, Table III):**

dSoA/dt = (1 / T_ref) · 2^((θ_c − 65)/θ₀) · [2^((V − 2,7)/V₀) + K] · exp(k_RMS · Ĩ_RMS / C₀)

- T_ref = 1470 h, θ₀ = 7,7 K, V₀ = 89 mV, K = 0,029, k_RMS = 68 s/V, Ĩ_RMS lọc bậc một với τ = 45 s. SoA = 0 lúc mới, = 1 khi hết tuổi thọ.
- Điện dung và ESR theo SoA (Eq. 4–5): C = C₀(0,95 − 0,15·SoA); 1/ESR = (1/ESR₀)(1 − 0,3·SoA).
- Nhiệt độ vỏ: [Kv15] dùng mô hình tĩnh (Eq. 6). Ở đây cài dạng động một khối, C_th·dθ/dt = ESR·I² − (θ_c − θ_a)/R_ca (🟡), vì dòng chỉ kéo dài khoảng 10 s, ngắn hơn nhiều so với hằng số thời gian R_ca·C_th ≈ 650 s.
- Kiểm tra: code cho lại [Kv15] Table II (5,9 năm ở 2,7 V / 25 °C; 3,7 năm ở 0 V / 70 °C).

**Cách cài trong mô phỏng:**
- Siêu tụ đỡ phần công suất pin vượt giới hạn C_lim (tính theo 32 Ah). Khi siêu tụ cạn hoặc chạm giới hạn dòng thì pin gánh phần còn lại.
- FC nạp lại siêu tụ với 50 W khi còn dư công suất.
- Khối lượng cell cộng vào khối lượng bay: công suất VTOL ×(m/22)^1,5; lực nâng hành trình tăng, C_D0 giữ nguyên.

Ước lượng nhanh (chưa phải kết quả mô phỏng):
- Lưu kho ở 2,52 V và 25 °C: tuổi thọ khoảng 22 năm; ở 40 °C (thân máy bay nóng) khoảng 6 năm. Nghĩa là siêu tụ **già chủ yếu theo thời gian giữ điện áp và nhiệt độ**, không theo số chuyến.
- Hạ điện áp giữ siêu tụ khi hành trình hoặc khi cất kho là một biến vận hành có tác dụng lớn (mỗi 89 mV gấp đôi tuổi thọ); nhưng [Kv15] lưu ý số hạng K (lão hoá ở điện áp thấp, nhiệt độ cao) mới là điều chỉnh tạm, chưa được kiểm chứng đủ.

**Hạn chế của mô hình khi áp vào UAV:**
- Phần chu kỳ (k_RMS) chỉ fit trên cell 2600 F và 3000 F, với Ĩ_RMS/C₀ khoảng 40–70 mA/F (Fig. 5). Dòng khoảng 45 A mỗi cell trong 10 s, qua bộ lọc 45 s, cho Ĩ_RMS/C₀ khoảng 57 mA/F: nằm trong miền fit, nhưng cỡ cell khác. Để k_RMS là siêu tham số trong khoảng [0, 68] s/V.
- Không tách được thử nghiệm nào trong 23 thử nghiệm là trên cell 350 F; bộ số là chung cho công nghệ Maxwell.
- Bỏ qua phần hồi phục khi nghỉ và pha "burn-in" ban đầu (C nhảy từ 100% xuống 95%).
- Chưa có nghiên cứu lão hoá siêu tụ dưới rung động, áp suất thấp.

**Liên quan đến bài toán thay linh kiện:** [Kv15] (§IV) đã làm bài toán chi phí vòng đời có số lần thay N_replace cho siêu tụ ở bộ chuyển đổi năng lượng sóng biển, và kết luận cỡ tối ưu là cỡ có tuổi thọ bằng đúng thời gian dùng hệ thống. Đây là tiền lệ về phương pháp cho bài toán "khi nào thay linh kiện nào" của đề tài.

## 6. Lão hoá

### 6.1 Lão hoá PEMFC: mô hình đếm điều kiện vận hành

```
ΔV_cell = v_ss·N_ss + v_low·t_low + v_chg·N_chg,eq + v_mid·t_mid + v_high·t_high
SOH_fc = 1 − ΔV_cell/ΔV_EoL
V_st(I) = V_st,0(I) − n_cell·ΔV_cell                       (phản hồi về mô hình nguồn)
```

**Giới hạn:** công thức trên giả thiết các nguyên nhân suy giảm tuyến tính theo thời gian và độc lập với nhau nên cộng dồn được; [14] (tr. 16) viết rằng giả thiết này có thể chỉ đúng cho dự báo tuổi thọ ngắn hạn (dạng phi tuyến theo thời gian được thử ở §8.22).

**Chỗ lệch hệ số giữa Q25 và G23 đã giải quyết**, sau khi đọc toàn văn bài gốc [7] Chen 2015 và [8] Pei 2008. Nguyên nhân là nhầm đơn vị và nguồn khi chép lại, không phải hai phép đo khác nhau:
- [7] Table 1 ghi tốc độ suy giảm điện áp **mỗi cell**: start-stop 13,79 µV/chu kỳ; idling 8,662 µV/h; chuyển tải **0,4185 µV/chu kỳ**; công suất cao 10,00 µV/h.
- Đơn vị "mỗi chu kỳ" được kiểm chứng qua [7] Eq. 3: 1×13,79 + (13/60)×8,662 + 56×0,4185 + (14/60)×10 = 41,44 µV/h, đúng như bài ghi. Mỗi tốc độ chỉ được thử gần 50 h ([7] §2), nên dùng cho hàng nghìn giờ là ngoại suy tuyến tính.
- Stack thử nghiệm: 10 kW, 100 A, 100 cell × 274 cm² ([7] §2). Một chu kỳ chuyển tải là idle → công suất định mức → idle ([7] §2; [8] §3.3.3, Fig. 7).
- Các giá trị 0,0441 µV/ΔkW (F16, xe 4,8 kW, nguồn gốc không giải thích: [De24] §3.3.3), 0,04185 µV/kW ([Hu20] Table II, bằng 0,4185/10 kW) và 1,79 µV/kW ([Sh25] Table III, không ghi nguồn) đều là cách quy đổi về theo kW. Chúng gắn với stack 5–100 kW và mâu thuẫn nhau.
- G23 Table 1 dẫn [7] nhưng ghi 0,4815 µV(kW/s) (nguyên văn, thiếu dấu chia; hiểu là µV/(kW/s)) và 8,622 µV/h. [7] không có hai giá trị này, cũng không có đơn vị theo kW/s. Đây là **lỗi chép** của G23 (đảo chữ số 0,4185 và 8,662), **không dùng**.

| Hệ số | Giá trị | Nguồn |
|---|---|---|
| v_ss (start-stop) | 🔵 0,164–13,79 µV/chu kỳ, danh nghĩa 13,79 | **13,79**: [7] Table 1, thử với quy trình dừng thông thường: purge H₂ bằng N₂ rồi **chờ điện áp tự về 0**, khi đó điện áp hở mạch còn > 0,8 V/cell trong khoảng 5 phút ([8] §3.3.1, §4, Fig. 11). **0,164**: [8] Fig. 12, khi điện áp dư được xả nhanh sau khi dừng (🟡 suy ra từ 0,0000234 %/chu kỳ × 0,7 V; đường khớp in trên Fig. 12 có độ dốc 1,648·10⁻⁷ V/chu kỳ, tức 0,165). Danh nghĩa 13,79 vì stack open-cathode nhỏ không có quy trình dừng kiểm soát ([SG14]). [Wa19] mô tả giá trị thấp là "có purge", nhưng phép thử thông thường của [8] đã có purge N₂ (§3.3.1); giá trị thấp khác ở chỗ điện áp dư được xả nhanh sau mỗi lần dừng (§4). [8] không nói cách xả, cũng không nói phép thử đó có còn purge N₂ hay không. Với 1–2 lần khởi động mỗi nhiệm vụ, hệ số này ít ảnh hưởng đến EMS. Đầu dưới thực tế không phân biệt được với 0: đường khớp chỉ sụt khoảng 0,04 mV sau 250 chu kỳ, và [8] không cho sai số |
| v_low (idling) | 8,662 µV/h | 🟢 [7] Table 1. Điều kiện thử: 10 mA/cm², điện áp cell ≤ 0,9 V ([8] §3.3.2), không phải điện áp hở mạch. Chỉ là phần già không hồi phục; phần sụt tạm trong ngày (khoảng 25–30 mV, [8] Fig. 6, đọc từ hình) mô hình không tính. Áp cho vùng P < 0,2·P_max theo [Hu20] |
| v_high (công suất cao) | 10,00 µV/h | 🟢 [7] Table 1. Điều kiện thử: công suất định mức ở điện áp giới hạn 0,7 V/cell ([8] §3.2, §3.3.4). Áp cho vùng P ≥ 0,8·P_max theo [Hu20] |
| v_mid (0,2 ≤ P/P_max < 0,8) | 🔵 1–6 µV/h, danh nghĩa 3,5 | [7] và [8] không đo vùng này. Khoảng lấy từ [De24] Table 3.1 (tổng hợp de Bruijn 2008, Wu 2008). Giá trị 4,881 µV/h của Q25 nằm trong khoảng nhưng **không có nguồn**: hai bài Q25 dẫn là [14] (Table 2 chỉ có 13,79 / 10,00 / 8,66 / 0,0441) và F16 (10,17 / 11,74 / 0,0441 / 23,91) đều không có giá trị này. Ngưỡng P_max/3 của Q25 cũng không có trong hai bài đó |
| Ngưỡng vùng công suất | 0,2 / 0,8 P_max | 🟢 [Hu20] Table II, [Sh25] Eq. 13–16: đi cùng các tốc độ của [7] |
| Hệ số môi trường k | 🔵 1,0–1,72, danh nghĩa 1,0 | **1,72**: tỉ số suy giảm xe chạy thực tế / phòng thí nghiệm, đo trên xe buýt ([8] §3.2; [7] Eq. 5); chỉ từ một xe và một lần thử 100 h, và độ dốc in trên Fig. 2 của [8] lại cho khoảng 1,84 (🟡). **1,0**: điều kiện phòng thí nghiệm. Tự tính lại từ Table 1 và phổ tải ở Table 2 của [7] (🟡): hai xe buýt cho 32,8 và 34,9 µV/h với k = 1 (56,4 và 60,0 với k = 1,72), trong khi bài in 26,6 và 36,5 µV/h, tức k ≈ 0,81 và 1,05; vì vậy 1,72 chỉ dựa vào phép đo của [8] và là đầu bi quan của khoảng. Shuai et al. 2024 ghi k_p = 1,47 là lỗi chép: 0,00147 là hệ số công suất cao P′₄ của [8] |
| ΔV_EoL | 10% điện áp cell **tại dòng định mức** = 0,1 × 23,8/40 ≈ **59,5 mV/cell** | 🟡 khớp với 60 mV mà [14] Table 5 dùng. định nghĩa EoL của [8] §3.2 và [7] Table 2 (giảm 10% tại dòng định mức), áp vào điểm 12,2 A, 23,8 V của Q25 Fig. 6. "ΔV = 0,7 V" trong Q25 là lỗi: 0,7 V là điện áp giới hạn của [8], không phải độ giảm. Trong [8], 10% ứng với 70 mV (tính từ 0,70 V/cell); ở đây giữ nguyên các tốc độ µV nhưng dùng 59,5 mV, nên với cùng tốc độ thì tuổi thọ FC ngắn hơn 15% (thiên về an toàn) |

**Chuyển tải, siêu tham số dạng mô hình** (🔵, quét cả hai đầu):
- [7] định nghĩa 0,4185 µV cho **một chu kỳ idle → định mức → idle**, tức Σ|ΔP| = 2·P_rated.
- **Danh nghĩa, quy đổi tương đối** (🟡): N_chg,eq = Σ|ΔP|/(2·P_rated), v_chg = 0,4185 µV.
  - Lý do: cả [7] và [8] đều tính tốc độ suy giảm **trên mỗi cell**, và chu kỳ là idle (10 mA/cm²) ↔ công suất định mức ([7] §2; [8] §3.3.2–3.3.3). Điện áp giới hạn 0,7 V/cell là định nghĩa riêng của [8] §3.2; [7] chỉ ghi định mức của cả stack (10 kW, 100 A). Coi chu kỳ không phụ thuộc kích thước stack là suy luận của mình, không phải phát biểu của [7].
  - Giả thiết còn lại: một nửa biên độ thì gây một nửa hư hại (tuyến tính theo biên độ). [7], [8] chỉ thử chu kỳ toàn biên độ. [8] §3.3 nói tốc độ đổi tải cũng làm thay đổi tuổi thọ nhưng không ghi tốc độ đã thử, nên mô hình không thể hiện được lợi ích của việc đổi tải chậm hơn.
- **Đầu dưới, quy đổi theo kW** (🟢 [14] Eq. 21, Table 2; [Hu20] Eq. 19, Table II): ΔV = v·Σ|ΔP|/(1000·n_cell), với ΔP tính bằng W, nên đơn vị thực chất là kW **trên mỗi cell**.
  - [14] dùng v = 0,0441 µV/ΔkW, lấy từ F16 (xe 4,8 kW). [Hu20] dùng 0,04185 µV/kW, bằng 0,4185 µV/chu kỳ của [7] chia cho 10 kW.
  - Với stack của ta (40 cell, 300 W), một chu kỳ idle ↔ định mức có Σ|ΔP| = 600 W, cho ΔV ≈ 6,6·10⁻⁴ µV. Giá trị này **nhỏ hơn danh nghĩa khoảng 630 lần** (667 lần nếu dùng 0,04185 của [Hu20]; code dùng giá trị này vì truy được về [7]) (🟡 tính từ hai công thức trên).
  - Nhận xét (🟡): stack của [7] có công suất 100 W/cell, nên một chu kỳ của [7] ứng với 0,2 kW mỗi cell, tức khoảng 2,1 µV cho mỗi kW/cell. Hệ số của [Hu20] nhỏ hơn mức này khoảng 50 lần, nên cách quy đổi theo kW **không nhất quán** với chính [7]. Con số 50 chỉ là cỡ độ lớn (khoảng 36–71 lần), vì định mức in trong [7] §2 không khớp nhau: 10 kW ở 100 A với 100 cell cần 1,0 V/cell, trong khi Fig. 3 cho khoảng 0,7 V/cell và Fig. 1 cho dòng tải cao khoảng 200 A, tức khoảng 70–140 W/cell.
  - Vì hai đầu khoảng chênh nhau gần 3 bậc độ lớn, phải quét **theo thang logarit**.
- [Yo24] cho thấy chuyển tải kiểu bay drone (36 lần mỗi chu kỳ) làm số lần bật/tắt tới khi mất 40% hiệu năng giảm từ 1800 xuống 1000, tức chuyển tải **có** hại rõ ở stack hở catốt. Bài không đủ số để tách riêng µV mỗi lần chuyển tải.
- Đây là hệ số **quan trọng nhất cho EMS**, vì EMS điều khiển trực tiếp độ dao động tải của FC. Kết luận của nghiên cứu phải được kiểm tra ở cả hai đầu.

**Bổ sung cho stack hở catốt (v0.8), từ các bài 20, 21, 22, 23, 25 đã đọc toàn văn:**
```
ΔV_cell = k_dung · f_T · (tổng ở trên) + v_ngày · số ngày
f_T = 1 + 0,075 · max(T_môi trường − 20 °C, 0)
```

| Hệ số | Giá trị | Nguồn |
|---|---|---|
| Phần khi chạy | k_dung = 0,46 hoặc 0,64 (đi với v_ngày); 1 nếu bỏ phần cất giữ | 🟡 [Vi20]: hệ hở catốt 1 kW, 5165 h, 1300 lần bật/tắt, 13 µV/cell/h (11 trước khi hệ bị ngắt khẩn cấp). Số suy ra từ bài: 13 µV/cell/h × 5165 h = 67 mV. Chen/Pei với k = 1 cho 70 mV nếu coi cả phép thử ở 20 °C (cao hơn 4%), khoảng 80 mV nếu áp f_T cho 1000 h ở 30 °C (cao hơn 19%, tính tay): **cùng cỡ, hơi cao** |
| v_ngày (cất giữ) | 96 µV/cell/ngày, khoảng 61–96 | 🟡 Hai stack hở catốt độc lập. [Pa21]: Ballard, 20 °C, 2 năm, −12% công suất ở 65 A, tức 73 mV/cell → **96**. [Zh14]: Horizon H-300 63 cell, 24 °C, độ ẩm 65%, 4,5 năm → **92** ở 3–5 A (55–80% công suất định mức, đúng vùng UAV dùng), còn **61** sau phục hồi. Coi là tuyến tính theo thời gian |
| f_T | 1,75 lần ở 30 °C so với 20 °C | 🟡 [Vi20] Table 2, giai đoạn 1 và 2 (so với giai đoạn 5 là 1,86 lần, giai đoạn 3 là 36 lần). Tác giả coi phần mất do nóng là hồi phục được và bài không cho biết phần không hồi phục, nên dùng f_T như lão hoá vĩnh viễn có thể quá cao. Dưới khoảng 15 °C điện áp còn **hồi lại**; mô hình không tính phần hồi này (thiên về an toàn) |
| v_ss khi tắt không kiểm soát | 40–120 µV mỗi lần, danh nghĩa 80 | 🔵 [Yo24] Fig. 1: stack Horizon 12 W hở catốt, tắt máy không purge N₂, đầu ra để hở. Không nhân k_dung |

- **Cả ba linh kiện đều già khi cất kho** (pin §6.3, siêu tụ §5.4, FC ở đây); từ v0.10 đó là giả thiết mặc định, bộ không có phần cất giữ của FC trái với cả hai stack đã đo, chỉ giữ để so sánh.
- k_dung và v_ngày đi thành **bộ** (`FC_SETS`): [Vi20] kéo dài khoảng một năm nên đã chứa sẵn phần cất giữ. Bài không tách phần già khi chạy và khi nghỉ; k_dung dựa trên giả thiết của mình rằng v_ngày áp cho cả 365 ngày, kể cả khoảng 215 ngày hệ đang chạy. Nếu chỉ tính khoảng 150 ngày hệ dừng thì k_dung là 0,75 và 0,83 (🟡 tính tay, f_T = 1). Mặc định (0,46; 96) khớp [Vi20], [Pa21] và [Zh14] khi vừa lấy ra; bộ (0,64; 61) khớp [Vi20] và [Zh14] sau phục hồi. Cả hai khớp [Vi20] khi coi cả phép thử ở 20 °C (f_T = 1); nếu áp f_T = 1,75 cho 1000 h ở 30 °C thì k_dung cần khoảng 0,40 và 0,56 (🟡 tính tay). Bài không nói số cell của [Vi20]; suy ra khoảng 28 từ các số trong bài.
- **[Zh14] đọc cẩn thận:** tóm tắt ghi 309 µV/h là "mỗi cell", nhưng Table 1 và Fig. 4 cho thấy đó là **cả stack 63 cell** (309 µV/h × 39.840 h = 12,3 V, không thể là một cell). Phải chia cho 63.
- **Hai trạng thái của [Zh14]:** vừa lấy ra khỏi kho là 92 µV/cell/ngày; sau 6 tuần chạy lại có xung cao tần còn 61. Bài không có stack đối chứng, nên không biết phần hồi là nhờ xung hay chỉ nhờ màng được làm ẩm lại khi chạy. UAV bay đều có thể gần đầu 61 hơn (suy luận, chưa có số đo).
- **Sụt theo dòng (v0.12):** [Zh14] mất nhiều hơn khi dòng lớn (62 mV ở 0 A, 187 mV ở 5 A, 551 mV ở 7 A). Công suất cực đại của stack đó giảm từ khoảng 313 còn 180 W (−42%), sau phục hồi 222 W (−29%) (🟡 tính từ Fig. 4 và Table 1). Từ v0.12 phần già do cất nhân thêm hệ số g(I) = Table 1 của [Zh14] chia cho trung bình 3–5 A, quy đổi theo dòng / dòng định mức (🟡). Phần già khi chạy vẫn trừ đều.
  - Kiểm tra: sau 1660 ngày, stack 300 W trong mô hình mất 44% công suất cực đại (đo 42%), sau phục hồi 29% (đo 29%). Trừ đều như trước chỉ cho 27% và 17%. Đây **không phải kiểm chứng độc lập**, vì g(I) lấy từ chính số đo đó; nó chỉ cho thấy quy đổi sang đường phân cực của Q25 là hợp lý.
  - Giả thiết yếu nhất: g(I) không đổi theo thời gian. [Zh14] chỉ đo sau 4,5 năm; phần sụt ở dòng rất lớn có thể đến muộn hơn, khi đó mô hình thiên về an toàn.
- [Zh25] (stack 3 kW làm mát nước, 1000 h, nghỉ qua đêm) cho thấy điện áp hồi một phần sau mỗi đêm nghỉ và tổng chỉ mất 2,9% ở 0,8 A/cm². Bài không tách được phần già khi nghỉ nên không cấp hệ số.
- Điện áp trung bình không cho thấy hỏng cục bộ ở vài cell: [Yo24] gặp ở cell đầu và cuối stack, [SG14] ở các cell đầu; [Lu20] gặp chủ yếu quanh cell 11–17 và 25–26, cùng cell 35 và 39 (cell 39 do lỗi của chính nó), không phải ở hai đầu stack.
- [Lu20] (40 cell, làm mát khí, 74,6 h, bị quá tải và thiếu khí) mất 118 mV/cell, gấp khoảng 110 lần mô hình với bộ hệ số mặc định (khoảng 80 lần với bộ (0,64; 61), khoảng 50 lần với hai bộ không có phần cất giữ). Phép so này tính ở 20 °C và 0 ngày cất, trong khi bài chạy ở khoảng 29 °C và không cho số ngày nghỉ, nên các tỉ số trên là cận trên. Vận hành sai thì không mô hình đếm giờ nào đúng.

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
- **SOC_min:** SOC thấp nhất của nhiệm vụ. [CA15] Table 1 chỉ thử SOC_min trong **25–45%**.
  - Đầu dưới khớp với giới hạn SOC_min ≥ 0,30 ở §5.2.
  - Đầu trên là vấn đề: nhiệm vụ 2 h danh nghĩa có SOC_min ≈ 0,94. Số hạng (SOC_min − 0,25)^5,45 của a_R tăng rất nhanh ngoài miền thử, nên v0.4 trở về trước cho R_inc lớn gấp khoảng 170 lần ở nhiệm vụ này. Lỗi do bạn Quốc Anh phát hiện (PR #2).
  - Từ v0.4.1 (🟡): kẹp SOC_min về [0,25; 0,45] cho cả a_C và a_R, tức coi lão hoá ở SOC_min cao bằng lão hoá ở biên 45%. Đây là lựa chọn không ngoại suy, không phải kết quả đo: [CA15] không cho biết pin già thế nào khi chỉ xả nông ở SOC cao. Cần mô hình đúng loại pin cho vùng này (xem mục mở #10).
- **Ratio** (🔵 0–1, đúng miền của [CA15] Table 1):
  - Trong bài, Ratio là tỉ lệ thời gian xe chạy chế độ "charge-depleting".
  - Với UAV, ánh xạ sang tỉ lệ thời gian SOC giảm ròng. Cách ánh xạ này là lựa chọn của chúng ta, nên quét cả miền.
- **CR_eq:** C-rate sạc khi pin được FC sạc trong lúc bay; CR_eq = 0 nếu không sạc ([CA15] Eq. 23).
- **Hạn chế:** mô hình fit ở 30–45 °C; chạy ở 25 °C là **ngoại suy nhẹ**. Hoá học là NMC-LMO, không phải LCO.
- **Wang 2011** ([9], đã đọc toàn văn) vẫn giữ, nhưng **chỉ để kiểm chứng**: dùng để tái tạo Q25 Fig. 17–18 (§8), vì Q25 và G23 dùng mô hình này.
  - [9] Eq. 7: E_a = 31700 − 370,3·C (J/mol), z = 0,55. Như vậy **Q25 đúng**, G23 chép sai thành 307,3. C là C-rate xả không đổi của phép thử (1C = 2 A); với profile UAV có dòng thay đổi, chọn C nào là giả định của mình (🟡).
  - Table 3: B = 31630 / 21681 / 12934 / 15512 tại C/2, 2C, 6C, 10C (bài gọi là "A values"). Bài không cho hàm B(C), nói khó mô tả quan hệ này bằng một tương quan toán học đơn giản ([9] §3.3); B ở C-rate khác là code nội suy tuyến tính giữa bốn điểm, ngoài C/2–10C thì giữ giá trị biên (🟡).
  - Ah = số chu kỳ × DOD × 2 Ah, tức **chỉ tính throughput xả** trên cell A123 26650 (2,2 Ah, hạ định mức xuống 2 Ah). Quy đổi cho pack (🟡, không có trong [9]): Ah_n = Ah_xả,pack × 2/32.
  - Mô hình fit ở 15–60 °C; số liệu 0 °C bị loại vì cơ chế lão hoá có thể khác ([9] §3.1).
- **[10] de Hoog 2017 đã đọc, không dùng làm mô hình chính.**
  - Lý do: không công bố hệ số phần chu kỳ; phương trình phần lưu kho in ra không tái tạo được; không có tăng điện trở; chỉ thử tới 2C, trong khi VTOL khoảng 5,5C; kiểm chứng: sau 17 tháng, dự báo cao hơn số đo khoảng 1,9 lần với WLTC "normal" (6,36% so với 3,32%, Table 7) và khoảng 1,45 lần với WLTC tăng tốc (4,81% so với 3,32%, Table 8); tỉ số suy ra từ hai bảng.
  - Chỉ dùng làm dẫn chứng cho hai điểm: (a) tách lão hoá thành phần lưu kho cộng phần chu kỳ; (b) C-rate ảnh hưởng không đáng kể trong khoảng C/3–2C, với riêng cell EIG NMC 20 Ah này và ở nhiệt độ không đổi (§3.1.2; Table 4 chỉ cho độ dốc theo dòng sạc, ở 35 °C; phần dòng xả bài chỉ nêu kết luận, không cho số).
- **Phương án thay thế để phân tích độ nhạy:** mô hình LCO-pouch của [Sx20] Ch. 3 Eq. 3.2. Mô hình NREL ([Sm17]) đầy đủ hơn (lịch + chu kỳ), nhưng cần hàm thế anode U₋(SOC) mà bài không cho. Để dành cho bản sau.

### 6.3 Lão hoá pin LCO/graphite dạng túi, khớp từ dữ liệu đo (v0.7, mô hình mặc định)

Thay cho [CA15] (§6.2, cell NMC-LMO của xe lai). [CA15] vẫn chọn được bằng `bata.model = "CA15"`.

**Dữ liệu** (dữ liệu gốc tải từ nguồn khi chạy, repo chỉ lưu bảng rút gọn `ket_qua/du_lieu_pin_*.csv`):

| Nhãn | Cell | Phép thử | Dùng để |
|---|---|---|---|
| [PLN] CALCE | LCO/graphite dạng túi 1,5 Ah, 4,2 V, 144 cell | cất kho ở −40, −5, 25, 50 °C; SOC 0, 50, 100%; khoảng 8 tháng | phần cất giữ |
| [DOE] CALCE | LCO/graphite dạng túi 3,36 Ah, **4,4 V**, 192 cell | chu kỳ đầy ở 10, 25, 45, 60 °C; xả 0,7C, 1C, 2C; tới 700 chu kỳ | phần chu kỳ, điện trở, điểm gãy |
| [PL] CALCE | như [PLN], 16 cell | sạc xả trong một phần dải SOC, 25 °C | độ sâu xả |
| [Tor] Politecnico di Torino | LiPo LCO/graphite dạng túi **22 Ah**, 4,2 V | chu kỳ đầy 1C, khoảng 24 °C, 1125 chu kỳ | **kiểm tra độc lập, không dùng để khớp** |

Pin LiHV của mình sạc tới khoảng 4,35 V, nằm giữa hai mức 4,2 và 4,4 V ở trên.

**Mô hình** (q: % dung lượng mất; khớp bằng `scripts/khop_lao_hoa_pin.py`):
```
q_cal = k_c · exp[−E_a/R·(1/T − 1/298,15)] · exp[b·(SOC − 0,5)] · (ngày/100)^z_cal
q_cyc = k(T) · DoD^n · (EFC/100)^z_cyc
q     = q_cal + q_cyc                    khi q ≤ q_k
q     = q_k + m·(q_cal + q_cyc − q_k)    khi vượt điểm gãy q_k
ΔR    = r(T) · Δq
```

| Hệ số | Giá trị | Nhãn |
|---|---|---|
| k_c; E_a; b; z_cal | 2,358%; 27,8 kJ/mol; 0,45; 0,5 | 🟡 [PLN], RMSE 0,57%. z_cal 🔵: bộ hệ số ứng với 0,75 và 1,0 khớp gần tốt như nhau (0,61 và 0,68%), xem `CAL_SETS`. Bốn số đi thành bộ |
| k(T) ở 10 / 25 / 45 / 60 °C | 1,75 / 2,18 / 3,56 / 6,45% sau 100 chu kỳ | 🟡 [DOE], RMSE 0,47%. Nội suy theo T, **không** ép Arrhenius: [Di18] cho thấy nó không khớp trên 10–60 °C |
| z_cyc | 0,63 | 🟡 [DOE] |
| n (độ sâu xả) | 2, khoảng 1–3 | 🔵 suy từ [PL]: sau khi trừ phần cất giữ, xả trong dải 40–60% gần như không gây thêm mất dung lượng |
| q_k; m | 10% (8–20); 8 lần (4–17) | 🔵 [Tor] gãy ở khoảng 10%; [DOE] gãy sau khi mất 4,5–20% (trung vị 14%) ở 45–60 °C |
| r(T) ở 10 / 25 / 45 / 60 °C | 1,1 / 3,3 / 5,2 / 7,0% điện trở cho mỗi 1% dung lượng | 🟡 [DOE], điện trở đo sau khoảng 120 s xả nên là cận dưới |

**Kiểm tra độc lập với [Tor]:** ở chu kỳ 500 / 700 / 900 / 1000, đo được mất 3,7 / 5,1 / 7,5 / 10,4%, mô hình (chưa có điểm gãy) cho 6,0 / 7,4 / 8,7 / 9,3%. Lệch tối đa khoảng 2,5 điểm %. Sau chu kỳ 1000 pack sụt nhanh (28% ở chu kỳ 1125), đó là lý do phải có điểm gãy.

**Hạn chế:**
- Phần cất giữ chỉ có 8 tháng số đo. Tuổi thọ vài năm là **ngoại suy**.
- Ở 50 °C và SOC 100% cell hỏng hẳn sau khoảng 5 tháng (còn 43–63% dung lượng); mô hình không tả được trường hợp này, nó cho kết quả quá tốt.
- Dòng xả thử cao nhất là 2C; pack của mình lên tới 4–6C trong khoảng 10 s lúc cất cánh. Chưa có số đo cho vùng này.
- Phần chu kỳ đã gồm sẵn thời gian của phép thử, nên cộng thêm phần cất giữ là hơi tính trùng (thiên về an toàn).
- Dung lượng ban đầu của [PLN] lệch khoảng 1,2% so với các lần đo sau (cell để ở SOC 0% còn "tăng" 1,2%); phép khớp có số hạng bù cho độ lệch này.
- Tỉ lệ điện trở lấy từ phép thử chu kỳ, áp cho cả phần cất giữ là giả thiết: trở kháng của [PLN] nhiễu quá, không dùng được.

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
| Độ cao, nhiệt độ, độ ẩm → FC | xem §5.1 | 🔵 [13], [12], [At17] |

- Khí quyển dùng độ cao so với mực nước biển (MSL); gió rối dùng độ cao so với mặt đất (AGL). Cần phân biệt trong code.
- Ví dụ (🟡) cho bảng tham chiếu [BM] Table 4.1 (từ Langelaan 2010) ở 50 m: rối nhẹ L_u = 200 m, σ_u = 1,06 m/s, σ_w = 0,7 m/s. Giá trị này khớp với công thức MIL-F-8785C.

### 7.1 Gió giật, gió đứng và bộ điều khiển bay (v0.10)

**Vì sao thêm:** bản trước chỉ cho gió giật dọc đổi vận tốc không khí và bỏ qua gió đứng. Nhưng giữ độ cao trong luồng khí đi xuống w thì phải leo so với không khí, tốn thêm W·|w|/η ≈ 360 W cho mỗi 1 m/s, hơn một nửa công suất hành trình.

**Mô hình** (`uavsim/gio.py`): chất điểm dọc, lực nâng theo góc tấn (C_Lα = 2πAR/(AR + 2) = 5,4 /rad, 🟡 lý thuyết cánh hữu hạn), bước 0,05 s. Bộ điều khiển là TECS của [PX4] v1.15.4 với tham số mặc định (🟢); cả hai UAV đo gió dưới đây đều dùng Pixhawk. Kiểm tra: gió đứng đều ±0,5 m/s cho công suất lệch dưới 6% so với cân bằng năng lượng (test tự động).

**Ba nguồn gió:**

| Nguồn | Đo thế nào | σ_u / σ_w (m/s) | Tương đương Dryden, u₂₀ |
|---|---|---|---|
| **RAAVEN** ([Cl22]): UAV cánh bằng 2,3 m, bờ hồ Michigan, 5/2021 | đầu đo 5 lỗ, 50–500 m, 12 chuyến, 14,6 h dùng được | 0,66–1,89 / 0,21–1,11 | 4–22 kt |
| **BLUECAT5** ([Ba20]): UAV cánh bằng, thung lũng San Luis (Colorado), 7/2018 | đầu đo 5 lỗ, tới 900 m; lấy 10 chuyến của 2 ngày, 8 chuyến dùng được | 0,55–1,15 / 0,49–1,39 | 10–27 kt |
| **Dryden** (MIL-F-8785C) ở 100 m, u₂₀ = 15 / 30 / 45 kt | mô hình | 1,0 / 2,0 / 3,1 và 0,8 / 1,6 / 2,4 | nhẹ / vừa / mạnh |

- **Vì sao Dryden:** cùng von Kármán, đây là chuẩn cho mô phỏng gió trên đất liền; [CW19] §3 dẫn hai nghiên cứu cho thấy cả hai vẫn hợp lý với UAV nhỏ bay thấp. [CW19] chọn von Kármán vì khớp phổ tốt hơn; ở đây dùng Dryden vì có dạng bộ lọc chính xác.
- **Hai bộ đo độc lập đều rơi vào mức "nhẹ" của Dryden**, thỉnh thoảng gần "vừa". Vậy Dryden nhẹ là điều kiện thường gặp trong hai bộ này; vừa và mạnh là thử thách.
- Khác biệt: thang dài gió đứng đo được khoảng 35–80 m ở hầu hết các chuyến, ngắn hơn 100 m của Dryden ở độ cao 100 m.
- Xử lý (`scripts/rut_du_lieu_gio.py`): bỏ trung bình trượt 300 s, giả thiết rối đông cứng của Taylor, lấy mẫu lại ở 21 m/s. Đoạn đo ngắn hơn chuyến bay thì lặp lại.
- Hạn chế: cả hai đợt đo chọn ngày bay được, nên **không có gió mạnh hay giông**. [Ba20] cảnh báo sai số gió khi vòng gấp. Một phần dao động đo được là nhiễu đầu đo.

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
   - R_pack, SOC_min, Ratio
   - v_ss, v_mid, dạng v_chg, k
   - γ (độ cao), k_amb (nhiệt độ/độ ẩm)
   - c_p, h, dU/dT của mô hình nhiệt pin (khi cài v0.4)

### 8.5 Lựa chọn khi cài đặt code (v0.3, thư mục `uavsim/`)

Các chỗ mô hình chưa nói rõ, code phải chọn. Mỗi chỗ có lý do:

| Chỗ | Lựa chọn | Lý do |
|---|---|---|
| Vùng công suất của lão hoá FC | So **công suất net mỗi stack** với P_rated = 300 W | 🟡 [Hu20] xét công suất net của FC; định mức 300 W từ Q25 §2.5 |
| Ba stack | Giống nhau, chia đều công suất, chung một trạng thái lão hoá | 🟡 Q25 không mô tả cách chia |
| Start-stop | 1 lần mỗi nhiệm vụ, FC luôn bật trong nhiệm vụ | 🟢 [14] §4.3.1, §4.3.3 |
| Hình dạng pha chuyển tiếp | Giảm tuyến tính từ P_hover về P hành trình | 🟡 đơn giản hoá Q25 Fig. 5b |
| Pha leo / hạ khi h_cruise > 0 | Góc leo là **tham số kịch bản** (mặc định 3°) | Q25 không có pha leo vì không nêu độ cao (⚪ #2) |
| Gió giật trong chế độ chuẩn tĩnh | Chỉ u_g đổi V_a; bỏ w_g | 🟡 [BM] §4.4: w_g đổi α, tức đổi lực nâng; autopilot giữ L = W nên lực đẩy không đổi |
| Dryden | Chỉ cài h < 1000 ft AGL (305 m) | Tầng cao hơn cần σ theo MIL-F-8785C Fig. 7, chưa có số |
| Lão hoá pin qua nhiều nhiệm vụ | Phương pháp throughput tương đương khi a_C đổi | 🟡 giữ S_loss liên tục khi tham số nhiệm vụ đổi |
| Vòng đời | Ngoại suy theo khối (mặc định 50 nhiệm vụ), mô phỏng lại sau mỗi khối | 🟡 lão hoá mỗi nhiệm vụ < 0,1% EoL |
| EMS cơ sở | Bám tải, giới hạn tốc độ 3,33% P_định mức/s | 🟡 [14] Eq. 25 (±1000 W/s cho 30 kW). Chỉ để chạy thử, không phải EMS nghiên cứu |

### 8.6 Kết quả chạy đầu tiên ([ket_qua/](ket_qua/))

- **Fig. 5 và kiểm tra H₂ tái tạo đúng** các số ở §4 và §8.2 (khởi động +0,1%, cất cánh −6,1%, hạ cánh −4,0%; 9,03 A, 153 phút).
- **Nhiệm vụ 3 h không khả thi với tham số danh nghĩa** (EMS bám tải): H₂ hết ở phút 138, SOC cuối 0,22 < SOC_min 0,30.
  - Nếu bỏ P_aux,fc và điện tử như Q25: H₂ hết ở phút 153, SOC cuối 0,48, khả thi.
  - Như vậy kết quả "3 h" của Q25 phụ thuộc vào việc bỏ qua phụ tải. Đây là điểm cần ghi rõ khi so sánh.
- **Điểm hành trình nằm ngay ngưỡng tải cao 0,8·P_max:** công suất net mỗi stack là 246 W (0,82) khi có phụ tải, và 230 W (0,77) khi không có.
  - Lão hoá mỗi nhiệm vụ nhảy từ 23 lên 37 µV/cell chỉ vì vượt ngưỡng. EMS có thể khai thác điểm này (đẩy một phần công suất sang pin để FC ở dưới ngưỡng).
  - Đồng thời đây là hệ quả của mô hình ngưỡng cứng; khi viết bài cần nêu và kiểm tra độ nhạy theo ngưỡng.
- **Độ nhạy một biến** (hành trình 2 h, [ket_qua/do_nhay_2h.txt](ket_qua/do_nhay_2h.txt)):
  - Tuổi thọ do FC quyết định (khoảng 1750 nhiệm vụ); pin chưa chạm EoL.
  - Ảnh hưởng lớn nhất: k_env (1050 nhiệm vụ ở 1,72) và v_ss (2900 nhiệm vụ ở 0,164).
  - e, η_tot, γ không đổi gì ở hành trình ổn định mực nước biển, đúng như §3 dự đoán. v_mid và dạng v_chg cũng gần như không ảnh hưởng, vì EMS bám tải giữ FC ở vùng cao và công suất hành trình phẳng.
  - Khi có rối (u₂₀ = 15–45 kt ở 200 m), số hạng chuyển tải tăng lên 6–9 µV/nhiệm vụ 30 phút. Như vậy hệ số chuyển tải chỉ quan trọng khi có rối hoặc khi EMS cho FC dao động.

### 8.7 Kết quả mô hình nhiệt pin (v0.4, [ket_qua/nhiet_pin.txt](ket_qua/nhiet_pin.txt), [nhiet_pin.png](ket_qua/nhiet_pin.png))

Cách ghép vào code (🟡):
- Nhiệt độ pack tích phân Euler cùng bước dt của nhiệm vụ. Lúc cất cánh pack bằng nhiệt độ môi trường ISA ở mặt đất (+ dT ngày nóng/lạnh, + `batt.dT0`). Giả thiết pack nguội hẳn giữa hai chuyến (hằng số thời gian khoảng 1,4 h).
- Điện trở dùng trong mô hình R-int là R(T) nhân với phần tăng do lão hoá: R = R0·(1 + R_inc)·f(T).
- Lão hoá [CA15] cần một nhiệt độ cho mỗi nhiệm vụ. Dùng **nhiệt độ tương đương Arrhenius** có trọng số theo throughput |I|·dt, tính riêng cho mất dung lượng (E_S) và tăng điện trở (E_R). Với R_inc (tuyến tính theo Ah) cách này đúng; với S_loss (mũ 0,48) là gần đúng.
- Lưu ý: so với v0.3, pin mặc định không còn ở 25 °C mà ở nhiệt độ ISA (15 °C ở mực nước biển). Lão hoá pin danh nghĩa vì thế chậm hơn v0.3.

Kết quả (EMS bám tải; lão hoá sau 100 nhiệm vụ; "so với đẳng nhiệt" là so với pin giữ ở nhiệt độ môi trường lúc cất cánh). Cập nhật v0.4.1 sau khi kẹp SOC_min:

| Trường hợp | T_max | T_cuối | Mất dung lượng sau 100 nhiệm vụ (so với đẳng nhiệt) | Tăng điện trở sau 100 nhiệm vụ (so với đẳng nhiệt) |
|---|---|---|---|---|
| 2 h, ngày chuẩn (15 °C), h = 8 | 18,3 °C | 15,8 °C | 0,52% (+7%) | 0,046% (+18%) |
| 3 h (hết H₂ ở phút 138, pin gánh phần cuối) | 25,2 °C | 25,2 °C | 1,74% (+21%) | 0,51% (+57%) |
| 2 h, ngày nóng +15 K | 31,8 °C | 30,5 °C | 0,80% (+2%) | 0,13% (+5%) |
| 2 h, gió cưỡng bức h = 48 | 18,2 °C | 15,1 °C | 0,52% (+7%) | 0,046% (+18%) |
| 2 h, dU/dT = −1 mV/K (đầu nhiệt thuận nghịch lớn nhất) | 21,2 °C | 16,7 °C | 0,54% (+12%) | 0,051% (+31%) |

- So với bản v0.4: tỉ lệ "so với đẳng nhiệt" gần như giữ nguyên, nhưng **giá trị tuyệt đối ở các nhiệm vụ 2 h giảm mạnh** (tăng điện trở sau 100 nhiệm vụ từ 7,85% xuống 0,046%; mất dung lượng từ 3,0% xuống 0,52%). Nhiệm vụ 3 h không đổi vì SOC_min = 0,21 đã ở dưới miền và được kẹp ở 0,25 từ trước.
- Kết luận về nhiệt độ pin (T_max, T_cuối) không đổi.

Nhận xét:
- Pha VTOL làm pack nóng thêm khoảng 3 K trong khoảng 2 phút, khớp ước lượng §5.3 (3–5 K). Sau đó pack nguội chậm suốt hành trình vì FC gánh hết tải.
- Khi hết H₂, pin gánh hành trình khoảng 33 A, pack nóng thêm khoảng 10 K trong 45 phút. Lúc này SOC đã thấp, nên đây là chỗ nhiệt và lão hoá tác động mạnh nhất.
- Ngày nóng chỉ nóng thêm khoảng 1,8 K (so với 3,3 K ngày chuẩn), vì R(T) giảm khi pin nóng: đúng hiệu ứng ngược chiều nêu ở §5.3.
- h = 48 hầu như không đổi đỉnh nhiệt VTOL (pha này gần như đoạn nhiệt) mà chỉ làm pack nguội nhanh hơn. Nhắc lại hạn chế số Biot: với h = 48, lõi pack nóng hơn kết quả của mô hình một khối.
- Độ nhạy một biến 2 h ([ket_qua/do_nhay_2h.txt](ket_qua/do_nhay_2h.txt)): các siêu tham số nhiệt không đổi tuổi thọ, vì ở nhiệm vụ 2 h FC chạm EoL trước pin (khoảng 1750 nhiệm vụ). Mô hình nhiệt chỉ có ý nghĩa với các nhiệm vụ mà pin gánh nhiều (nhiệm vụ dài, H₂ ít, hoặc EMS đẩy tải sang pin để bảo vệ FC).

### 8.8 Bay thử ở các mức lão hoá cho sẵn (v0.4.2, [ket_qua/bay_thu_lao_hoa.txt](ket_qua/bay_thu_lao_hoa.txt), [bay_thu_lao_hoa.png](ket_qua/bay_thu_lao_hoa.png))

Mục đích: xem mô hình ghép (khí động + FC + pin + nhiệt) phản ứng thế nào khi nguồn đã già, trước khi có mô hình lão hoá đúng linh kiện. Mức lão hoá được **đặt thẳng** (FC: 0–150% của ΔV_EoL = 59,5 mV/cell; pin: mất 0–20% dung lượng, điện trở tăng 0–100%), không chạy hàng nghìn nhiệm vụ. EMS bám tải. **Đây chưa phải kiểm chứng với số đo**: chỉ kiểm tra tính hợp lý và tìm điểm yếu của mô hình.

Sửa kèm trong code (🟡):
- v_oc(SOC) kẹp SOC về [0, 1]; trước đây SOC âm làm hàm mũ của [CR06] nổ ra điện áp vô nghĩa.
- Kết quả nhiệm vụ thêm `t_bat_empty_s` (thời gian pin đã cạn mà vẫn phải xả) và `V_bat_min`.

Kết quả chính (nhiệm vụ 2 h, ngày chuẩn 15 °C, trừ khi ghi khác):

| Trạng thái | P_max mỗi stack | H₂ dùng | Điện áp pin thấp nhất | Đánh giá |
|---|---|---|---|---|
| Mới | 279 W | 91,9 g | 3,51 V/cell | đạt |
| FC 50% EoL | 265 W | 98,5 g (+7%) | 3,50 | đạt |
| FC 100% EoL | 250 W | hết 104 g ở phút 118 | 3,49 | **hết H₂** |
| Pin mất 20% dung lượng | 279 W | 91,9 g | 3,50 (5,9C) | đạt |
| Pin điện trở ×2 | 279 W | 91,9 g | **2,60** (6,4C) | điện áp quá thấp lúc cất cánh |
| Pin điện trở ×2, ngày nóng +15 K | 279 W | 90,0 g | 3,42 | đạt |

Nhận xét:
1. **FC già làm tốn H₂, không chỉ giảm công suất.** Điện áp cell thấp hơn thì cần dòng lớn hơn cho cùng công suất, mà H₂ tỉ lệ với dòng. Ở 100% EoL (sụt 10% điện áp) nhiệm vụ 2 h hết H₂ ở phút 118. Như vậy với nhiệm vụ này, "hết tuổi thọ theo nhiệm vụ" của FC đến **trước** ngưỡng 10% điện áp. Đây là ví dụ cụ thể cho việc nên định nghĩa EoL theo nhiệm vụ (câu hỏi "khi nào thay").
2. **Biên công suất FC ở hành trình rất mỏng.** Hành trình cần khoảng 246 W net mỗi stack; P_max giảm từ 279 W (mới) xuống 250 W (100% EoL) và 236 W (150% EoL). Từ khoảng 100% EoL, pin bắt đầu phải gánh phần thiếu ngay cả khi bay bằng.
3. **Điện trở pin là thứ giới hạn pha VTOL, nhất là khi lạnh.** Điện trở ×2 ở 15 °C làm điện áp tụt xuống 2,6 V/cell khi cất cánh, gần điểm công suất cực đại của pin (V ≈ V_oc/2). Cùng mức lão hoá đó nhưng ngày nóng +15 K thì vẫn đạt (3,42 V/cell), vì R(T) giảm khi nóng (§5.3). Mất dung lượng 20% thì gần như không ảnh hưởng nhiệm vụ 2 h.
   - Kết quả này nhạy với f_ct (🔵 0,25–0,8): ở 15 °C, hệ số R(T) là khoảng 1,6 với f_ct = 0,36.
   - ⚪ Chưa có điện áp cắt có nguồn cho pack Tattu HV; mốc 3,0 V/cell trong bảng chỉ để đánh dấu.
4. **Hành trình 1000 m hết H₂ ngay cả khi mới** (phút 133), vì thêm pha leo và mật độ không khí thấp. Nhiệm vụ 2 h ở độ cao cần ít H₂ hơn hoặc hành trình ngắn hơn.
5. **Nhiệm vụ 3 h vốn đã không khả thi** (§8.6); khi FC hoặc pin già, pin cạn hẳn 1–21 phút trước khi hạ cánh.

Điểm yếu của mô hình lộ ra:
- Chưa có điện áp cắt của pin và giới hạn dòng của ESC, nên "pin không cấp đủ" chỉ xảy ra ở điểm công suất cực đại lý thuyết. Cần datasheet hoặc số đo.
- Mức lão hoá đặt thẳng giả định FC và pin già độc lập; thực tế chúng già cùng lúc và ảnh hưởng nhau (FC già → pin gánh nhiều hơn → pin già nhanh hơn).
- Mọi kết luận về "bao lâu thì tới mức này" còn phụ thuộc mô hình lão hoá chưa đúng linh kiện (issue #1, mục mở #10).

### 8.9 So mô hình lão hoá CA15 và Chen/Pei với số đo (v0.4.3, đính chính ở v0.7)

So bằng các bài đã đọc toàn văn trong đợt 21/12/2026 ([ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md), mục "Đợt đọc 21/12/2026"). Không có bài nào đo đúng linh kiện của mình, nên đây là so **cùng loại gần nhất**, chỉ để biết mô hình lệch về phía nào và cỡ bao nhiêu.

**Pin ([CA15] so với cell graphite/LCO dạng túi, chu kỳ đầy 100% DoD, 25 °C):**

| | Mô hình [CA15] (Ratio 0 / 0,5 / 1) | Số đo |
|---|---|---|
| Mất dung lượng sau 500 chu kỳ | 1,6% / … / 6,7% | 5,7–7,1% ([DOE], 1C, 4,4 V); 3,7% ([Tor], 1C, 4,2 V) |
| Tăng điện trở sau 500 chu kỳ | 8,6% | khoảng 18–26% ([DOE], cận dưới) |
| Số chu kỳ đến khi mất 20% | khoảng 91.000 / 7.000 / 4.900 | khoảng 1.100 ([Tor], sau điểm gãy); knee ở chu kỳ 974 khi 25 °C ([Di19], cell 4,4 V, 0,7C); hãng Tattu ghi "ít nhất 150" đến ">500" chu kỳ (không ghi điều kiện) |

- Cách tính: Ah_n = 2 × 15 Ah mỗi chu kỳ đầy (sạc + xả), SOC_min kẹp ở 0,25, T = 25 °C, CR_eq = 0.
- **Đính chính 22/12/2026.** Bản trước kết luận [CA15] thấp hơn thực tế 4–5 lần. Kết luận đó chỉ dựa trên một bài (chưa đọc trọn, nay đã gỡ) và **không đúng nói chung**. Hai bộ dữ liệu lớn hơn (§6.3) cho thấy cell LCO dạng túi ở 25 °C chỉ mất khoảng 4–5% sau 300 chu kỳ ([DOE], 48 cell) hoặc 1,9% ([Tor]), nằm trong khoảng của [CA15].
- Chỗ [CA15] thật sự sai cho pin của mình:
  1. Điện trở tăng chậm hơn thực tế khoảng 3 lần: [DOE] ở 25 °C, 1C tăng khoảng 25% sau 600 chu kỳ, [CA15] cho khoảng 9% sau 500 chu kỳ.
  2. Không có phần lão hoá khi cất giữ, trong khi đó lại là phần lớn nhất với UAV (§8.12).
  3. Không có điểm gãy cuối đời.
- Từ v0.7 mô hình mặc định là §6.3. Kết quả ở §8.6–8.7 vẫn là của [CA15], giữ để đối chiếu.

**Fuel cell (Chen/Pei, stack 10 kW, so với stack nhỏ):**

| | Mô hình hiện tại | Số đo |
|---|---|---|
| Chạy không tải (mô hình) so với giữ ở OCV (số đo) | v_low = 8,662 µV/h mỗi cell (đo ở 10 mA/cm², ≤ 0,9 V/cell) | 17 µV/h (cell đơn cathode kín 35 °C, không ngắn mạch); **93 µV/h** khi có xung ngắn mạch kiểu Horizon ([Tg20]) |
| Horizon H-100 hở catốt, khoảng 280 h và 60 lần bật/tắt không purge N₂ | 1,1–3,6 mV/cell (6% ngưỡng EoL 59,5 mV) | stack **không còn đạt 60 W** sau thêm khoảng 20 h; cell 1–2 về 0 V khi trên 2,5 A ([SG14]) |

- **Số đo trên stack của UAV thật** ([HNEI10], đọc toàn văn phần liên quan): hai stack 36 cell, 500 W của UAV Ion Tiger, anode kín có purge, **làm mát bằng nước, khí có làm ẩm**. Một stack bám tải theo dữ liệu bay thật 24 h (0,05–593 W) trong 307 h, một stack chạy đều (pin gánh dao động) trong 300 h. Đường phân cực của cả hai không đổi trong sai số đo; phổ trở kháng cho thấy xúc tác catốt của stack bám tải bắt đầu suy giảm, stack chạy đều ít hơn hẳn. Mô hình của mình cho vài mV/cell sau 300 h, phù hợp với "không thấy được".
- Vậy hai stack nhỏ cho hai kết cục trái ngược sau khoảng 300 h: được vận hành đúng cách thì gần như không đổi, còn bật/tắt không kiểm soát ở stack hở catốt ([SG14]) thì hỏng. **Cách bật/tắt và làm ẩm quan trọng hơn số giờ chạy.**
- **Đính chính (v0.8):** với hệ hở catốt được điều khiển đúng, mô hình Chen/Pei (k = 1) **cùng cỡ** với số đo dài nhất hiện có nhưng hơi cao ([Vi20]: 67 mV, suy ra từ 13 µV/cell/h × 5165 h, gồm cả cú sụt do ngắt khẩn cấp; mô hình 70 mV nếu coi cả phép thử ở 20 °C, khoảng 80 mV nếu áp f_T cho 1000 h ở 30 °C). Trước cú ngắt: khoảng 54 mV theo bài (11 µV/cell/h × khoảng 4950 h, giờ đọc trên Fig. 5), mô hình 67 mV (có f_T: 77 mV). Nó sai nhiều khi bật/tắt không kiểm soát (thấp hơn khoảng 5–8 lần so với [Yo24]) và khi cất kho (không có phần này, trong khi [Pa21] mất 73 mV/cell trong 2 năm, [Zh14] mất 125–187 mV/cell trong 4,5 năm). Bảng đầy đủ: [ket_qua/kiem_lao_hoa_fc_sieu_tu.txt](ket_qua/kiem_lao_hoa_fc_sieu_tu.txt).
- **Mô hình FC quá lạc quan cho stack hở catốt nhỏ bật/tắt không kiểm soát**, và tiêu chí hết tuổi thọ theo sụt áp trung bình không thấy được hỏng cục bộ ở cell đầu stack ([SG14], [Yo24]). Số đo của [SG14] gồm cả điều kiện phòng thí nghiệm thay đổi và khoảng 20 tháng lắp ở trạm trình diễn (chỉ chạy khoảng 20 h), nên chỉ so được về chiều hướng.
- Còn thiếu: số đo trên đúng stack 300 W, 40 cell, và tốc độ già khi cất kho với nhiều hơn một stack.

**Siêu tụ:** luật Eyring (§5.4); bộ số fit trên 23 thử nghiệm là θ₀ = 7,7 K, V₀ = 89 mV, 1470 h ở 2,7 V / 65 °C ([Kv15] Table II), cùng cỡ với datasheet Maxwell (1500 h ở 2,7 V / 65 °C). Có thêm số đo trên **đúng cell BCAP0350** ([Hahn], đọc toàn văn): dòng rò tăng 1,7–2,4 lần mỗi 10 °C và 1,5–2 lần mỗi 0,1 V, tức θ₀ = 7,9–13,1 K và V₀ = 0,100–0,171 V. **Đính chính (v0.8):** bản trước nói dùng [Kv15] là thiên về an toàn; điều đó không đúng. So với 8 điểm đo tuổi thọ trên BCAP0350 ([Ko10] Fig. 9, 30–85 °C, 2,5–3,5 V), [Kv15] lệch từ 0,6 đến 2,5 lần, trung bình lạc quan hơn 1,2 lần: khớp chấp nhận được. Nhưng khi ngoại suy về điều kiện dùng thật (2,52 V, 25 °C) thì [Kv15] cho 22 năm, còn bộ hệ số khớp riêng theo [Ko10] cho khoảng 6 năm. Vậy tuổi thọ siêu tụ của mình là **6–22 năm**. [Ko10] thử đời cell định mức 2,5 V; [Kv15] có thể đã dùng một phần số liệu này nên phép so không hoàn toàn độc lập.

### 8.10 Giá linh kiện (tra ngày 21/12/2026, phục vụ bài toán khi nào thay linh kiện nào)

| Linh kiện | Giá | Nguồn | Ghi chú |
|---|---|---|---|
| Stack Horizon H-300 (300 W, hở catốt) trọn bộ: stack + bộ điều khiển + van | **2.915 USD** mỗi bộ (3 bộ: 8.745 USD) | fuelcellstore.com, SKU 82132007 (kiểm lại) | Hãng chỉ báo giá theo yêu cầu. **Không tìm được giá stack/MEA thay riêng**; dùng giá trọn bộ là giả thiết. Stack của Q25 không phải H-300 (số cell khác); chỉ dùng làm mức giá tham khảo |
| Stack làm mát khí 100–500 W, giá niêm yết theo cái | **2.000 USD** (1–99 cái), 1.500 USD (100–999 cái) | Hefei Sinopower, made-in-china.com, HF-FCS100/200/300/500 (mở trang 22/12/2026) | Một giá chung cho cả dải công suất, giá thật phải hỏi hãng; không ghi số cell. Dùng làm giá stack rời |
| Horizon H-300 trọn bộ, nơi bán khác | 2.354,95 USD | robotixeducation.com (mở trang 22/12/2026) | 60 cell, stack 3 kg và bộ điều khiển 0,4 kg. Stack của [Q25] có **40 cell**, vậy **không phải** H-300 |
| Pack Tattu 32000 mAh 6S 22,8 V HV 10C | **579,82 €** (đầu XT90-S); 689,99 € (đầu AS150+XT150) | gensace.de, cửa hàng chính hãng ở Đức (kiểm lại bản XT90-S) | Không ghi VAT. Tuổi thọ hãng ghi: "ít nhất 150 chu kỳ" (grepow.com, kiểm lại) đến ">500" (tattuworld.com) |
| Siêu tụ 2,7 V khoảng 350 F | **10,64 USD/cell** khi mua 10 (Maxwell BCAP0350 P270 S18, DigiKey) | DigiKey | BCAP0310 P270 T10 nhiều khả năng đã ngừng sản xuất; 10 cell khoảng 106–140 USD |
| H₂ | **35,47 USD/kg** (bình quân trạm xe ở California, quý 2/2025) | CEC-600-2026-022, tr. 25–26 | Là giá trạm 700 bar cho ô tô, có trợ cấp; **chưa có giá H₂ đóng bình công nghiệp công khai**. Chi phí phân phối + cấp phát 12–13 USD/kg (DOE 2018, cũ) |
| Bình composite 35 MPa | 1.650 € (3,5 L); 2.350 € (9 L) | hyfindr.com (Spectronik) | Không ghi VAT |

Ước lượng thô (chỉ để thấy cỡ, chưa phải kết quả):
- H₂ cho một nhiệm vụ 2 h: khoảng 92 g × 35,47 USD/kg ≈ 3,3 USD (theo giá trạm xe).
- Pin: 580 € chia cho 150–500 chu kỳ ≈ 1,2–3,9 € mỗi chu kỳ.
- FC: 8.745 USD cho 3 stack; chưa chia được vì chưa có tuổi thọ đáng tin cho stack hở catốt nhỏ (§8.9).
- Như vậy chi phí lão hoá pin mỗi chuyến cùng cỡ với tiền H₂, còn chi phí FC phụ thuộc hoàn toàn vào tuổi thọ FC: đây là tham số quyết định cho bài toán thay thế.

### 8.11 Bay thử có và không có siêu tụ (v0.6)

`scripts/so_sanh_sieu_tu.py`, kết quả đầy đủ ở [ket_qua/so_sanh_sieu_tu.txt](ket_qua/so_sanh_sieu_tu.txt). Nhiệm vụ 2 h, ngày chuẩn, EMS bám tải. Mỗi ô: dòng đỉnh pin (C theo 32 Ah) / điện áp pin thấp nhất (V/cell), tính **có cộng khối lượng cell** (chưa gồm DC/DC).

| Trạng thái | Không siêu tụ | 1P, giữ 4C | **2P, giữ 4C** | 2P, giữ 3C | 3P, giữ 3C |
|---|---|---|---|---|---|
| Mới | 4,74 / 3,51 | 4,00 / 3,60 | **4,00 / 3,60** | 4,25 / 3,58 | 3,00 / 3,72 |
| Pin −20% dung lượng, điện trở ×2 | 6,43 / 2,59 | 6,23 / 2,78 | **4,00 / 3,17** | 6,46 / 2,69 | 3,83 / 3,28 |
| Siêu tụ hết tuổi thọ (SoA = 1) | 4,74 / 3,51 | 4,66 / 3,54 | **4,00 / 3,60** | 5,06 / 3,49 | 3,42 / 3,68 |
| Cả ba già | 6,87 / 2,49 | 6,51 / 2,71 | **5,68 / 2,88** | 7,10 / 2,59 | 6,57 / 2,67 |
| H₂ khi mới (g) | 91,9 | 94,2 | 96,5 | 96,7 | 99,4 |

Nhận xét:
1. **Siêu tụ có ích nhất khi pin đã già.** Với 2P giữ 4C, điện áp pin thấp nhất tăng từ 2,59 lên 3,17 V/cell. Khi pin còn mới, lợi ích nhỏ (3,51 lên 3,60).
2. **Đặt giới hạn dòng pin quá thấp thì phản tác dụng.** Với 2P giữ 3C, siêu tụ phải đỡ từ pha khởi động 30 s nên cạn trước hoặc giữa lúc cất cánh. Khi cả ba già, dòng đỉnh pin là 7,10C, cao hơn cả không có siêu tụ (6,87C). Vì vậy giới hạn này phải chọn theo mức lão hoá của pin và siêu tụ, không cố định được. Đây là bằng chứng đầu tiên trong mô hình cho câu hỏi 3 của README (có cần đổi chiến lược theo mức lão hoá không).
3. **Cái giá là khối lượng:** 2P thêm 1,2 kg cell làm tốn thêm khoảng 5% H₂. Nếu bớt được tải khác để giữ 22 kg thì gần như không tốn thêm, và cả ba già vẫn giữ được 4,00C.
4. **FC già không nạp lại được siêu tụ.** Khi FC ở mức EoL, công suất tối đa không đủ vừa bay hành trình vừa nạp 50 W, nên siêu tụ không còn năng lượng để đỡ lúc hạ cánh.
5. **Siêu tụ già theo thời gian, không theo số chuyến.** Mỗi chuyến 2 h chỉ dùng khoảng 4·10⁻⁶ tuổi thọ. Cất ở 2,52 V: khoảng 22 năm ở 25 °C, 6 năm ở 40 °C (V₀ = 89 mV); nếu V₀ = 200 mV thì 11 và 3 năm.

Hạn chế:
- DC/DC chưa có nguồn. Với pin già và 2P giữ 3C, thêm 1 kg DC/DC (hiệu suất 0,90) làm điện áp pin thấp nhất giảm từ 2,69 xuống 2,41 V/cell, tức tệ hơn không có siêu tụ. **Khối lượng DC/DC có thể quyết định siêu tụ có đáng dùng hay không.** Chưa quét cho cấu hình 2P giữ 4C.
- Cộng thêm khối lượng là vượt MTOW 22 kg của [Q25]; chưa kiểm tra khung và motor có chịu được không.
- Các mức già là đặt thẳng, chưa phải kết quả mô phỏng vòng đời.

### 8.12 Tuổi thọ pin khi bay UAV, theo mô hình khớp từ số đo (v0.7)

`scripts/tuoi_tho_pin.py`, kết quả đầy đủ ở [ket_qua/tuoi_tho_pin.txt](ket_qua/tuoi_tho_pin.txt). Hết tuổi thọ khi mất 20% dung lượng.

| Cách dùng | Tuổi thọ (ba bộ hệ số cất giữ) |
|---|---|
| Mỗi ngày một chuyến 2 h, cất ở 25 °C, SOC 50% | 4,9–6,2 năm |
| như trên nhưng cất **đầy** (SOC 100%) | 2,6–4,0 năm |
| như trên, cất đầy ở **40 °C** | 0,9–1,4 năm |
| cất ở 15 °C, SOC 50% | 10–14 năm |
| Mỗi ngày một chuyến 3 h (pin gánh cuối chuyến, xả 79%) | 3,1–3,4 năm |
| Mỗi ngày bốn chuyến 3 h | khoảng 1,7 năm (khoảng 2500 chuyến; chỉ tính với z_cal = 0,5) |

Nhận xét:
1. **Với chuyến 2 h, pin già vì nằm chờ chứ không vì bay.** Mỗi chuyến chỉ quay vòng 0,03 chu kỳ đầy và xả 6%; gần như toàn bộ hao mòn là do cất giữ. Đếm số chuyến để quyết định thay pin là sai; phải đếm thời gian, nhiệt độ và mức sạc khi cất.
2. **Cách giữ pin quan trọng hơn cách bay:** cất ở nửa dung lượng thay vì đầy kéo dài tuổi thọ khoảng 1,6–1,9 lần; tránh để nơi nóng còn lợi hơn.
3. Chuyến dài (pin gánh cuối chuyến) thì số chuyến mới có ý nghĩa: 30–50% hao mòn là do sạc xả.
4. Khi mất 20% dung lượng ở 25 °C, điện trở đã tăng khoảng 60–70%. Theo §8.8 và §8.11, điện trở mới là thứ làm sụt áp lúc cất cánh, nên pin có thể **không còn cất cánh an toàn trước khi mất đủ 20% dung lượng**. Tiêu chí thay pin nên theo điện áp lúc cất cánh.

Độ bất định lớn nhất là điểm gãy: với chuyến 2 h, q_k từ 8 đến 20% cho tuổi thọ từ 4,5 đến 20 năm. Mọi tuổi thọ trên 1 năm là ngoại suy.

### 8.13 Khi nào phải thay linh kiện: ước lượng đầu tiên (v0.8)

`scripts/khi_nao_thay.py`, kết quả đầy đủ ở [ket_qua/khi_nao_thay.txt](ket_qua/khi_nao_thay.txt). Ngưỡng thông dụng: FC sụt 10% điện áp, pin mất 20% dung lượng, siêu tụ mất 20% điện dung. Giá ở §8.10 (1 EUR = 1,1 USD là giả thiết).

| Kịch bản | FC (năm) | Pin (năm) | Siêu tụ (năm) | Chi phí thay FC / pin / siêu tụ (USD mỗi năm) |
|---|---|---|---|---|
| Mỗi ngày một chuyến 2 h, cất 25 °C | 1,5–2,0 | 4,2–10,7 | 5,8–22 | 4.450–6.000 / 60–154 / 10–37 |
| Mỗi ngày bốn chuyến 2 h | 1,0–1,1 | 4,2–10,7 | 5,8–22 | 7.990–8.540 / 60–154 / 10–37 |
| Mỗi tuần một chuyến | 1,7–2,5 | 4,2–10,7 | 5,8–22 | 3.440–5.270 / 59–153 / 10–37 |
| Mỗi ngày một chuyến, trời nóng, cất 40 °C, pin sạc đầy | 1,3–1,6 | **0,8–2,3** | 1,9–5,8 | 5.340–6.630 / 273–808 / 37–111 |
| Mỗi ngày một chuyến, tắt FC không kiểm soát | 0,7–1,4 | 4,2–10,7 | 5,8–22 | 6.120–12.100 / 60–154 / 10–37 |
| Mỗi ngày bốn chuyến, tắt FC không kiểm soát | **0,3–0,6** | 4,2–10,7 | 5,8–22 | 14.680–32.900 / 60–154 / 10–37 |

Khoảng là do các bộ hệ số khớp ngang nhau, chưa gồm sai khác giữa các cell. H₂ tốn thêm khoảng 1.190 USD mỗi năm nếu bay mỗi ngày một chuyến.

Nhận xét:
1. **Fuel cell tốn nhất trong mọi kịch bản, và phải thay sớm nhất khi bay mỗi ngày với cách cất bình thường.** Chi phí thay FC mỗi năm thường gấp hàng chục lần pin và siêu tụ. Riêng khi cất nóng và pin sạc đầy thì pin phải thay trước. Chính sách thay linh kiện vì vậy gần như là chính sách giữ FC.
2. **Cách tắt máy là đòn bẩy rẻ nhất:** tắt không kiểm soát làm tuổi thọ FC giảm khoảng 2–3 lần.
3. **Nóng hại cả ba** cùng lúc: FC già nhanh hơn khi chạy, pin và siêu tụ già nhanh hơn khi cất.
4. **Bay thưa không giữ được FC (v0.11):** bay mỗi tuần một chuyến thì FC vẫn chỉ được 1,7–2,5 năm, vì hai stack độc lập đều già khi cất kho. Bản trước ghi 1,7–33 năm vì còn để ngỏ khả năng FC không già khi cất.
5. Ba linh kiện có nhịp thay rất khác nhau nên thay cùng lúc là lãng phí: pin và siêu tụ còn dùng được qua nhiều đời FC.

Chưa làm: linh kiện già khiến linh kiện khác già nhanh hơn; tiêu chí "còn hoàn thành nhiệm vụ không" thay cho ngưỡng 10% và 20%; giá stack rời (đang dùng giá trọn bộ, nên chi phí FC là cận trên).

### 8.14 Khi nguồn đã già thì chia tải thế nào (v0.9, bay êm)

> **Đọc cùng §8.16.** Mục này giả thiết hành trình êm. Khi có gió thật, cách pin gánh cố định (B) không giữ được dự trữ và không giảm lão hoá FC; nên dùng cách "FC êm".

`scripts/dieu_khien_theo_muc_gia.py`, kết quả đầy đủ ở [ket_qua/dieu_khien_theo_muc_gia.txt](ket_qua/dieu_khien_theo_muc_gia.txt). Ba cách bay:
- **A. Bám tải:** FC gánh hết khi hành trình, pin chỉ đỡ lúc cất và hạ cánh (cách dùng từ đầu tới nay).
- **B. Pin gánh cố định:** pin gánh đều một phần tải suốt chuyến (223 W cho chuyến 2 h), dừng ở SOC 0,32 để dành cho hạ cánh.
- **C. Theo mức già:** như B nhưng chọn lại mức gánh trước mỗi chuyến theo mức già của pin và FC.

| Mức già | H₂ chuyến 2 h (g): A / B / C | Bay được lâu nhất (phút): A / B / C |
|---|---|---|
| Mới | 92 / 60 / 60 | 135 / 180 / 178 |
| FC 100% EoL | **hết H₂ ở phút 118** / 66 / 67 | 115 / 163 / 162 |
| Pin mất 20% | 92 / 67 / 67 | 135 / 170 / 170 |
| Cả hai hết đời | **hết H₂ ở phút 118** / 75 / 74 | 115 / 152 / 153 |

Thời gian bay dài nhất chưa xét điện áp lúc cất cánh.

1. **Cho pin gánh một phần là thay đổi có tác dụng lớn nhất:** bớt khoảng 28–36% H₂, bay lâu thêm khoảng 35–48 phút. Hệ đã hết đời theo ngưỡng thông thường vẫn bay lâu hơn hệ mới dùng cách bám tải (152 so với 135 phút).
   - Lý do: với bám tải, hết chuyến 2 h pin vẫn còn 94%, tức gần 700 Wh mang theo mà không dùng.
   - Cái giá: pin xả sâu tới 67% mỗi chuyến, già nhanh hơn do sạc xả. Tính vào chi phí ở §8.15.
2. **Đổi mức gánh theo mức già (C) gần như không hơn B.** Trả lời câu hỏi 3 của README: với chia tải khi hành trình, **không cần** đổi chiến lược theo mức lão hoá, miễn là có ngưỡng dừng SOC. Chi tiết ở [_rac/2026-12-22_chia_tai_doi_theo_muc_gia](_rac/2026-12-22_chia_tai_doi_theo_muc_gia/GHI_CHU.md).
3. **Giới hạn dòng pin khi có siêu tụ (10S2P)** có đổi theo mức già nhưng ít: tốt nhất là 3,5C khi siêu tụ mới, 4,0C khi siêu tụ già. Giữ cố định 4,0C thì điện áp chỉ kém tối đa 0,09 V/cell so với tốt nhất.
4. **Chia tải không sửa được sụt áp lúc cất cánh.** Pin mất 20% (điện trở +66%) xuống 2,99 V/cell ở cả ba cách. Muốn sửa thì dùng siêu tụ (3,31 V/cell), hoặc bay khi trời ấm (+15 K cho 3,55 V/cell), hoặc thay pin.

Hạn chế: coi như biết đúng mức già; hành trình không gió rối; ngưỡng 3,0 V/cell chưa có số của hãng; pin phải được sạc lại ở mặt đất sau mỗi chuyến; tuổi thọ FC khi giảm tải có một phần do mô hình đếm nhảy bậc ở 240 W mỗi stack (bám tải là 246 W, ngay trên ngưỡng).

### 8.15 Lịch thay linh kiện rẻ nhất mà vẫn bay được (v0.12)

`scripts/lich_thay_linh_kien.py`, kết quả đầy đủ ở `ket_qua/lich_thay_linh_kien.txt` (FC già khi cất 96 µV/ngày), `_61.txt` (61 µV/ngày), và hai file `_sieu_tu.txt` (có siêu tụ). Mô phỏng 20 năm; chuyến 2 h trong gió RAAVEN vừa; cả ba linh kiện già khi cất kho; phần FC già do cất sụt nhiều hơn khi dòng lớn (§6.1). Thay khi chạm ngưỡng đặt trước hoặc khi không còn bay được. Thay cho các bản v0.9–v0.11.

Chi phí mỗi năm (USD, gồm H₂, FC 6.000 USD, không siêu tụ), lịch tốt nhất trong vùng có số đo. Số trước ứng với 61 µV/ngày, số sau với 96:

| Tần suất | Bám tải | FC êm, dự trữ 35% cố định | FC êm, dự trữ 45% cố định | **FC êm, dự trữ theo mức già** |
|---|---|---|---|---|
| 1 chuyến/ngày | 4.280–4.930 | 3.510–5.210 | 3.510–4.430 | **3.450–4.380** |
| 4 chuyến/ngày | 11.550–10.970 | 7.800–8.390 | 8.070–8.470 | **7.800–8.280** |
| 1 chuyến/tuần | 2.300–3.310 | 2.270–4.060 | 2.190–3.250 | **2.190–3.240** |

1. **FC êm vẫn rẻ nhất, với điều kiện dự trữ pin đủ.** So với bám tải: rẻ hơn 11–20% (1 chuyến/ngày), 25–33% (4 chuyến/ngày), 2–5% (1 chuyến/tuần).
2. **Dự trữ 35% cố định là không đủ khi FC đã già do cất kho:** công suất cực đại của FC xuống dưới tải hành trình, nên sau khi chạm mức chừa pin vẫn hụt tiếp tới hết chuyến (§8.18), và pin phải thay sớm hơn nhiều. (Bản v0.12 giải thích nhầm là do hạ cánh.) Ở trường hợp 96 µV/ngày, cách này đắt hơn cả bám tải nếu bay 1 chuyến/ngày hoặc ít hơn.
3. **Dự trữ theo mức già** (mức thấp nhất còn đạt trong 35, 45, 55, 65%) chỉ rẻ hơn mức cố định tốt nhất từng trường hợp 0–2%. Lợi ích chính là không phải biết trước mức nào đúng, và đủ an toàn khi gió mạnh (§8.16). Kết quả này giả thiết biết đúng mức già.
4. **Ngưỡng thay:** FC ở khoảng 120% ngưỡng 10% điện áp (giới hạn vùng có số đo), pin 15–20% dung lượng.
5. **Đính chính về "thay cùng lúc":** bản trước ghi đắt hơn 12–27%, nhưng con số đó so ngưỡng chung chưa tối ưu với ngưỡng riêng đã tối ưu. So cùng ngưỡng thì thay cùng lúc chỉ đắt hơn **1–6%**.
6. **Tắt FC sai cách** làm chi phí tăng 56–71%.
7. **Siêu tụ** tốn thêm khoảng 20–430 USD mỗi năm, và cần dự trữ pin cao hơn vì máy bay nặng hơn.

### 8.16 Bay trong gió (v0.10)

`scripts/bay_trong_gio.py`, kết quả đầy đủ ở [ket_qua/bay_trong_gio.txt](ket_qua/bay_trong_gio.txt). Mô hình gió và động lực học ở §7.1. Ba cách bay: A bám tải; B pin gánh 220 W; **E "FC êm"**: pin gánh 220 W và mọi dao động nhanh hơn 60 s, khi pin xuống tới 0,35 thì FC phát dư để nạp lại.

| Gió (hệ còn mới, chuyến 2 h) | σ công suất đẩy (W) | FC già thêm mỗi chuyến (µV/cell): A / B / E | H₂ (g): A / B / E | SOC thấp nhất: A / B / E |
|---|---|---|---|---|
| Êm | 0 | 16 / 10 / 10 | 94 / 62 / 63 | 0,93 / 0,32 / 0,35 |
| RAAVEN mạnh (đo thật) | 230 | 32 / 32 / **12** | 88 / 62 / 61 | 0,83 / 0,34 / 0,34 |
| BLUECAT5 mạnh (đo thật) | 217 | 30 / 31 / **13** | 89 / 63 / 63 | 0,82 / 0,34 / 0,35 |
| Dryden vừa | 401 | 32 / 33 / **14** | 80 / 62 / 65 | 0,63 / **0,27** / 0,34 |
| Dryden mạnh | 569 | 32 / 32 / **16** | 71 / 60 / 68 | 0,39 / **0,16** / 0,33 |

1. **Gió làm đổi tải trở thành nguyên nhân già chính của FC:** từ 0,2 µV mỗi chuyến khi êm lên 17–21 µV, khoảng 2/3 tổng phần khi chạy. Các kết quả bay êm trước đây (§8.14) đánh giá thiếu phần này.
2. **FC êm giảm khoảng 60% phần già khi chạy**, vẫn giữ được mức tiết kiệm khoảng 30% H₂ của cách pin gánh.
3. **FC êm là cách duy nhất đạt ở mọi mức gió, cả khi nguồn đã già** (FC 100% ngưỡng do chạy, pin mất 15%; nếu do cất kho, xem mục 5). Bám tải hết H₂ khi êm và cạn pin khi rối mạnh; pin gánh cố định không giữ được dự trữ khi có gió.
4. **Phải biết đúng dung lượng pin:** pin đã mất 15% mà hệ thống vẫn tin là mới thì SOC thật xuống 0,23; tin cao hơn 5% thì còn đạt (0,31). Vậy mức già không cần cho việc **chọn mức gánh** (§8.14), nhưng cần cho việc **giữ dự trữ**. Đặt dự trữ theo ước lượng thấp hơn 5% là an toàn.
5. **Khi FC già chủ yếu do cất kho (80%, v0.12), dự trữ 35% không còn đủ:** SOC thấp nhất của FC êm xuống 0,25–0,28 trong gió đo thật. Nguyên nhân: FC chỉ còn phát tối đa khoảng 607 W trên bus trong khi hành trình cần 713 W. Cần dự trữ **45%** với gió đo thật, **55%** với Dryden vừa, **65%** với Dryden mạnh; mỗi 10% tốn thêm khoảng 3–5 g H₂. Bám tải cũng không đạt từ Dryden vừa trở lên. Đây là chỗ mức già của **fuel cell** thật sự phải đổi cách vận hành.

Hạn chế: tác hại của đổi tải dùng quy đổi tương đối của [7] (§6.1, 🔵). Nếu đổi tải không hại FC thì FC êm vẫn rẻ nhất (4.330 so với 4.520 USD mỗi năm của A, §8.15). Bay thẳng, không có rối khi cất và hạ cánh.

### 8.17 Siêu tụ: thử nhiều cách dùng (v0.10)

`scripts/thu_sieu_tu.py`, kết quả đầy đủ ở [ket_qua/thu_sieu_tu.txt](ket_qua/thu_sieu_tu.txt). Đều tính khối lượng siêu tụ; chỉ mục 4 tính khối lượng DC/DC.

| Cách dùng | Kết quả | Đánh giá |
|---|---|---|
| Lọc dao động do gió (2P, 20 s) | Pin quay vòng ít hơn 10–14% trong gió đo thật, 30% khi rối mạnh; tốn thêm 7–9 g H₂; khi rối mạnh không giữ được dự trữ vì máy bay nặng hơn | Không đáng |
| **Cất cánh khi lạnh hoặc pin già** | 5 °C, pin mới: 2,77 → 3,32 V/cell. 15 °C, pin mất 25%: 2,81 → 3,24 V/cell | **Có ích rõ nhất** |
| Thay một phần pin | Pin 24 Ah + 3P (nặng hơn gốc 0,95 kg): đạt cả khi nguồn đã già (3,29 V/cell). Cùng cỡ pin đó mà không có siêu tụ thì không đạt (2,63). Pin 16 Ah trở xuống không đạt | Dùng được, không lợi về khối lượng |
| Khối lượng DC/DC | Tới 0,7 kg vẫn giữ được 3,31 V/cell; 1,4 kg thì siêu tụ cạn sớm, còn 2,92–3,20 V/cell | Ngưỡng khoảng 0,7–1 kg |

1. Giá trị của siêu tụ là **mở rộng điều kiện cất cánh được** (lạnh hơn khoảng 10 K, hoặc pin già hơn), không phải giảm chi phí: tốn thêm khoảng 20–450 USD mỗi năm (§8.15).
2. **Đối thủ thật của siêu tụ là sấy ấm pin trước khi bay:** đưa pin lên 25 °C ở mặt đất cho 3,74 V/cell với pin mới và 3,40 V/cell với pin mất 25% khi trời 5 °C, tốt hơn siêu tụ mà gần như không thêm khối lượng. Ở −5 °C chỉ có cách này dùng được. Siêu tụ còn lợi thế khi không sấy được.
3. Kết quả khi lạnh dựa vào R(T) của [Tr14]; dưới khoảng 0 °C cần số đo trên đúng pack.

### 8.18 Tự đo mức già trước mỗi chuyến (v0.13)

`uavsim/do_muc_gia.py`, `scripts/tu_do_muc_gia.py`; kết quả ở `ket_qua/tu_do_muc_gia_1.txt` đến `_3.txt`.

**Quy trình:**
1. **Pin:** dung lượng Q = điện lượng đã xả của chuyến trước / độ giảm SOC đọc từ điện áp nghỉ.
2. **Fuel cell:** chạy tải cao dưới đất, đọc công suất lớn nhất P_max.
3. **Đặt mức chừa R** từ cân bằng năng lượng (🟡 suy ra). Gọi d = max(P_hành trình − P_max, 0) là phần FC thiếu, E năng lượng pin, T thời gian hành trình, S₁ SOC sau cất cánh, L = 0,30 + biên + phần cần cho hạ cánh:
```
R·(1 − d/220 W) ≥ L + d·T/E − (d/220 W)·S₁,   và R ≥ L
```
4. Nếu R > S₁ thì **không bay**: rút ngắn chuyến hoặc thay linh kiện.

**Sai số cảm biến:**

| Cảm biến dòng | Lệch điểm 0 | Sai hệ số | Nguồn |
|---|---|---|---|
| Hall ±200 A, không chỉnh 0 | ±2,5 A | ±1,2% | 🟢 [ACS758]: ±25 mV ở 10 mV/A (khi lạnh, hoặc trôi theo tuổi) |
| Hall, chỉnh 0 trước bay | ±0,5 A | ±1,2% | 🔵 0,25–1,0: từ dư 0,23 A (🟢 [ACS758]) cộng trôi nhiệt |
| Shunt 75 mV/200 A | ±0,027 A | ±0,6% | 🟢 [INA226] 10 µV, 0,1%; dung sai shunt 0,5% 🔵 |

SOC từ điện áp nghỉ: ±10 mV/cell (🔵 5–20). Công suất FC: ±13% (Hall) hoặc ±5,6% (shunt), gồm 5% độ lệch công suất FC khi môi trường khác điểm chuẩn (🔵, theo khoảng k_amb ở §5.1; đây không phải độ lặp lại do [12] đo).

**Kết quả:** 48 chuyến 2 h ngẫu nhiên, gió đo thật, FC già 40–120% ngưỡng (phần lớn do cất), pin mất 2–18%. Đạt = SOC thật ≥ 0,30. **Chưa xét điện áp:** 4 trong 48 chuyến có pin xuống dưới 3,0 V/cell lúc cất cánh, dù chia tải kiểu nào (§8.20 mục 4).

| Cách đặt mức chừa | Đạt | SOC thấp nhất | H₂ trung bình (g) |
|---|---|---|---|
| Không đo, cố định 35% | 4/48 | 0,15 | 68 |
| Không đo, cố định 45% | 34/48 | 0,22 | 74 |
| Không đo, cố định 55% | 47/48 | 0,28 | 80 |
| Không đo, cố định 65% | 48/48 | 0,35 | 86 |
| Đo bằng Hall không chỉnh 0, biên 5% | 29/48 | 0,15 | 77 |
| Đo bằng Hall chỉnh 0 trước bay, biên 5% | 44/48 | 0,29 | 78 |
| Đo bằng Hall chỉnh 0 trước bay, biên 10% | 46/46 (2 chuyến không cho bay) | 0,33 | 82 |
| **Đo bằng shunt, biên 5%** | **48/48** | 0,32 | **77** |
| Đo đúng tuyệt đối, biên 0% | 47/48 | 0,30 | 73 |

1. **Công thức đúng với mô phỏng:** biết đúng mức già và biên 0% thì SOC thấp nhất rơi vào khoảng 0,30, đúng mục tiêu.
2. **Đo bằng shunt là đủ.** So với chừa cố định 65% (mức cố định duy nhất đạt cả 48 chuyến) tiết kiệm khoảng 10% H₂. Lợi ích có nhưng không lớn; phần thêm được là biết khi nào không nên bay.
3. **Cảm biến Hall phải chỉnh điểm 0 trước mỗi chuyến.** Không chỉnh thì qua 2 h sai tới 5 Ah, dung lượng đo sai tới ±32%, **tệ hơn là không đo** và chừa cố định 55%.
4. **Dung lượng pin cần chính xác hơn công suất FC:** sai số công suất FC ±10% vẫn đạt 48/48, còn sai số điện áp nghỉ ±20 mV/cell bắt đầu có chuyến không đạt.
5. **Gió mạnh cần biên lớn hơn:** Dryden vừa với biên 5% đạt 42/48, với biên 15% đạt cả 46 chuyến được cho bay. Biên nên đặt theo dự báo gió.

Hạn chế: 48/48 chỉ cho phép nói tỉ lệ hỏng dưới khoảng 6% (tin cậy 95%). Giả thiết biết trước độ dài chuyến và tải hành trình trung bình, FC dưới đất và trên không như nhau, và mô hình pin dùng để đo trùng với pin thật ngoài sai số ±10 mV. Chưa có số đo thật.

### 8.19 Kết luận có đứng vững không (v0.14)

`scripts/do_chac.py`; kết quả ở `ket_qua/do_chac_1.txt` đến `_3.txt`. Trung bình hai chuỗi gió đo thật (RAAVEN mạnh, BLUECAT5 mạnh). So **chi phí biên mỗi chuyến** = H₂ + phần FC già thêm khi chạy + phần pin già thêm do sạc xả; phần già khi cất kho giống nhau nên không tính. Giả thiết biết đúng mức già.

Ba cách: **A** bám tải; **E** FC êm, pin gánh 220 W, chừa theo công thức §8.18; **E\*** FC êm, mức gánh P\* tính để pin vừa chạm mức chừa đúng lúc hết hành trình:
```
P* = (S₁ − L)·E / T,   không quá 60% tải hành trình;   chỉ bay nếu P_hành trình − P_max ≤ (S₁ − L)·E / T
```

**1. Hai số đặt tay (220 W và 60 s).** Quét pin gánh 100–400 W và lọc 10–600 s, chuyến 2 h:
- Mọi tổ hợp đều rẻ hơn bám tải: 25–45% khi nguồn mới, 8–22% khi nguồn già. Kết luận không phụ thuộc hai số này. Riêng hàng 400 W khi nguồn già bị loại vì không đạt nhiệm vụ.
- Lọc từ 60 s trở lên gần như như nhau (chênh dưới 4%); lọc 10 s kém rõ.
- Mức gánh tốt nhất giảm khi nguồn già: 220 W khi mới, 150 W khi già.

**2. Độ dài chuyến** (USD mỗi chuyến, A / E / E\*; ✗ = không đạt):

| Hành trình | Nguồn mới | Nguồn già (FC 100% ngưỡng, pin mất 15%) |
|---|---|---|
| 1 h | 3,26 / 1,86 / **1,51** | 2,64 / 1,96 / **1,75** |
| 1,5 h | 4,52 / 2,46 / **2,38** | 3,65 / 2,74 / **2,71** |
| 2 h | 5,77 / 3,29 / **3,27** | 4,66 / 3,85 / **3,72** |
| 2,5 h | ✗ / 4,30 / **4,20** | ✗ / ✗ / **4,73** (sát giới hạn: 102 g H₂, SOC 0,30) |
| 3 h | ✗ / ✗ / ✗ | ✗ / ✗ / ✗ |

- E\* tốt bằng hoặc hơn E ở mọi chuyến đạt, rõ nhất ở chuyến ngắn, và là cách duy nhất bay được 2,5 h khi nguồn già.
- **E\* thay được việc tăng mức chừa theo mức già:** mức chừa giữ khoảng 0,36, còn mức gánh tự giảm khi già (chuyến 2 h: 199 → 172 → 160 W). Khi già tốn ít H₂ hơn E (76 so với 83 g).

**3. Nhiệt độ ngày** (chuyến 2 h):
- **Nóng:** lợi thế của FC êm tăng. Ở 40 °C rẻ hơn bám tải khoảng 50% khi nguồn mới, 28% khi già, vì FC già nhanh hơn khi nóng ([Vi20]). Đây là ngoại suy tuyến tính (f_T ≈ 2,5) từ một cặp đo 20 → 30 °C: [Vi20] không đo trên 30 °C, và hãng chỉ cho hệ đó chạy ở môi trường 5–35 °C.
- **Lạnh (5 °C trở xuống): không cách nào đạt**, vì điện áp pin sập lúc cất cánh. Đây là việc của sấy pin hoặc siêu tụ (§8.17), không phải của cách chia tải.

Hạn chế: mô hình chưa cho công suất FC đổi theo nhiệt độ không khí, nên kết quả ngày nóng chỉ phản ánh tốc độ già. E\* với sai số cảm biến và gió mạnh: xem §8.20. Với chuyến 0,5 h khi nguồn già, E\* không đạt điện áp (2,98 V/cell) vì FC vẫn trừ phần pin gánh cả lúc cất cánh; nên bỏ phần trừ này khi tải lớn (ý 22).

### 8.20 Mức gánh tính theo chuyến khi đo có sai số và gió mạnh (v0.15)

`scripts/tu_do_muc_gia.py 4 | 5 | 6`; kết quả ở `ket_qua/tu_do_muc_gia_4.txt` đến `_6.txt`. Cùng 48 chuyến ngẫu nhiên của §8.18, đo bằng shunt. **E\*v** là E\* (§8.19) nhưng tính lại mức gánh liên tục khi bay: P_gánh = (SOC đọc được − mức chừa)·E / thời gian còn lại. Cả E\* và E\*v cho FC phát hết sức lúc cất cánh. Đạt = SOC thật ≥ 0,30.

| Gió, biên | A (bám tải) | E (gánh 220 W) | E\* (tính trước chuyến) | E\*v (tính lại khi bay) |
|---|---|---|---|---|
| Đo thật, 5% | 48/48, 4,86 USD | 48/48, 3,69 USD | 48/48, 3,58 USD | 48/48, 3,59 USD |
| Dryden vừa, 5% | 35/48 | 42/48, 79 g H₂ | **17/48**, 75 g | 40/48, 75 g |
| Dryden vừa, 15% | – | 46/46, 87 g | 45/46, 80 g | 46/46, 80 g |
| Dryden mạnh, 15% | 0/48 | 46/46, 88 g | 41/46, 84 g | 43/46, 85 g |
| Dryden mạnh, 25% | – | 39/39, 94 g | 39/39, 89 g | 39/39, 89 g |

(Mẫu số nhỏ hơn 48 là do công thức không cho bay. A không có biên nên chỉ ghi một lần cho mỗi loại gió.)

1. **Gió thường: E\* và E\*v đạt như E, rẻ hơn khoảng 3%** và ít H₂ hơn khoảng 6%. Lợi ích nhỏ.
2. **Gió mạnh: E\* không tính lại là kém nhất** trong ba cách FC êm, vì không có gì bù khi gió làm tốn pin hơn kế hoạch. E\*v khá hơn nhưng vẫn cần biên lớn hơn E.
3. **Với cùng lượng H₂ thì E và E\*v gần ngang nhau:** ở Dryden vừa E\*v tốt hơn (46/46 với 80 g, so với 42/48 với 79 g); ở Dryden mạnh E tốt hơn (46/46 với 88 g, so với 39/39 với 89 g nhưng từ chối 9 chuyến). Không cách nào thắng ở mọi loại gió. Đề xuất: **E\*v là mặc định, biên theo dự báo gió**; khi dự báo gió mạnh thì dùng E.
4. **Điện áp cất cánh là giới hạn riêng của pin:** 4/48 chuyến xuống dưới 3,0 V/cell ở mọi cách, kể cả bám tải. Đó là pin mất khoảng 17% dung lượng trở lên ở 15 °C (🟡 nội suy từ §8.15). Quy trình trước bay vì vậy cần thêm bước đo điện trở pin và dự đoán điện áp cất cánh; không đạt thì sấy pin, dùng siêu tụ hoặc thay pin.
5. Cảm biến Hall đã chỉnh điểm 0, biên 5%: E\* đạt 44/48, E\*v 46/48; vẫn cần biên lớn hơn.

### 8.21 Pin đã già thì cất cánh thế nào, khi nào phải thay (v0.16)

`scripts/ban_do_cat_canh.py`, kết quả đầy đủ ở [ket_qua/ban_do_cat_canh.txt](ket_qua/ban_do_cat_canh.txt). FC đã già (100% ngưỡng, 80% do cất). Bảng ghi **pin được phép mất tối đa bao nhiêu % dung lượng** mà cất cánh vẫn trên 3,0 V/cell ("–" = pin mới cũng không đạt):

| Ngoài trời | 0 °C | 5 °C | 10 °C | 15 °C | 20 °C | ≥ 25 °C |
|---|---|---|---|---|---|---|
| Bay luôn | – | – | 5 | 17 | 29 | > 40 |
| Siêu tụ 10S2P | – | 8 | 22 | 35 | > 40 | > 40 |
| Sấy pin tới 25 °C | > 40 | > 40 | > 40 | > 40 | > 40 | > 40 |

1. **Ngưỡng thay pin phụ thuộc nhiệt độ, không phải một con số 20%.** Không có biện pháp nào thì ở 10 °C pin mất 5% đã phải thay, ở 20 °C dùng được tới 29%.
2. **Sấy pin bỏ hẳn giới hạn này**; khi đó pin được thay theo dung lượng (§8.15). Với ngưỡng chặt hơn 3,2 V/cell, sấy cho phép mất 31–35%.
3. **Siêu tụ dời giới hạn xuống khoảng 5–10 °C**, tức cho phép pin mất thêm 17–18 điểm % ở cùng nhiệt độ 10–15 °C. Có ích khi không sấy được; dưới khoảng 5 °C thì không đủ.
4. **Trước khi bay:** đo điện trở pin, dự đoán điện áp cất cánh, bay nếu ≥ 3,0 V + biên. Đo điện trở thấp hơn thật 5 / 10 / 15% thì cần biên 0,10 / 0,15 / 0,30 V (160 trường hợp ngẫu nhiên, không còn chuyến nào sụt dưới 3,0 V).
5. Độ nhạy: nếu điện trở tăng nhanh hơn (4,5% cho mỗi 1% dung lượng mất, thay vì 3,3%) thì ở 15 °C ngưỡng là 12% thay vì 17%.

Hạn chế: R(T) dưới 0 °C là ngoại suy; mức mất trên khoảng 20–30% nằm ngoài vùng có số đo tin cậy (điểm gãy, §6.3); chưa tính khối lượng DC/DC, năng lượng sấy và pin nguội dần khi chờ.

### 8.22 FC già chậm dần thì có nên chuyển sang bám tải không (v0.17)

[Wa19] (xe buýt) kết luận: FC càng già thì tốc độ già càng giảm, nên về cuối đời nên chuyển từ chạy đều sang bám tải. Kết luận này ngược với "FC êm suốt đời", nên phải thử. `scripts/fc_gia_cham_dan.py`; kết quả ở `ket_qua/fc_gia_cham_dan_96.txt` và `_61.txt`.

- **Cách thử:** mức già = D₀·(phần tuyến tính/D₀)^z, giữ nguyên ở D₀ = 67 mV là nơi có số đo. z = 1 là mặc định; z = 0,7 và 0,5 là già chậm dần.
- **z đo được bao nhiêu:** so [Pa21] (760 ngày) với [Zh14] (1660 ngày) cho phần cất kho: 0,43 nếu lấy số sau phục hồi, 0,94 nếu lấy số vừa lấy ra khỏi kho (🟡, hai stack khác hãng). [Pa21] đo sau vài lần chạy phục hồi, nên 0,43 so sánh hợp lý hơn; **già chậm dần là khả năng thật**.

Chi phí mỗi năm (USD, FC già khi cất 96 µV/ngày, thay FC ở 120% trở xuống):

| Tần suất | z | Bám tải suốt đời | FC êm suốt đời | FC êm, từ 50% thì bám tải | FC êm, từ 100% thì bám tải |
|---|---|---|---|---|---|
| 1 chuyến/ngày | 1,0 | 4.930 | **4.380** | 4.620 | 4.430 |
| | 0,5 | 4.670 | **4.200** | 4.540 | 4.300 |
| 4 chuyến/ngày | 1,0 | 10.970 | **8.280** | 9.410 | 8.500 |
| | 0,5 | 10.450 | **8.090** | 9.740 | 8.530 |

1. **FC êm suốt đời rẻ nhất ở mọi tổ hợp trong vùng có số đo** (3 tần suất × 3 giá trị z × 2 tốc độ già khi cất). Mức lợi so với bám tải gần như không đổi theo z.
2. Khi ngoại suy tới 200% ngưỡng, có hai tổ hợp mà chuyển sang bám tải ở 100% rẻ hơn 0,3–0,4%, không đáng kể.
3. **Vì sao khác [Wa19]** (🟡 suy luận): ở UAV này FC êm còn tiết kiệm H₂ nhờ pin nạp dưới đất gánh một phần tải, lợi ích đó không mất khi FC già; và pin rẻ hơn FC nhiều nên để pin gánh dao động luôn có lợi.

Hạn chế: cùng một z cho phần khi chạy và phần khi cất; chỉ so các cách chuyển một lần, chưa phải tối ưu liên tục như quy hoạch động của [Wa19].

### 8.23 "FC êm" còn cách mức tối ưu bao xa (v0.18)

`scripts/so_voi_toi_uu.py`, kết quả đầy đủ ở [ket_qua/so_voi_toi_uu.txt](ket_qua/so_voi_toi_uu.txt). Mốc so sánh là **quy hoạch động (DP) biết trước toàn bộ tải**: trạng thái (SOC, công suất FC bước trước), bước 10 s, tối thiểu H₂ + hao mòn FC + hao mòn pin, SOC ≥ 0,35. Lời giải DP được bay lại trong cùng bộ mô phỏng, tính tiền bằng cùng công thức. Bảng ghi **đắt hơn DP bao nhiêu %**:

| Trường hợp (gió đo thật) | Bám tải | E (gánh 220 W) | E\* (tính trước chuyến) | E\*v (tính lại khi bay) |
|---|---|---|---|---|
| Mới, 2 h | 85–91 | 7–8 | 7 | 7 |
| Già vừa, 2 h | 44–49 | 9 | 6 | 6 |
| Già, 2 h | 28–32 | 7–8 | 4 | 5 |
| Mới, 1 h | 133 | 30 | 5 | 8 |
| Già, 1 h | 60 | 18 | 5 | 6 |

1. **E\* và E\*v chỉ đắt hơn mức tối ưu 4–8% trong gió đo thật, dưới 2% khi bay êm,** dù không biết trước gió.
2. **Phần còn thiếu gần như hoàn toàn do đổi tải của FC:** lượng H₂ bằng nhau (chênh dưới 2 g), chỉ khác FC già thêm 9–12 so với 8–10 µV. DP giữ FC gần như không đổi suốt hành trình. Lọc chậm hơn (120–300 s) thu hẹp được một phần (§8.19).
3. **Gánh cố định 220 W kém rõ ở chuyến ngắn** (18–30%), vì không dùng hết pin.

Hạn chế: DP tối ưu theo bước 10 s, lưới công suất 61 mức, hao mòn pin tuyến tính theo Ah, nên là gần tối ưu chứ không phải cận dưới tuyệt đối. DP không ràng buộc điện áp: ở chuyến 1 h khi nguồn già, nó để pin xuống 2,95 V/cell. Mọi cách đều giả thiết biết đúng mức già.

## 9. Những điểm còn mở

| # | Mục | Trạng thái | Cách giải quyết |
|---|---|---|---|
| 1 | V_OC(SOC) của pack 32 Ah | ⚪ (một phần) | Đã xác định là Tattu 6S HV (LiHV, 4,35 V/cell). Nhà sản xuất không công bố đường V_OC; cần đo hoặc tìm bài có đường V_OC của cell LiHV |
| 2 | Độ cao hành trình | ⚪ | Tham số kịch bản; cần biết nhiệm vụ mục tiêu của nhóm |
| 3 | ~~Định nghĩa chu kỳ chuyển tải trong Chen 2015~~ | **đã giải quyết** | [7] §2: stack 10 kW; một chu kỳ = idle ↔ định mức |
| 4 | ~~Mô hình lão hoá pin sát hơn~~ | đã xét | Bài 10 không dùng được (§6.2); giữ [CA15] |
| 5 | ~~C_D0 cho UAV cánh bằng cỡ này~~ | **đã giải quyết** | Bài 11 cho 0,030–0,062 (trung bình khoảng 0,043) cho 10 UAV có càng và turret; UAV 1 cùng cỡ (25 kg, S = 1 m²) cho 0,052–0,053, gần giá trị suy ra 0,049 (§3) |
| 6 | Công suất quạt theo độ cao: ρ/ρ₀ hay (ρ₀/ρ)² | ⚪ | Cần nguồn đo quạt FC ở áp suất thấp |
| 7 | ~~Hệ số 4,881 µV/h của Q25~~ | **đã xét** | Không có trong [14] và F16; giữ v_mid là siêu tham số 1–6 µV/h |
| 8 | R(T) của pin | 🟡 đã có dạng | E_ct = 65,47 kJ/mol từ [Tr14]; f_ct và E_s là siêu tham số (§5.3). Còn mở: R(SOC) và E_a riêng cho LiHV |
| 9 | Vị trí đặt pin trên Mugin (quyết định h) | ⚪ | Tham số kịch bản; h quét 8–48 W/(m²·K) (§5.3) |
| 10 | Lão hoá pin LiHV: điểm gãy cuối đời, dòng 4–6C lúc cất cánh, cất giữ trên 8 tháng | ⚪ | Phần xả nông và cất giữ đã có mô hình từ số đo (§6.3) |
| 11 | Lão hoá FC hở catốt khi cất kho | 🟡 | Hai stack độc lập khớp nhau ([Pa21] 96, [Zh14] 92 µV/cell/ngày). Còn thiếu: số đo giữa kỳ (có tuyến tính không), stack vừa bay vừa cất, và mức sụt theo dòng ở thời điểm giữa (§6.1) |
| 12 | Giá stack/MEA thay riêng, giá H₂ đóng bình | ⚪ | Chỉ có giá trọn bộ và giá trạm xe (§8.10); cần báo giá |
| 13 | Hiệu suất và khối lượng DC/DC hai chiều 1–2 kW, mạch cân bằng cell; giới hạn dòng pin theo mức lão hoá | ⚪ | §5.4, §8.11. Khối lượng DC/DC có thể quyết định siêu tụ có đáng dùng không |
