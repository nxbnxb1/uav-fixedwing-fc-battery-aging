# Mô hình hệ thống: UAV cánh bằng VTOL lai PEMFC + pin + siêu tụ (phiên bản 1.1)

*24/12/2026. **v1.1:** sửa mô hình pin sau khi đọc trọn bài 30–33, rà soát lại code và chạy lại mọi kết quả.* Thay đổi chính so với v1.0:
- **Sụt áp pin đối chiếu với số đo trên cell khác loại** (NMC 40 Ah, mới và già, [Wg13]): n = 4 thay cho 2; điện trở tăng khi pin gần cạn và gần đầy; tách riêng phần dây nối không già (§5.3).
- **Điện trở pin tăng theo tuổi nhanh hơn** (9,2% cho mỗi 1% dung lượng mất, khoảng 3,3–23%), và giới hạn hạ cánh tính theo **điện trở đo được** thay cho dung lượng (§6.3, §8.6).
- **Quy tắc cho bay mới:** trước mỗi chuyến đoán điện áp cất và hạ cánh từ điện trở pin và nhiệt độ; **pin càng già, trời càng lạnh thì chừa càng nhiều pin**, 35–85%; chừa hết mức mà vẫn chưa đủ thì không bay (§5.5, §8.6, §8.8).
- **Gần hết H₂ thì tắt fuel cell có kiểm soát và bay nốt bằng pin**, áp dụng cho mọi cách bay. v1.0 coi hết H₂ là hỏng, nên đánh giá bám tải quá tệ (§8.11).
- Cách bay đề xuất: fuel cell giữ một mức cả khi cất và hạ cánh nếu điện áp cho phép, chỉnh lại mỗi 30 phút (§5.5, §8.4).
- Hại do đổi tải: thêm hai phép đo khác, gấp khoảng 14 lần và tới khoảng 750 lần mức danh nghĩa của mô hình (§6.1, §8.4).
- Thử thêm điều kiện khó: công suất treo khác dự kiến, phải hạ lần hai, pin đặt chỗ thoáng gió (§8.6, §8.8).
- *Bổ sung cuối ngày 24/12:* đọc trọn bài 37 và đọc lại từ bài gốc mọi nguồn tham số trước đây chỉ do tác tử phụ đọc. Vài chỗ ghi sai đã sửa (§8.11), không hệ số danh nghĩa nào phải đổi. Thêm bốn phép thử: đối chiếu mô hình pin với mô hình của chính tác giả bộ dữ liệu (§6.3), bỏ gió giật ngắn (§8.4), pin sạc tới C/40 hoặc không có điểm gãy (§8.7), và tính sẵn lần hạ cánh thứ hai trong quy tắc cho bay (§8.8e).

***v1.0** (23/12/2026): rà soát toàn bộ mô hình, sửa lõi mô phỏng và chạy lại mọi kết quả.* Thay đổi chính:
- Pin: đường điện áp hở mạch đo trên cell LiHV cùng loại; sụt áp theo Butler–Volmer thay cho tỉ lệ thuận với dòng (§5.2, §5.3); lần sạc lại dưới đất được tính vào số chu kỳ (§6.3).
- Fuel cell: phần già khi cất kho so giữa các bài ở **cùng mức tải** (§6.1); vùng "tải cao" tính theo công suất lớn nhất hiện tại của stack; "sụt 10% điện áp" đo ở dòng định mức.
- Hạ cánh thẳng đứng bay được thật, thay cho 0,6 trọng lượng của Q25 (§4).
- Sửa lỗi bộ lọc của "FC êm"; thêm các cách chia tải chuẩn để so sánh (§5.5); thư viện gió 19 chuyến đo thật (§7.1).

Kết quả tính trước v1.0 đã chuyển vào [_rac/2026-12-23_ket_qua_truoc_v1](_rac/2026-12-23_ket_qua_truoc_v1/GHI_CHU.md), kèm danh sách lỗi. Giới hạn hạ cánh của v1.0 cũng sai, xem [_rac/2026-12-23_gioi_han_ha_canh_v1.0](_rac/2026-12-23_gioi_han_ha_canh_v1.0/GHI_CHU.md). Mã nguồn cũ ở thẻ `v0.18` và `v1.0`.

**Phạm vi:** động học bay 3-DOF chất điểm, hệ nguồn, lão hoá và môi trường.
**Nền tảng:** Mugin EV-350 theo Quintana 2025 (Q25).

**Nhãn** (định nghĩa đầy đủ trong [HUONG_DAN.md](HUONG_DAN.md)):

| Nhãn | Nghĩa |
|---|---|
| 🟢 | Lấy trực tiếp từ bài người viết chính đã tự đọc toàn văn (danh sách ở đầu [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md)); ngoại lệ là mô hình cũ [CA15], [CR06], không dùng cho kết quả nào từ v1.0 |
| 🟡 | Suy ra hoặc hiệu chỉnh từ số liệu có nguồn (có ghi cách tính) |
| 🔵 | Siêu tham số: khoảng giá trị có nguồn ở cả hai đầu, bắt buộc phân tích độ nhạy |
| ⚪ | Chưa xử lý, không được còn trong kết quả cuối |

Mã bài: xem [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md). Các nguồn mới của v0.2 nằm trong mục **E** của tệp đó, ví dụ [NS12] (Nita & Scholz 2012), [R16] (Russell 2016), [CA15] (Cordoba-Arenas 2015).

---

## 0. Sơ đồ tổng thể

```
Kịch bản nhiệm vụ ──► Động học bay (+ gió đo thật, khí quyển) ──► P_load(t)
                                                                     │
        Đo mức già trước chuyến ──► Chia tải, EMS (§5.5) ──► P_fc,ref(t)
                                                                     │
            PEMFC (3×300 W) ── DC/DC ──┐                             │
            Siêu tụ 10S ────── DC/DC ──┼── Bus DC ──► động cơ đẩy + VTOL + điện tử
            Pin LiHV 6S 32 Ah ─────────┘
                    │                          │
          Lão hoá pin: ΔQ, ΔR            Lão hoá FC: ΔV (khi chạy, khi cất), P_max
                    └──── phản hồi về mô hình nguồn (dung lượng, điện trở, điện áp) ────┘
                                               │
                        Còn bay được không? Khi nào thay linh kiện nào? (§8.7)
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
| Nhiệm vụ chuẩn | khởi động 0,75W/30 s → cất cánh 1,25W/10 s → hover 1,0W/10 s → chuyển tiếp 60 s → hành trình 3 h → hạ cánh 0,6W/20 s. Từ v1.0 pha hạ cánh thay bằng động tác bay được (§4); hành trình mặc định của các nghiên cứu là **2 h** | 🟢 Q25 §2.4 |
| Độ cao hành trình | 100 m trên mặt đất trong mọi kết quả từ v1.0 | ⚪ Q25 không nêu. 100 m là **tham số kịch bản**, nằm trong dải 50–500 m mà RAAVEN đo gió (§7.1) |

## 2. Động học bay 3-DOF

**Lựa chọn:** viết cân bằng lực theo **vận tốc tương đối với không khí** (V_a, γ_a, ψ), và cộng gió vào phương trình vị trí.
- **Lý do:** lực khí động phụ thuộc V_a, nên viết theo V_a thì công suất tính đúng khi có gió.
- **Nguồn:** 🟡 suy thẳng từ định luật II Newton cho chất điểm, viết trong hệ gắn với vận tốc tương đối với không khí.
- Phương trình lực lấy từ 🟢 G23 Eq. 1–2.

```
ẋ = V_a cosγ_a cosψ + w_n          ẏ = V_a cosγ_a sinψ + w_e          ḣ = V_a sinγ_a − w_d
V̇_a = (T cosα − D − m g sinγ_a) / m
γ̇_a = [(T sinα + L) cosφ − m g cosγ_a] / (m V_a)
ψ̇   = (T sinα + L) sinφ / (m V_a cosγ_a)
```

- Hạn chế: khi gió đổi theo thời gian hoặc không gian, cân bằng lực theo V_a còn thiếu số hạng đạo hàm của gió. Gió giật chỉ được đưa vào V_a và α trong lực khí động: 🟢 MIL-F-8785C §3.7.5 quy định như vậy, [Ma18] §IV.D gọi đây là cách làm thông dụng.
- **Giới hạn** (🟡 khung của G23 Table 3, thay giá trị vận tốc bằng của EV-350): V_a ∈ [15, 30] m/s; γ ∈ ±20°; φ ∈ ±45°; α ∈ [−5°, 16°]. Riêng ±20° trong G23 là giới hạn của góc chúc ngóc θ = α + γ (Table 3, Eq. 2), không phải của γ; G23 không cho giới hạn riêng cho góc quỹ đạo, nên γ ∈ ±20° là lựa chọn của chúng ta.

**Chế độ dùng cho EMS** (🟡): chuẩn tĩnh cho leo, hạ độ cao và hành trình không gió, như mô tả dưới đây. Hành trình có gió dùng động lực học dọc và bộ điều khiển TECS (§7.1).
- Với quỹ đạo tham chiếu (V_a, γ_a, ψ̇) cho trước, giải đại số ra (T, α, φ), rồi tính P_load.
- Lý do 1: Q25 dựng profile công suất theo đúng cách này, từ phương trình bay và dữ liệu motor–cánh quạt (§2.4).
- Lý do 2: theo [Ma18] §IV.D, với mô hình chất điểm chỉ nên đưa vào gió giật có bước sóng dọc ≥ 60c̄ (máy bay gọn) hoặc ≥ 120 l_T (máy bay có đuôi). Với c̄ = b/AR ≈ 0,29 m và V = 21 m/s, mốc thứ nhất ứng với tần số cập nhật khoảng 2,4 Hz. Phần gió ngắn hơn hai mốc này có làm đổi kết luận không thì xem §8.4. Thang thời gian của EMS là vài giây đến vài giờ, nên bỏ qua động học góc không làm sai P_load đáng kể.
- Muốn kiểm tra phản hồi gió thì tích phân đầy đủ hệ trên.

## 3. Lực khí động

```
L = ½ρV_a²S·C_L,   D = ½ρV_a²S·C_D                        (🟢 G23 Eq. 3)
C_D = C_D0 + K·C_L²,   K = 1/(π e AR)                       (🟢 dạng polar parabol: [We24] Eq. 4; [NS12])
```

Không có số liệu khí động công bố nào cho Mugin (đã tìm, xem [aero] trong tong_quan mục E). Vì vậy dùng **hai siêu tham số** cộng **một ràng buộc hiệu chỉnh**.

| Tham số | Danh nghĩa | Khoảng | Nguồn |
|---|---|---|---|
| e (hệ số Oswald) | 0,70 | 🔵 0,60–0,77 | **0,77**: [NS12] Eq. 39a (e_theo·k_e,F·k_e,D0, Table 3, d_F/b = 0,059). **0,60**: [NS12] Eq. 39b với C_D0 = 0,04. **0,70** (danh nghĩa): công thức Raymer cho cánh thẳng, [NS12] Eq. 32. *Lưu ý:* với đúng C_D0 = 0,049 của mô hình thì Eq. 39b cho 0,55–0,57, thấp hơn mép dưới đã thử. Tính tay: bay 19 thay vì 21 m/s làm công suất đẩy giảm 14% khi e = 0,70, 12% khi e = 0,60 và 11% khi e = 0,55, nên kết luận về bay chậm không đổi |
| η_tot,cr = η_prop·η_motor·η_ESC khi hành trình | 0,60 | 🔵 0,60–0,70 | **0,70**: [We24] §3.2 (VTOL drone CASCADE). **0,60**: η_prop 0,74–0,81 ([Da20], trị số đỉnh của cánh quạt 13×6,5 và 16×8) × η_m+ESC 0,72–0,78 ([R16] Fig. 35, 40, động cơ cỡ nhỏ) = 0,53–0,63. [Ti22] Table 3 cũng dùng 0,75 × 0,80 cho một UAV cánh bằng 13,5 kg (không nêu nguồn, chỉ để đối chiếu). Danh nghĩa 0,60 vì cho C_D0 nằm trong khoảng kiểm chứng độc lập bên dưới |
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
  - [Ti24] Table 1: UAV cánh bằng lai fuel cell + pin 25 kg, AR 13,67, dùng C_D0 = 0,05 và hiệu suất hệ đẩy 0,6, gần với cặp danh nghĩa ở đây. Chỉ là đối chiếu, không phải kiểm chứng, vì bài không nêu cách xác định hai số này.
  - [11] Table 3 (CFD toàn cấu hình, 10 UAV cánh bằng 25–630 kg, có càng và turret): C_D0 = 0,030–0,062, trung bình khoảng 0,043. UAV 1 có cỡ gần nhất (25 kg, S = 1 m², sải 3,3 m, AR 10,9, bay 22,2 m/s, Re 0,5·10⁶), gần như trùng cỡ với EV-350: **C_D0 = 0,052–0,053**. Càng và turret chiếm 36–60% lực cản ký sinh trong [11] (trung bình 47%); chưa rõ EV-350 có mang hai bộ phận này không, nên đây chỉ là đối chiếu về bậc độ lớn. Bài không có cấu hình VTOL và không cho e hay η, nên hai siêu tham số giữ nguyên.
  - Các ô có η_tot = 0,70 và ô η_tot = 0,65, e = 0,77 vượt dải đã chọn. Do đó η_tot gần 0,60–0,65 nhất quán hơn với [We24] và UAV 1. Riêng [11] không loại được η_tot = 0,70, vì 0,058 và 0,062 vẫn nằm trong khoảng 0,030–0,062 của bài.
- Ở đúng điểm hành trình chuẩn, P_load luôn bằng 690 W bất kể (e, η). Hai siêu tham số chỉ ảnh hưởng khi bay **lệch điểm thiết kế** (đổi tốc độ, leo, vòng). Phân tích độ nhạy tập trung vào các pha đó.
- Q25 không nói 690 W đã gồm điện tử hay chưa. Nếu đã gồm khoảng 15–45 W (§4), C_D0 giảm khoảng 2–7%; mức này nằm trong khoảng độ nhạy.

## 4. Công suất yêu cầu

**Pha bay bằng (pusher):**
```
P_prop = T·V_a / η_tot,cr                       (🟡 G23 Eq. 9: P_prop = T·V/(η_prop·η_motor); thêm η_ESC vào η_tot)
```
- Hiệu suất cánh quạt thay đổi theo hệ số tiến J ([Da20]). Ở đây coi η_tot là hằng số.
- Lý do: không có bản đồ hiệu suất của cánh quạt 21″ đang dùng.

**Pha VTOL** (🟢 lý thuyết động lượng + figure of merit, [R16] mục hover):
```
P_VTOL = T^1.5 / (FM·η_m,ESC·√(2ρA))   ⇒   P_VTOL = P_hover·(T/W)^1.5·√(ρ₀/ρ),   P_hover = 2850 W
```
- P_hover lấy từ Q25 Fig. 5 (🟡).
- Kiểm tra (🟡): công suất lý tưởng W^1.5/√(2ρ₀A) = 1874 W, nên FM·η_m,ESC = 0,657.
  - Giá trị này khớp với FM ≈ 0,70–0,75 ([R16] Fig. 42, đo tới 0,72) nhân η_m+ESC ≈ 0,87–0,89 ([MP25] §3.6, Fig. 9: motor T-Motor U8, cánh quạt 26 và 29″, vòng quay cao). Motor nhỏ hơn thì kém hơn: [R16] đo 0,72–0,78; nếu động cơ nâng của EV-350 cũng kém như vậy thì công suất treo sẽ vượt cả đầu trên +10% dưới đây.
  - Như vậy dạng mũ 1,5 của v0.1 nay có cơ sở lý thuyết, không chỉ là fit thực nghiệm.
- **Khoảng dùng khi thử độ nhạy (v1.1): −3 tới +10% quanh 2850 W.** Hai khoảng FM và η ở trên cho −3 tới +7%; đầu trên nới thêm (⚪) cho sai khối lượng và cho việc giữ thăng bằng khi có gió, vì mô phỏng **tính lặng gió ở mọi pha thẳng đứng**: gió giật chỉ tác động lúc hành trình (§7.1).
- Sai số khi tái tạo Q25 Fig. 5:

| Pha | T/W | Đọc từ Fig. 5 | Mô hình | Sai số |
|---|---|---|---|---|
| Khởi động | 0,75 | ≈ 1850 W | 1851 W | 0% |
| Cất cánh | 1,25 | ≈ 4240 W | 3983 W | −6% |
| Hạ cánh | 0,60 | ≈ 1380 W | 1324 W | −4% |

- **Chuyển tiếp** 60 s: công suất giảm dần từ khoảng 2850 W về khoảng 690 W theo hình dạng Q25 Fig. 5b (🟢).

**Hạ cánh thẳng đứng (sửa ở v1.0).**
- Q25 cho hạ cánh ở lực đẩy bằng 0,6 trọng lượng trong 20 s. Động tác này không bay được: gia tốc rơi 0,4g, sau 20 s vận tốc rơi khoảng 78 m/s (🟡 tính tay). Chỉ giữ lại để tái tạo Q25 (`Scenario(ha_canh="Q25")`).
- Từ v1.0: chuyển về treo trong 10 s, công suất tăng đều từ hành trình lên treo; rồi hạ từ 30 m, 1,5 m/s tới độ cao 10 m, giảm dần còn 0,7 m/s ở 5 m và giữ tới đất. Các số này là mặc định của [PX4] v1.15.4 (🟢 `VT_B_TRANS_DUR`, `MPC_Z_V_AUTO_DN`, `MPC_LAND_ALT1/2`, `MPC_LAND_SPEED`). Độ cao bắt đầu hạ 30 m là tham số kịch bản.
- Hạ chậm đều nên lực đẩy bằng trọng lượng, công suất lấy bằng công suất treo 2850 W trong khoảng 25 s (🟡; bỏ qua phần giảm công suất cảm ứng khi hạ, thiên về an toàn).
- Hệ quả: hạ cánh, lúc pin gần cạn, thường là chỗ điện áp pin thấp nhất của cả chuyến. Khi trời rất lạnh, hoặc khi fuel cell còn mới và chừa nhiều pin, thì chỗ giới hạn là lúc cất cánh (§8.6).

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
| Số stack × công suất | 3 × 300 W | 🟢 Q25 §2.5. Q25 không nêu mã. Luận văn của tác giả đầu [QH24] (Bảng 6.1) ghi **Spectronik Protium-300**, 40 cell, cùng mức H₂ 0,3143 g/phút ở 300 W như Q25; stack làm mát bằng quạt, không khí vào thẳng catốt ([Pro300] §2.1) |
| Giới hạn của hãng cho Protium-300 | 24–36 V; không kéo dưới 24 V hoặc quá 300 W; tự ngắt ở 22 V; môi trường 1–40 °C; tăng tải không quá 25 W/s; mỗi 15–30 s tự ngắt khoảng 0,1 s | 🟢 [Pro300] §2.1, §3.3. **Mô hình chưa áp giới hạn 24 V:** stack già (x = 1,2) chạy hết sức thì xuống 21,4 V. Áp giới hạn này thì công suất lớn nhất của ba stack trên bus là 793 W (mới) và 500 W (già), thay cho 808 và 616 W (`ket_qua/kiem_bao_cao_48v_1.txt`) |
| η_dc | 0,97 (873/900) | 🟡 Q25 §2.7 |
| Số cell mỗi stack | 40 | 🟢 Q25 Eq. 3 |
| H₂ mang theo | 104 g | 🟢 Q25 Table 5 |
| P_aux,fc mỗi stack (quạt, van purge, bộ điều khiển) | 🔵 10–30 W, danh nghĩa 10 W | **10 W**: mức tối thiểu đo không tải, Q25 §2.5. **30 W**: tỉ lệ 10% công suất danh định theo H-500 (36,5 W khi stack ở 23 °C tới 52 W ở 65 °C, trên 500 W; [Om21] §2.2; [Do24] §2). Áp tỉ lệ này cho stack 300 W là giả thiết, nên để ở dạng siêu tham số |
| H₂ tổn thất do purge / ngắn mạch | 🔵 0–5,6% | **0%**: Q25 không tính. **5,6%**: [DBF26] §5, Fig. 19, mô phỏng một chuyến 25 phút với stack hở catốt 1 kW (riêng xả khí 4,8%, phần còn lại do ngắn mạch). Tác giả ghi rõ con số này **chưa kiểm chứng đủ** vì lưu lượng kế bị trôi. Bài này có dẫn lại một phép đo trên stack 500 W cho thấy tổn thất có thể cao hơn nữa; bài gốc của phép đo đó chưa đọc nên không dùng số |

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
I_eff = I·(p₀/p_amb)^γ,   V_st = V_st,0(I_eff),   γ ∈ [1; 2], danh nghĩa 1
```
- **γ = 1:** [13] Eq. 5 và 7 (Butler–Volmer, i₀ ∝ p_O2 với y = 1). Với dạng Tafel, nhân dòng với p₀/p cho kết quả **đúng hoàn toàn** cho tổn thất kích hoạt. [At17] Fig. 12 ủng hộ cách này: nhân trục dòng với p₀/p thì các đường đo từ 243 tới 3239 m gần như trùng nhau, phần lệch còn lại là do nhiệt độ.
- **γ = 2:** khi giảm áp từ 101 xuống 70 kPa, mặt đáp ứng ANOVA của [13] (Fig. 2, tại 50 Ω và 9,5 SLPM) cho mức giảm 0,035 V/cell (suy ra từ 15,4 → 14,6 V, 23 cell; bài in nhầm "0,35"). Mức này gấp khoảng 2 lần mức [13] nêu khi giảm cùng áp riêng phần O₂ (33%) bằng nồng độ (15,4 → 15,0 V; 0,017 V/cell), nên đặt đầu trên bằng 2 (🟡; trước v1.0 là 1,8, tính từ một con số không có trong bài). Phần dư được tác giả quy cho khuếch tán Knudsen trong lớp xúc tác. Đầu khoảng này độ tin cậy thấp: chỉ một điểm, ở khoảng 24 mA/cm², trên stack thụ động nhỏ; chính [13] ghi chênh lệch giữa ảnh hưởng của áp suất và của nồng độ còn nằm trong sai số thí nghiệm (tr. 442), nên số liệu này chưa loại trừ γ = 1.
- **Hạn chế:** cách nhân này áp cả lên tổn thất ohm, trong khi [13] coi R_cell không phụ thuộc áp suất. Vì vậy ở dòng cao, mô hình có thể phạt quá tay.
- **Độ lớn:** ở 1000 m, p₀/p = 1,13. [13] cho khoảng 1,6% điện áp (ước tính từ ANOVA). Trong vùng 100–1000 m, ảnh hưởng của áp suất nhỏ hơn mức chênh công suất net 4,1–5,3% giữa RH 9% và 75% ở 35 °C ([12] Table 3, đã gồm quạt). Nhưng từ 0 đến 25 °C các điều kiện của [12] chỉ lệch nhau khoảng 1% ở 9 A (đọc từ Fig. 6a), nhỏ hơn ảnh hưởng của áp suất ở 1000 m.

**Nhiệt độ và độ ẩm môi trường** (🔵 [12], stack open-cathode H3 Dynamics 250 W, 37 cell, đo ở 0–35 °C, RH 9–81%):
- **Hệ số nhân công suất net k_amb ∈ [0,97; 1,02]**, danh nghĩa 1 (điểm chuẩn 25 °C, RH 50%). Đây là mức [12] đo được ở 9 A so với điểm chuẩn (khoảng 252 W, đọc từ Fig. 6a) (🟡; trước v1.0 dùng khoảng rộng gấp đôi).
  - Ở dòng định mức, công suất net dao động 244–257 W (suy ra từ V_cell ở [12] Table 4; khớp mức chênh 13,03 W = 5,34% ở Table 3).
  - Đầu dưới ứng với 35 °C khô (RH 9%), đầu trên với 35 °C ẩm (RH 75%).
  - Ở 12 °C, RH 36% và 81% cho hiệu năng gần như nhau (khoảng RH thử hẹp hơn ở 35 °C). Ở 0 °C và 25 °C chỉ thử một mức RH nên không có số liệu.
- **Quạt:** [12] Eq. 3: P_fan = 0,415 + 28,23·PWM^2,391 W, tối đa khoảng 28,6 W.
  - Ở 0 °C và 12 °C quạt tốn < 2 W; ở 25 °C tốn < 5 W (khoảng 3,6 W tại 9 A, đọc từ Fig. 7a); ở 35 °C và 9 A tốn 12–15 W, tức 4,5–5,9% công suất thô (Fig. 7a).
  - Giá trị này nằm trong khoảng siêu tham số P_aux,fc = 10–30 W ở bảng trên. Mức tối thiểu 10 W của Q25 còn gồm bộ điều khiển và van. Mức chênh công suất net của [12] đã gồm quạt, nên không vừa giảm k_amb vừa tăng P_aux,fc cho cùng một ngày nóng.
- **Loại cell khác có thể nhạy với nhiệt độ hơn nhiều:** [At17] đo một cell đơn dạng màng mỏng 10,9 cm², thổi gió 15,4 m/s: công suất lớn nhất 2,73 W ở 5 °C nhưng chỉ 1,30 W ở 55 °C, vì màng bị khô. Stack có điều khiển quạt của [12] không như vậy. k_amb ở trên vì thế chỉ đúng cho stack có quạt điều nhiệt.
- **Mâu thuẫn chưa giải quyết** (⚪): [DBF26] Eq. 16 cho P_fan ∝ ρ/ρ₀ ở **cùng tốc độ quạt**. Nhưng để giữ cùng lưu lượng khối làm mát, quạt phải quay nhanh hơn khi không khí loãng hơn; theo định luật đồng dạng của quạt, P_fan ∝ (ρ₀/ρ)², tức ×1,22 ở 1000 m. Kết luận này là tính toán của chúng ta, không có trong bài nào đã đọc. Ảnh hưởng chỉ đáng kể khi trời nóng, vì ở ≤ 25 °C quạt tốn < 5 W.
- **Nhiệt độ stack ở tải cao:** 40–45 °C ([12] Fig. 8a). Dùng nếu cần mô hình nhiệt.

### 5.2 Pin LiPo 6S1P

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Điện áp danh định / dung lượng / năng lượng | 22,8 V / 32 Ah / 729,6 Wh | 🟢 Q25 §2.6 |
| Pack cụ thể | Tattu 6S1P HV 32000 mAh 22,8 V 10C | 🟡 Q25 không nêu hãng. Đây là pack duy nhất tìm được khớp đúng cả bốn số 6S / 22,8 V / 32 Ah / 729,6 Wh ([Tat]) |
| Khối lượng / kích thước | 3420 g; 218 × 121 × 63 mm | 🟢 [Tat]. Một trang bán lẻ ghi 3575 g, nhưng trang đó không mở được nên không dùng |
| Điện áp sạc tối đa | 4,35 V/cell (LiHV), tức 26,1 V | 🟢 [Tat] (dòng Tattu HV) |
| C-rate liên tục | 10C | 🟢 [Tat]. Nhà sản xuất không công bố điện trở trong và giới hạn nhiệt độ |
| SOC ban đầu | 100% | 🟢 Q25 Table 5 |
| Cấu trúc mô hình | Điện áp hở mạch theo SOC, trừ sụt áp phụ thuộc dòng và nhiệt độ (§5.3) | Dạng V_OC(SOC) trừ sụt áp: 🟢 G23 Eq. 6. Phần nối tiếp không đổi theo SOC, phần chuyển điện tích tăng khi SOC dưới 50% hoặc trên 70% (§5.3); chung cho sạc và xả: 🟡 đơn giản hoá của chúng ta. G23 dùng R phụ thuộc SOC và tách R_dis (xả), R_chg (sạc) (Eq. 6, Fig. 5b). |

```
SOC(t) = SOC₀ − ∫ η_bat·i_bat dτ / Q(t)                  (🟢 Q25 Eq. 6; η = 1 khi xả, 0,95 khi sạc)
V_bat = 6·v_OC(SOC) − ΔV(I_bat, T, SOC)                  (ΔV: §5.3; dòng nhỏ thì ΔV ≈ R_pack·I_bat)
```

- **v_OC(SOC) mỗi cell** (🟢 đo, [Me25], v1.0): bảng `OCV_LIHV` trong `uavsim/battery.py`, bước SOC 5%.
  - Lấy từ đường xả 0,1C ở khoảng 26 °C của cell Melasta SLPBA842124HV: LCO/graphite dạng túi, 6,5 Ah, sạc 4,35 V. Cộng lại sụt áp I·R 4 mV. Đây là cell **cùng hoá học, cùng kiểu vỏ, cùng điện áp sạc** với pack Tattu, khác hãng và khác cỡ.
  - Đối chiếu: đường ngoại suy về dòng 0 từ cell LCO 4,4 V của CALCE lệch trung bình +21 mV, lớn nhất 61 mV ở SOC 0,1–1 (`ket_qua/khop_dien_ap_pin.txt`).
  - Trước v1.0 dùng [CR06] Eq. 2 (LiPo thường, tối đa 4,10 V): thấp hơn trung bình 0,08 V/cell ở SOC 0,3–1 và 0,23 V khi đầy. Chỉ còn dùng để tái tạo Q25 (`bat.ocv = "CR06"`).
- **R_pack** của pack mới, định nghĩa ở 25 °C, SOC 50%, dòng nhỏ, gần ổn định (dòng kéo dài từ 30 s trở lên như lúc hạ cánh). Danh nghĩa **12 mΩ = 10,7 của sáu cell + 1,3 của dây và đầu nối** (sửa ở v1.1):
  - **Phần cell, 🔵 9–26 mΩ, danh nghĩa 10,7:** cell LiHV cùng loại [Me25] xả liên tục 1C ở SOC 30–40% cho 7,6 mΩ mỗi cell 6,5 Ah, tức 9,3 mΩ cho sáu cell 32 Ah (quy theo tỉ lệ 1/Q). Lúc đo cell ở 28–30 °C; quy về 25 °C và SOC 50% bằng công thức §5.3 thì được 10,7 (từ số đo ở 2C: 10,1). Xung 10 s từ trạng thái đầy cho 7,0 mΩ; quy về cùng 25 °C, SOC 50% thì chỉ bằng 0,59–0,70 lần mức gần ổn định (`ket_qua/khop_dien_ap_pin.txt` mục C).
  - Đầu trên 26 mΩ: cell LiPo 22 Ah của [Tor] có 6,4 mΩ (xung 9 s); quy về 32 Ah rồi nhân 6. Nếu quy tiếp ra mức gần ổn định thì còn cao hơn, nhưng cell đó không phải loại xả dòng cao như pack 10C ở đây.
  - **Phần dây, 🔵 0,5–3 mΩ, danh nghĩa 1,3** (🟡 tính tay): hai dây đồng 8 AWG (2,1 mΩ/m) dài 0,25 m là 1,05 mΩ, cộng đầu nối và mối hàn. Nhà sản xuất không công bố chiều dài dây và loại đầu nối.
  - Đối chiếu: pack 4S 10 Ah đo được 20,7 mΩ ([DN23] Table 2), quy về 6S 32 Ah là **10 mΩ**; pack 6S2P của NASA có R0 = 17,3 mΩ ([Ho24] Table 8), dung lượng khoảng 22–26 Ah, quy về 32 Ah là **12–14 mΩ**. Hai nguồn độc lập này nằm sát trị danh nghĩa, nhưng chỉ số của [DN23] là đo trực tiếp; R0 của [Ho24] là tham số khớp từ mô hình, và dung lượng pack do đề tài suy ra. *Đính chính 24/12/2026: trước đây ghi pack này 43 Ah và 23 mΩ; 43 Ah là tổng lithium của mô hình điện hoá, còn SOC đầy chỉ bằng 0,6 lần số đó ([Ho24] Eq. 8, A.31).* Cả hai pack đều là LiPo thường, và [DN23] chỉ thử tới 0,8C.
  - Quy đổi theo 1/Q là giả thiết, nên để ở dạng siêu tham số.
- **Giới hạn SOC_min** (🔵 0,30–0,40):
  - **0,30**: [Ku18] dùng cho UAV cánh bằng Edge 540: SOC lúc **bắt đầu** hạ cánh, để còn đủ ít nhất hai lần bay lại (missed approach) mà không quá dòng, quá nhiệt; xác định bằng thử dưới đất và phán đoán kỹ thuật (tr. 2). **Hạn chế:** Edge 540 hạ cánh trên đường băng; với hạ cánh thẳng đứng thì mức này chưa chắc đủ cho lần hạ thứ hai, vì thứ hết trước là điện áp chứ không phải năng lượng (§8.6). Trong mọi kết quả từ v1.0, "SOC ≥ 0,30" là mức lúc bắt đầu hạ cánh, không phải lúc chạm đất.
  - **0,40**: G23 (Table 3; Sec. 4.2, Eq. 24).
  - SOC_max = 0,9 (🟢 G23) khi pin được sạc từ FC trong lúc bay. Khoảng [0,4; 0,9] của G23 là ràng buộc an toàn tự đặt trong bài toán EMS cho pack Li-ion 80 V 20 Ah, bài không nêu lý do hay thử nghiệm; đây không phải giới hạn đo được cho pack 6S LiHV.
- **Ngưỡng điện áp 3,0 V/cell** (🔵 3,0–3,2): bằng điện áp ngắt khi xả của cell LiHV cùng loại trong bộ số đo [Me25] (đường xả dừng ở 3,0 V). Đây là ngưỡng **do đề tài đặt**, không phải mức hư hỏng đo được; hãng pin và bộ điều tốc có thể đòi cao hơn, nên §8.6 có cả ngưỡng cho bay (3,15 lúc hạ, 3,20 lúc cất) và mức 3,2 V. Cũng chưa kiểm được là động cơ nâng còn đủ lực khi pack chỉ còn 18 V.
- **Nhiệt độ pin:** dùng mô hình nhiệt ở §5.3 (`batt.on = True`); tắt đi (`batt.on = False`) để tái tạo Q25, vốn giả thiết 25 °C.

### 5.3 Sụt áp và nhiệt của pin (`uavsim/battery.py`)

**Lý do cần:** lão hoá pin trong [CA15] phụ thuộc nhiệt độ theo Arrhenius, nhưng Q25 và K26 đều cố định 25 °C, còn G23 không có mô hình nhiệt pin và không cho biết giá trị T_c dùng trong Eq. 7. Tính từ E_a của [CA15] (🟡): pin nóng thêm 5 K làm tốc độ mất dung lượng tăng khoảng 16% và tốc độ tăng điện trở tăng khoảng 41%.

**Dạng mô hình: một khối nhiệt (lumped)** (🟢 [Al18]; số hạng nhiệt thuận nghịch theo [Sp23]):
```
m·c_p·dT/dt = I·ΔV(I, T) − I·T·n_s·(dU/dT) − h·A·(T − T_amb)      (I > 0 khi xả)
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
| h trong thân, ít gió | 🔵 8–18 W/(m²·K), danh nghĩa 8 | **8,09**: đối lưu tự nhiên, đã tách bức xạ ([Al18] §7.1); nếu gộp cả bức xạ thì cùng phép đo đó cho **13,0**, nên trị số danh nghĩa làm pin nguội hơi chậm, có lợi cho lúc hạ cánh khi trời lạnh. **18**: buồng có thông gió ([Sp23] §3.1). Lấy h = 18 thay cho 8 thì điện trở pack cho phép giảm 3–4 mΩ (§8.6) |
| h khi có luồng gió cưỡng bức | ≈ 48 W/(m²·K) | 🟢 [Al18] §7.2 (có quạt). Dùng nếu pack đặt ở chỗ có luồng gió cánh quạt. Vị trí pin trên Mugin là **tham số kịch bản** |
| dU/dT mỗi cell | 🔵 −1,0 đến +0,3 mV/K theo SOC | 🟢 [Sp23] §4.1, Fig. 4 (cell pouch LCO 6,55 Ah): âm mạnh ở SOC thấp, khoảng 0 quanh 60%, dương ở 70–80% |
| ΔV(I, T), sụt áp | công thức Butler–Volmer bên dưới bảng; T_ref = 298,15 K | R0 là điện trở pack ở 25 °C của §5.2 |
| E_ct (điện trở chuyển điện tích) | 65,47 kJ/mol, 🔵 50–70 | 🟢 [Tr14] Eq. 1, §4.1: fit Arrhenius R² = 0,999, cell pouch LiPo Kokam 4,8 Ah, 50% SOC, −13 đến 55 °C. [Wg13] trên cell 40 Ah: tác giả ghi 50–60; tự khớp trên −10…25 °C được 68 (mới), 60 và 56 (đã già), và 70 cho cell mới khi đặt n = 4 (🟡) |
| E_s (điện trở nối tiếp) | 9,7 kJ/mol, 🔵 5–15 | 🟡 [Tr14] không in E_s. Đọc từ Fig. 9: R_s ≈ 2,83 mΩ ở −13 °C, 1,60 ở 25 °C, 1,33 ở 55 °C, tức **9,7 trong đoạn lạnh** (−13…25 °C) và 5,0 trong đoạn nóng. Dùng đoạn lạnh vì đó là chỗ quyết định lúc hạ cánh. [Wg13] Fig. 8: 5 (cell mới), 9 và 15 (cell già) |
| f_dây (phần dây, mối hàn, đầu nối trong R0 của pack mới) | 1,3 / 12 = 0,11; 🔵 0,5–3 mΩ | 🟡 §5.2. Phần này không già và coi như không đổi theo nhiệt độ |
| f_ct (tỉ phần R_ct trong điện trở **cell** ở 25 °C) | 🔵 0,37–0,79, danh nghĩa 0,50 | 🟡 Số đo trên bốn cell, với n = 4: [Wg13] 0,42 (mới) và 0,55 (già); [DOE] 0,37; [Me25] 0,59 sau khi trừ phần cell tự ấm lên; [Tr14] Fig. 9: 0,79 |
| n (Butler–Volmer) | 🔵 3–5,5, danh nghĩa 4 (v1.0: 2) | 🟡 v_T = n·2RT/F, khớp số đo: [Wg13] 4,5 (cell mới) và 5,2 (cell già); [DOE] khoảng 3 khi đặt E_ct = 65 kJ/mol. Hai điện cực nối tiếp với hệ số chuyển 0,5 cho n = 2; n lớn hơn có thể do lớp bề mặt điện cực hoặc do điện cực xốp; ở đây n chỉ là hệ số khớp, không gán ý nghĩa vật lý |
| k_SOC (R_ct tăng khi pin gần cạn) | 🔵 0,10–0,27, danh nghĩa 0,18 | 🟡 Tự tính từ [Wg13] Fig. 8, 9, 11 (ba cell, −10 và 25 °C): so với SOC 50%, R_ct cao hơn 10–27% ở SOC 30%, 24–60% ở 20%, 47–112% ở 10%. Tăng theo bình phương với cùng một hệ số cho 18 / 40 / 72%, đúng trung bình đo được (18 / 41 / 75%); bản tuyến tính trước đó chỉ cho 27 và 36% ở hai mức thấp. |
| k_cao (R_ct tăng khi pin gần đầy) | 🔵 0–0,86, danh nghĩa 0,38 | 🟡 cùng nguồn: từ SOC 70% trở lên R_ct tăng, trung bình +16% ở 90% và +38% ở 100%; cell mới gần 0 (−2 và +17%), cell già lúc −10 °C tới +86%. Tính theo bình phương của (SOC − 70%)/30%: cho 17 và 38%. Chỉ ảnh hưởng lúc cất cánh; quan trọng khi pin được giữ ấm trong lúc bay, vì khi đó chỗ giới hạn là lúc cất cánh |
| T_amb | từ khí quyển §7 (+ dT ngày nóng/lạnh) | 🟢 [US76] |

**Sụt áp theo dòng, nhiệt độ, mức sạc và tuổi (sửa ở v1.0, kiểm và chỉnh lại ở v1.1):**
```
ΔV(I, T) = I·[R_dây + R_s(T)] + 6·v_T·asinh( I·R_ct(T, SOC) / (6·v_T) ),      v_T = n·2RT/F
R_dây    = f_dây·R0                                            không già
R_cell   = (1 − f_dây)·R0·(1 + ΔR/100)                         ΔR: % điện trở cell tăng theo tuổi (§6.3)
R_s(T)   = (1 − f_ct)·R_cell·e^{(E_s/R_g)(1/T − 1/T_ref)}
R_ct     = f_ct·R_cell·e^{(E_ct/R_g)(1/T − 1/T_ref)}·[1 + k_SOC·(max(0,5 − SOC; 0)/0,2)² + k_cao·(max(SOC − 0,7; 0)/0,3)²]
```
- **Vì sao không tỉ lệ thuận với dòng:** [Tr14] đo R_ct bằng EIS không tải, tức ở dòng gần 0; ở 4–6C sụt áp chỉ tăng theo logarit của dòng. Dùng tỉ lệ thuận phóng đại sụt áp nhiều lần khi trời lạnh.
- **Phần sụt áp hình thành chậm** (v1.1, `f_cham`, `tau_cham`; mặc định tắt): công thức trên cho ngay toàn bộ sụt áp như sau khoảng 30 s xả, tức thiên về an toàn cho đỉnh tải 10 s lúc cất cánh. Pin thật sụt từ từ, nên điện trở đọc được lúc cất cánh thấp hơn lúc hạ cánh. Khi thử quy tắc cho bay (§8.8 phần 6–7), mỗi pin "thật" có thêm một phần chậm 0–50% với hằng số thời gian 10–40 s (🔵). Hai khoảng này cho điện trở ở giây 10 bằng 0,78–1 lần ở giây 30; số đo trên cell LiHV cùng loại [Me25] là 0,73 / 0,75 / 0,86 / 0,93 ở 1 / 2 / 5 / 9C (`ket_qua/khop_dien_ap_pin.txt` mục C), mà lúc cất, hạ cánh pin chạy khoảng 4–5C.
- **Đối chiếu với cell khác, mới và già (v1.1):** [Wg13] đo xung 10 s tới 4,25C ở 0, 10, 25 °C trên cell NMC 40 Ah, một cell mới và một cell đã mất 10% dung lượng (điện trở gấp 3,4 cell mới). Dạng công thức có từ v1.0, khi chưa đọc bài này. Với mỗi cell, R_s lấy thẳng từ EIS của bài, chỉ khớp R_ct ở 25 °C và E_ct; giá trị danh nghĩa n = 4 thì chọn theo bài này và [DOE], nên đây không phải kiểm chứng độc lập cho n. Kết quả (`ket_qua/khop_dien_ap_pin.txt` mục D):

| | Cell mới | Cell già |
|---|---|---|
| Lệch RMS trên mọi điểm: n = 4 / 4,5 | 2,8% / 2,0% | 5,0% / 3,8% |
| Lệch RMS, n = 2 (v1.0) | 14% | 15% |
| Biết điện trở ở 0,25C, đoán ở dòng lớn nhất, 0 / 10 °C: n = 4 | −8% / −4% | −17% / −7% |
| ... n = 4,5 | −3% / −1% | −13% / −3% |
| ... n = 2 | −33% / −21% | −35% / −26% |
| Điện trở dòng nhỏ ở −10 / 0 / 10 °C so với 25 °C: đo | 13,0 / 4,8 / 2,1 lần | 12,0 / 5,1 / 2,4 lần |
| ... mô hình, với E_s, E_ct đo trên cell LiPo khác [Tr14] và tỉ phần chuyển điện tích của chính cell (0,32; 0,54) | 11,8 / 4,5 / 2,1 lần | 18,8 / 6,7 / 2,7 lần |

  - **v1.0 đoán thiếu sụt áp khoảng một phần ba khi trời lạnh**, và mọi giới hạn hạ cánh khi lạnh của v1.0 đều quá lạc quan (§8.6, §8.11).
  - Với n = 4, từ điện trở dòng nhỏ đoán lên dòng lớn ở 0–10 °C thì cell già vẫn bị đoán thiếu 7–17%. Ngược lại, từ 25 °C đoán xuống 0 °C ở dòng nhỏ thì cell già bị đoán thừa khoảng 30%. Hai chiều lệch này là lý do phải có biên khi dùng điện trở đo ở 25 °C để cho bay lúc trời lạnh (§8.8).
  - Điện trở xung của bài đã loại phần khuếch tán; hạ cánh kéo dài 25–35 s thì có thêm phần đó.
- **Trên cell LCO:** 12 điều kiện của CALCE (cell 4,4 V, 10–60 °C, 0,7–2C, sụt áp sau 120 s): dạng tỉ lệ thuận lệch RMS **30,6 mV**, Butler–Volmer **9–10 mV** dù n bằng bao nhiêu, miễn E_ct được tự do. Nhưng với n = 1 và 2 thì E_ct phải là 143 và 88 kJ/mol, trái với số đo bằng EIS (56–68); đặt E_ct = 65 thì n = 3 khớp tốt nhất (9,0 mV; n = 2: 15,2; n = 4,5: 13,8).
- **Trên cell LiHV** [Me25]: điện trở 10 s giảm đều từ 5,75 mΩ (1C) xuống 5,07 mΩ (9C). n từ 1 tới 6 đều khớp trong 0,05 mΩ nên cell này không giúp chọn n, chỉ giúp chọn R0 và f_ct.
- [HP25] đo xung C/2–8C ở 5, 25, 40 °C trên 12 cell công suất cao (Molicel P42A, NMC, hình trụ) cũng thấy điện trở xung giảm khi dòng tăng, và cao nhất ở 5 °C (Fig. 7). Chỉ dùng làm bằng chứng cho dạng, không lấy số.
- **Còn thiếu:** số đo ở dòng cao khi lạnh trên đúng cell LiHV; [Wg13] là NMC. Vì vậy điện trở cell, điện trở dây, f_ct, n, E_ct, E_s, k_SOC, k_cao đều là siêu tham số khi tính giới hạn hạ cánh (§8.6, phần 2).

**Độ lớn** (🟡): hằng số thời gian m·c_p/(h·A) ≈ 4900 s, nên các pha thẳng đứng gần như **đoạn nhiệt**, còn trong 2 h hành trình pin nguội dần về nhiệt độ không khí. Vì vậy sấy pin trước khi cất cánh giúp lúc cất cánh nhưng mất dần tác dụng lúc hạ cánh, trừ khi bọc cách nhiệt (§8.6).

**Hạn chế:**
- Chưa có bài nào kiểm chứng mô hình nhiệt của **pack LiPo UAV trong lúc bay**.
  - [Ho24] §8.1 bay thật hai UAV tám cánh quạt: ngày ấm pin đi từ khoảng 31 lên 43 °C; ngày dưới 21 °C thì mô hình không xét nhiệt độ đoán điện áp cao hơn thực tế. Đúng chiều với mô hình ở đây, nhưng bài không cho đủ số để so.
- Các giá trị h đo trên cell trong phòng thí nghiệm, không đo trên UAV, nên để ở dạng siêu tham số.
- Mô hình nhiệt của FC: v0.4 chưa thêm. [12] Fig. 8a cho stack ở 40–45 °C khi tải cao; hệ số lão hoá của [7] không có phần phụ thuộc nhiệt độ.

### 5.4 Siêu tụ (`uavsim/supercap.py`, mặc định tắt)

Đề tài có siêu tụ (quyết định 21/12/2026). Máy bay gốc của [Q25] không có siêu tụ, nên đây là **thay đổi thiết kế** so với [Q25]. Phần cất, hạ cánh (§8.6) so cả hai cấu hình có và không có siêu tụ, tính cả khối lượng thêm; các phần khác chạy không có siêu tụ.

**Siêu tụ làm được gì:** cất cánh cần khoảng 4 kW trong 10 s; hạ cánh khoảng 2,9 kW trong 25 s, tức khoảng 20 Wh, đúng lúc pin gần cạn. Một kg cell BCAP0350 cho khoảng 3,9 Wh dùng được (🟡 ½·350·(2,52² − 1,26²) J trên 60 g, chưa trừ tổn hao). Vì vậy siêu tụ chỉ **cắt đỉnh** chứ không thay pin được. Đồng thời mỗi kg thêm làm công suất treo tăng khoảng 194 W (🟡 đạo hàm của P ∝ m^1,5 tại 22 kg). Có đáng mang theo hay không là kết quả tính ở §8.6.

**Chọn cell: Maxwell BCAP0350 (2,7 V, 350 F), dòng BC.**

Lý do (theo thứ tự quan trọng):
1. **Có mô hình lão hoá đủ toán, thực nghiệm, kết quả cho đúng công nghệ này.** [Kv15] fit luật lão hoá trên 23 thử nghiệm lưu kho của nhiều phòng thí nghiệm trên cell Maxwell 350 / 2600 / 3000 F (Table I; R² = 96%), và mô hình chu kỳ có dòng hiệu dụng trên 8 thử nghiệm (R² = 71%). Đây là bộ dữ liệu lão hoá siêu tụ có nguồn đầy đủ nhất đã đọc được. Hãng khác (Skeleton, LICAP, tụ lai lithium) chưa có nghiên cứu lão hoá đã đọc toàn văn.
2. **Cỡ cell phải nhỏ.** Cell 3000 F chứa khoảng 3 Wh nhưng nặng khoảng 0,5 kg; chuỗi 10 cell để đạt điện áp bus sẽ nặng khoảng 5 kg, quá nặng cho UAV 22 kg. Dùng ít cell lớn qua DC/DC hạ áp thì dòng rất lớn (1,2 kW ở 1,35 V là gần 900 A). Cell 350 F (60 g) cho phép chuỗi 10 cell nhẹ.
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
- 10S giữ ở 25,2 V → 2,52 V/cell, thấp hơn định mức 0,18 V. Theo [Kv15] (V₀ = 89 mV) tuổi thọ lưu kho gấp khoảng 4 lần so với giữ ở 2,7 V.
- Nối thẳng song song với pin (thụ động) thì siêu tụ chỉ dùng được phần điện áp pin dao động, tức một phần nhỏ năng lượng, và chia dòng theo trở kháng nên không điều khiển được. Vì vậy chọn **bán chủ động** (DC/DC), cho phép xả từ 25,2 xuống 12,6 V (dùng được 75% năng lượng).
- **Số nhánh song song** (1P–4P) và **giới hạn dòng pin** mà siêu tụ bắt đầu đỡ là siêu tham số thiết kế 🔵. Ở §8.6, giới hạn dòng được dò để chọn mức tốt nhất cho từng điều kiện.
- **DC/DC** (v1.0): [Vic], datasheet Victron Orion XS 1400: 24 V, 1400 W, hiệu suất tối đa 98,5%, nặng **0,520 kg** có vỏ IP65 (🟢). Bộ này chỉ chạy một chiều; chưa có datasheet bộ hai chiều cùng cỡ có ghi khối lượng. Vì vậy hiệu suất 🔵 0,90–0,985 (danh nghĩa 0,95) và khối lượng 🔵 0–1 kg (danh nghĩa 0,52).
- ⚪ Chưa có nguồn: khối lượng khung và mạch cân bằng cell (đang coi bằng 0, tức có lợi cho siêu tụ).
- ⚪ Chưa kiểm được mã đang bán: datasheet ghi BCAP0350 E270 T11; theo kết quả tra cứu, mã BCAP0350 P270 S18 đang bán khoảng 10,6 USD/cell (DigiKey chặn truy cập tự động nên chưa mở được trang).

**Mô hình lão hoá ([Kv15] Eq. 8–11; hệ số ở Table II, thêm k_RMS và τ ở Table III):**

dSoA/dt = (1 / T_ref) · 2^((θ_c − 65)/θ₀) · [2^((V − 2,7)/V₀) + K] · exp(k_RMS · Ĩ_RMS / C₀)

- T_ref = 1470 h, θ₀ = 7,7 K, V₀ = 89 mV, K = 0,029, k_RMS = 68 s/V, Ĩ_RMS lọc bậc một với τ = 45 s. SoA = 0 lúc mới, = 1 khi hết tuổi thọ.
- Điện dung và ESR theo SoA (Eq. 4–5): C = C₀(0,95 − 0,15·SoA); 1/ESR = (1/ESR₀)(1 − 0,3·SoA).
- Nhiệt độ vỏ: [Kv15] dùng mô hình tĩnh (Eq. 6). Ở đây cài dạng động một khối, C_th·dθ/dt = ESR·I² − (θ_c − θ_a)/R_ca (🟡), vì dòng chỉ kéo dài khoảng 10 s, ngắn hơn nhiều so với hằng số thời gian R_ca·C_th ≈ 650 s.
- Kiểm tra: code cho lại [Kv15] Table II (5,9 năm ở 2,7 V / 25 °C; 3,7 năm ở 0 V / 70 °C).

**Cách cài trong mô phỏng:**
- Siêu tụ đỡ phần công suất pin vượt giới hạn C_lim (tính theo 32 Ah). Khi siêu tụ cạn hoặc chạm giới hạn dòng thì pin gánh phần còn lại.
- Khi bay bằng, siêu tụ luôn được nạp lại với 50 W (fuel cell già không dư công suất thì pin phải trả phần đó); trong các pha thẳng đứng chỉ nạp khi fuel cell còn dư.
- Khối lượng cell và DC/DC cộng vào khối lượng bay: công suất treo ×(m/22)^1,5; lực nâng hành trình tăng, C_D0 giữ nguyên. Giữa hai chuyến siêu tụ vẫn giữ điện áp nên vẫn già theo thời gian cất.

Ước lượng nhanh (chưa phải kết quả mô phỏng):
- Lưu kho ở 2,52 V và 25 °C: tuổi thọ khoảng 22 năm; ở 40 °C (thân máy bay nóng) khoảng 6 năm (theo số đo [Ko10] thì ngắn hơn nhiều: 4–6 năm và 1–2 năm, §8.7). Nghĩa là siêu tụ **già chủ yếu theo thời gian giữ điện áp và nhiệt độ**, không theo số chuyến.
- Hạ điện áp giữ siêu tụ khi hành trình hoặc khi cất kho là một biến vận hành có tác dụng lớn (mỗi 89 mV gấp đôi tuổi thọ); nhưng [Kv15] lưu ý số hạng K (lão hoá ở điện áp thấp, nhiệt độ cao) mới là điều chỉnh tạm, chưa được kiểm chứng đủ.

**Hạn chế của mô hình khi áp vào UAV:**
- Phần chu kỳ (k_RMS) chỉ fit trên cell 2600 F và 3000 F, với Ĩ_RMS/C₀ khoảng 40–70 mA/F (Fig. 5). Dòng khoảng 45 A mỗi cell trong 10 s, qua bộ lọc 45 s, cho Ĩ_RMS/C₀ khoảng 57 mA/F: nằm trong miền fit, nhưng cỡ cell khác. Để k_RMS là siêu tham số trong khoảng [0, 68] s/V.
- Không tách được thử nghiệm nào trong 23 thử nghiệm là trên cell 350 F; bộ số là chung cho công nghệ Maxwell.
- Bỏ qua phần hồi phục khi nghỉ và pha "burn-in" ban đầu (C nhảy từ 100% xuống 95%).
- Chưa có nghiên cứu lão hoá siêu tụ dưới rung động, áp suất thấp.

**Liên quan đến bài toán thay linh kiện:** [Kv15] (§IV) đã làm bài toán chi phí vòng đời có số lần thay N_replace cho siêu tụ ở bộ chuyển đổi năng lượng sóng biển, và kết luận cỡ tối ưu là cỡ có tuổi thọ bằng đúng thời gian dùng hệ thống. Đây là tiền lệ về phương pháp cho bài toán "khi nào thay linh kiện nào" của đề tài.

### 5.5 Các cách chia tải (`uavsim/ems.py`, `uavsim/do_muc_gia.py`)

Chung cho mọi cách: tốc độ đổi công suất FC không quá 3,33% định mức mỗi giây (🟡 [14] Eq. 25; 🔵 nhân 0,1–10). Trong các pha thẳng đứng FC phát hết sức, trừ HS (xem bảng) và DP (tự chọn công suất ở mọi pha, không bị ràng buộc bởi ngưỡng điện áp cho bay).

| Ký hiệu | FC làm gì khi hành trình | Vai trò |
|---|---|---|
| A | bám tải; pin chỉ lo phần FC không kịp hoặc không đủ | cách thông dụng, để so sánh |
| A60 | như A, nhưng chỉ bám phần tải đổi chậm hơn 60 s | tách phần lợi do lọc |
| B | bám tải trừ 220 W pin gánh đều, không lọc | tách phần lợi do pin gánh |
| E | như B, có lọc 60 s ("FC êm") | |
| E* / E*v | như E, mức gánh tính theo chuyến / tính lại liên tục khi bay | |
| **HS** | **giữ một mức công suất không đổi**, chỉnh lại mỗi 30 phút theo SOC, tải vừa bay và thời gian còn lại, lần cuối khi còn 10 phút; chuyến kéo dài quá dự kiến thì chỉnh tiếp mỗi 10 phút; giữ mức đó cả khi cất và hạ cánh nếu điện áp dự kiến khi làm vậy vẫn đạt ngưỡng, không thì phát hết sức ở các pha đó (§8.4). Chừa 35% pin lúc bắt đầu hạ cánh, hoặc **nhiều hơn khi pin già hay trời lạnh** (§8.6) | **cách đề xuất** |
| NT | hai mức công suất có trễ | để so sánh |
| ECMS | tối thiểu hoá H₂ tương đương từng giây; hệ số quy đổi chỉnh theo đường SOC dự kiến, có phạt đổi tải (chân trời 300 s) | để so sánh |
| DP | quy hoạch động, biết trước toàn bộ tải | mốc tốt nhất có thể, không bay được thật |

**Mức pin gánh và mức chừa, tính trước mỗi chuyến** (🟡 cân bằng năng lượng):
```
L     = 0,30 + biên                          SOC lúc bắt đầu hạ cánh ([Ku18]), biên tối thiểu 0,05
E     = Q · ∫ V(SOC) dSOC, từ S1 xuống L     năng lượng pin dùng cho hành trình; S1 = SOC sau cất cánh
P_pin = min(E / T, 60% tải hành trình)       T: thời gian hành trình
Điều kiện:  P_tải − P_max,FC ≤ P_pin   và   H₂ dự kiến ≤ 97% bình   và   điện áp dự kiến ≥ 3,20 V/cell lúc cất cánh, ≥ 3,15 lúc hạ cánh
              (H₂ dự kiến: đường H₂ của FC ở mức già suy từ P_max,FC, công suất đều từ lúc leo;
               điện áp dự kiến: §5.3 với điện trở pin đo được, nhiệt độ pin tính theo cả chuyến bay êm)
Chọn mức chừa:      lấy L nhỏ nhất, từ 35% tới 85%, thoả cả ba điều kiện; đã phải nâng quá 35% thì nâng tới khi điện áp dự kiến
              lúc hạ dư thêm 0,01 V/cell (bù sai số của công thức). Không có mức nào thì không bay
HS:   P_FC = tải trung bình từ lần chỉnh trước − P_b,   P_b = (SOC − L)·E/(S1 − L)/(thời gian còn lại, ít nhất 10 phút)
      giới hạn: −220 W ≤ P_b ≤ 60% tải hành trình; chưa đủ 5 phút số đo thì dùng tải dự kiến; quá giờ dự kiến thì chỉnh tiếp mỗi 10 phút
Lúc hạ cánh:        đang giữ đều mà SOC thấp hơn L quá 2 điểm % thì fuel cell chuyển sang phát hết sức
Gần hết H₂ (bình còn 3%):   tắt fuel cell có kiểm soát, pin bay nốt (áp dụng cho mọi cách bay)
Tuỳ chọn, sau khi cất cánh:   R_c = điện trở suy từ điện áp thấp nhất vừa đo, phần cell chia cho tỉ số điện trở giây 10 / giây 30 của chính pack đó;
      chọn lại mức chừa với R_c, chỉ còn xét ngưỡng lúc hạ; không mức nào đủ thì quay xuống ngay
```
- **Chừa pin theo điện trở và nhiệt độ** (v1.1): SOC cao hơn thì điện áp hở mạch cao hơn và điện trở chuyển điện tích thấp hơn, nên lúc hạ cánh pin sụt ít hơn. Cái giá là tốn thêm H₂. Cách này bị chặn bởi công suất của fuel cell (đã già thì không giữ nổi pin đầy) và không giúp được lúc cất cánh (§8.6).
- **Vì sao 3,15 và 3,20 chứ không phải 3,0 V/cell:** riêng sai số ±10% khi đo điện trở đã cần 0,04–0,06 V/cell; phần còn lại cho dạng sụt áp và công suất treo chưa biết đúng. Lúc cất cánh cần nhiều hơn vì pin lạnh nhất và chừa thêm pin không giúp được (chỉ sấy pin trước khi bay mới giúp, §8.6). Hai số này được chọn trên một bộ 300 chuyến riêng (`nc3_chua_pin.py 8`): cặp lỏng nhất mà không chuyến nào hỏng ở −5, 5 và 15 °C.
- **Suy lại điện trở từ chính lần cất cánh** là bước tuỳ chọn: dòng và nhiệt độ lúc cất gần với lúc hạ hơn nhiều so với một xung nhỏ ở 25 °C, nên sai số dự kiến về phía nguy hiểm giảm khoảng một phần ba (phân vị 5%: −0,051 còn −0,034 V/cell ở 15 °C; −0,055 còn −0,038 ở 5 °C; −0,105 còn −0,070 ở −5 °C). Đổi lại 0,4–6% số lần cất cánh phải quay xuống. Khi đã đo điện trở trước chuyến và dùng hai ngưỡng trên thì bước này chưa thấy cần (§8.8). Ý suy mức già của pin từ đầu chuyến đã có ở M24b cho máy bay chỉ dùng pin.
- **Mức già đi vào qua ba số đo được trước chuyến:**
  - dung lượng pin Q: điện lượng đã xả của chuyến trước chia cho độ giảm SOC đọc từ điện áp nghỉ;
  - điện trở pin (v1.1): sụt áp chia cho dòng của một xung **dài khoảng 30 s** (cỡ lúc hạ cánh), 1–2C, SOC 50–70%, **khi cả pack ở khoảng 20–30 °C**. Đo xong phải **quy về 25 °C và dòng nhỏ bằng công thức §5.3** rồi mới so với các giới hạn ở §8.6: không quy đổi thì pack 30 mΩ đo ở 30 °C đọc thấp hơn khoảng 20% (phía nguy hiểm), đo ở 20 °C đọc cao hơn khoảng 30% (🟡 tính tay). Xung 10 s ở 1–2C cho số thấp hơn xung 30 s khoảng 25%, và thấp hơn mức gần ổn định 30–40% (§5.2), nên cũng không so thẳng được. Nên đọc cả ở giây 10 và giây 30 của cùng một xung: tỉ số này dùng cho bước kiểm lại sau khi cất cánh, vì đỉnh tải lúc cất chỉ dài 10 s. Đo lúc pack lạnh rồi quy về 25 °C cũng sai nhiều: điện trở thật lệch −12…+23% nếu đo ở 10 °C và −22…+45% nếu đo ở 0 °C (phân vị 5–95%; lớn nhất +37 và +78%; dương là thật cao hơn, tức phía nguy hiểm; `ket_qua/khop_dien_ap_pin.txt` mục E). Đo đúng cách thì sai số lấy ±10%: chỉ riêng thời gian nghỉ khác nhau (8 so với 40 giờ) đã làm điện trở lệch 5% (cell mới) tới 10% (cell già) ([Wg13] §3.2); nghỉ dưới 8 giờ thì chưa có số đo;
  - công suất lớn nhất của FC P_max,FC: chạy tải cao dưới đất, từ đó suy ra mức già của FC và lượng H₂ sẽ tốn. **Phải giữ tải ít nhất 1–2 phút:** sau khi tăng tải đột ngột, stack hở catốt 40 cell của [Gu24] cần 30–62 s để điện áp ổn định, lúc đầu thấp hơn tới 22%; đo sớm sẽ tưởng stack già hơn thực tế. (Số 30–62 s đọc từ Fig. 10. Tóm tắt của bài ghi thời gian đáp ứng dài nhất 11,23 s mà không nêu định nghĩa, không khớp với hình; ở đây lấy số dài hơn cho an toàn.) Phải làm ấm stack trước và theo dõi điện áp từng cell: cũng trong bài đó, 1–1,5 phút sau một bậc tải lớn có cell tụt dưới 0,2 V vì ngập nước. Sai số lấy ±5% khi đo dòng bằng shunt (cùng một stack, cùng 40 A, điện áp chênh ±3,7% tuỳ cách thử, ±4,7% nếu đọc ở phút 1–2), ±11% khi đo bằng cảm biến Hall.
  - Sai số cảm biến: [ACS758], [INA226]; xem `CAM_BIEN` trong code.
- **Điện áp dự kiến** (`V_du_kien`) khớp mô phỏng đầy đủ khi bay êm trong 0,01 V/cell từ −5 °C trở lên và 0,02 V/cell ở −10 °C (có test). Trong gió giật, điện áp hạ cánh thật thường cao hơn dự kiến (trung vị khoảng 0,03–0,07 V/cell) vì gió làm pin nóng thêm; điện áp cất cánh thì không có phần dư này.
- **Giới hạn đổi công suất FC 3,33% định mức mỗi giây** (30 s cho cả dải) là siêu tham số: bằng hoặc ngắn hơn tới 3 lần thời gian điện áp ổn định sau một bậc tải của stack cùng loại (30–92 s đọc từ [Gu24] Fig. 10; nếu theo số 11,23 s trong tóm tắt của bài thì giới hạn này lại dài hơn). Bài đó chỉ thử bậc nhảy nên chưa biết tốc độ nào là an toàn. Đổi giới hạn này từ 0,1 tới 10 lần hầu như không đổi kết quả của cách giữ công suất không đổi (§8.4, phần 3).
- **Phần không mới:** trải đều phần pin tới cuối hành trình đã có ở xe hybrid sạc ngoài: [Tu09] cho SOC giảm tuyến tính theo quãng đường (Eq. 12) và tốt hơn cách dùng hết pin trước. Ở máy bay hybrid, [DS20] giải tối ưu lồi và thấy công suất điện gần như không đổi suốt chuyến, tốn ít nhiên liệu hơn cách dùng hết pin trước 3,2%. **Trên UAV cánh bằng fuel cell + pin,** [Ti24] tối ưu trước cho cả nhiệm vụ và thu được đường SOC tham chiếu giảm gần như đều từ 95% xuống 61% (Fig. 4a), rồi dùng MPC bám theo; bài không xét lão hoá, gió hay mức chừa cho hạ cánh. Cho FC chạy êm bằng cách tách tần số cũng đã có ([5]).
- **Phần của đề tài:** đưa mức già đo được vào phép tính trên để biết còn bay được không; so với mốc tối ưu có tính cả hao mòn của hai nguồn ở nhiều mức già; và từ đó tính khi nào thay (§8.7).

## 6. Lão hoá

### 6.1 Lão hoá PEMFC: mô hình đếm điều kiện vận hành

```
ΔV_cell = v_ss·N_ss + v_low·t_low + v_chg·N_chg,eq + v_mid·t_mid + v_high·t_high
V_st(I) = V_st,0(I) − n_cell·ΔV_cell(I)                    (phản hồi về mô hình nguồn; phần do cất kho nhân g(I), xem dưới)
SOH_fc = 1 − ΔV_cell(I định mức)/ΔV_EoL
```

Trong đó ΔV_cell là mức sụt ở **tải trung bình** (3/7–5/7 dòng lớn nhất). Từ v1.0 có ba điểm định nghĩa lại:
- **Vùng tải thấp / cao** (0,2 và 0,8) tính theo công suất lớn nhất **hiện tại** của stack, không theo 300 W lúc mới: stack già chạy hết sức là đang ở vùng tải cao.
- **Mức già báo ra** là "x" = ΔV_cell/59,5 mV ở **tải trung bình** (khác với SOH_fc ở trên, tính ở dòng định mức), kèm hai số dễ hiểu hơn: % công suất lớn nhất đã mất và % điện áp sụt ở dòng định mức. Ở dòng định mức, stack già do cất kho sụt gấp 2–3 lần mức ở tải trung bình, nên "sụt 10% điện áp" theo đúng định nghĩa của [7], [8] đến sớm hơn nhiều (x ≈ 0,4–0,5).
- **Hết tuổi thọ** không đặt trước bằng một ngưỡng điện áp mà là kết quả tính: còn bay được nhiệm vụ hay không, và thay lúc nào rẻ nhất (§8.7).

**Giới hạn:** công thức trên giả thiết các nguyên nhân suy giảm tuyến tính theo thời gian và độc lập với nhau nên cộng dồn được; [14] (tr. 16) viết rằng giả thiết này có thể chỉ đúng cho dự báo tuổi thọ ngắn hạn.

**Chỗ lệch hệ số giữa Q25 và G23 đã giải quyết**, sau khi đọc toàn văn bài gốc [7] Chen 2015 và [8] Pei 2008. Nguyên nhân là nhầm đơn vị và nguồn khi chép lại, không phải hai phép đo khác nhau:
- [7] Table 1 ghi tốc độ suy giảm điện áp **mỗi cell**: start-stop 13,79 µV/chu kỳ; idling 8,662 µV/h; chuyển tải **0,4185 µV/chu kỳ**; công suất cao 10,00 µV/h.
- Đơn vị "mỗi chu kỳ" được kiểm chứng qua [7] Eq. 3: 1×13,79 + (13/60)×8,662 + 56×0,4185 + (14/60)×10 = 41,44 µV/h, đúng như bài ghi. Mỗi tốc độ chỉ được thử gần 50 h ([7] §2), nên dùng cho hàng nghìn giờ là ngoại suy tuyến tính.
- Stack thử nghiệm: 10 kW, 100 A, 100 cell × 274 cm² ([7] §2). Một chu kỳ chuyển tải là idle → công suất định mức → idle ([7] §2; [8] §3.3.3, Fig. 7).
- Các giá trị 0,0441 µV/ΔkW ([14] Table 2), 0,04185 µV/kW ([Hu20] Table II, bằng 0,4185/10 kW) và 1,79 µV/kW ([Sh25] Table 3, ghi nguồn là [7] nhưng [7] không có số này) đều là cách quy đổi về theo kW. Chúng gắn với stack 5–100 kW và mâu thuẫn nhau.
- G23 Table 1 dẫn [7] nhưng ghi 0,4815 µV(kW/s) (nguyên văn, thiếu dấu chia; hiểu là µV/(kW/s)) và 8,622 µV/h. [7] không có hai giá trị này, cũng không có đơn vị theo kW/s. Đây là **lỗi chép** của G23 (đảo chữ số 0,4185 và 8,662), **không dùng**.

| Hệ số | Giá trị | Nguồn |
|---|---|---|
| v_ss (start-stop) | 🔵 0,164–13,79 µV/chu kỳ, danh nghĩa 13,79 | **13,79**: [7] Table 1, thử với quy trình dừng thông thường: purge H₂ bằng N₂ rồi **chờ điện áp tự về 0**, khi đó điện áp hở mạch còn > 0,8 V/cell trong khoảng 5 phút ([8] §3.3.1, §4, Fig. 11). **0,164**: [8] Fig. 12, khi điện áp dư được xả nhanh sau khi dừng (🟡 suy ra từ 0,0000234 %/chu kỳ × 0,7 V; đường khớp in trên Fig. 12 có độ dốc 1,648·10⁻⁷ V/chu kỳ, tức 0,165). Danh nghĩa 13,79 vì stack hở catốt nhỏ thường không có quy trình dừng kiểm soát (stack Horizon của [Yo24] tắt không xả khí). [Wa19] mô tả giá trị thấp là "có purge", nhưng phép thử thông thường của [8] đã có purge N₂ (§3.3.1); giá trị thấp khác ở chỗ điện áp dư được xả nhanh sau mỗi lần dừng (§4). [8] không nói cách xả, cũng không nói phép thử đó có còn purge N₂ hay không. Với 1–2 lần khởi động mỗi nhiệm vụ, hệ số này ít ảnh hưởng đến EMS. Đầu dưới thực tế không phân biệt được với 0: đường khớp chỉ sụt khoảng 0,04 mV sau 250 chu kỳ, và [8] không cho sai số |
| v_low (idling) | 8,662 µV/h | 🟢 [7] Table 1. Điều kiện thử: 10 mA/cm², điện áp cell ≤ 0,9 V ([8] §3.3.2), không phải điện áp hở mạch. Chỉ là phần già không hồi phục; phần sụt tạm trong ngày (khoảng 25–30 mV, [8] Fig. 6, đọc từ hình) mô hình không tính. Áp cho vùng dưới 0,2 theo [Hu20] |
| v_high (công suất cao) | 10,00 µV/h | 🟢 [7] Table 1. Điều kiện thử: công suất định mức ở điện áp giới hạn 0,7 V/cell ([8] §3.2, §3.3.4). Áp cho vùng từ 0,8 theo [Hu20] |
| v_mid (0,2 ≤ P/P_max < 0,8) | ⚪ 1–6 µV/h (khoảng đề tài tự đặt), danh nghĩa 3,5 | ⚪ **Giả thiết của đề tài.** [7], [8] và [Hu20] không cho số ở vùng này. Kiểm chéo bằng hai phép thử đã đọc trọn: [Vi20] cả hệ hở catốt mất 11–13 µV/h, đã gồm bật/tắt và phần cất, nên riêng tải trung bình phải thấp hơn; [HNEI10] chạy khoảng 300 giờ không thấy đường phân cực đổi. Sai của hệ số này được k_dung bù một phần, vì k_dung khớp theo tổng của [Vi20]. Giá trị 4,881 µV/h của Q25 nằm trong khoảng nhưng **không có nguồn**: [14] mà Q25 dẫn không có số này |
| Ngưỡng vùng công suất | 0,2 / 0,8 | 🟢 [Hu20] §II.C, Table II: tính theo **công suất định mức**; [Sh25] §2.3, Eq. 16–17: theo công suất lớn nhất của hệ. Cả hai dùng cùng các tốc độ của [7]. Ở đây so với công suất lớn nhất stack **hiện còn** phát được, vì stack già chạy hết sức là đang ở điện áp thấp như điều kiện thử tải cao của [7] (lựa chọn của đề tài) |
| Hệ số môi trường k | 🔵 1,0–1,72, danh nghĩa 1,0 | **1,72**: tỉ số suy giảm xe chạy thực tế / phòng thí nghiệm, đo trên xe buýt ([8] §3.2; [7] Eq. 5); chỉ từ một xe và một lần thử 100 h, và độ dốc in trên Fig. 2 của [8] lại cho khoảng 1,84 (🟡). **1,0**: điều kiện phòng thí nghiệm. Tự tính lại từ Table 1 và phổ tải ở Table 2 của [7] (🟡): hai xe buýt cho 32,8 và 34,9 µV/h với k = 1 (56,4 và 60,0 với k = 1,72), trong khi bài in 26,6 và 36,5 µV/h, tức k ≈ 0,81 và 1,05; vì vậy 1,72 chỉ dựa vào phép đo của [8] và là đầu bi quan của khoảng. Shuai et al. 2024 ghi k_p = 1,47 là lỗi chép: 0,00147 là hệ số công suất cao P′₄ của [8] |
| ΔV_EoL | 10% điện áp cell **tại dòng định mức** = 0,1 × 23,8/40 ≈ **59,5 mV/cell** | 🟡 khớp với 60 mV mà [14] Table 5 dùng. định nghĩa EoL của [8] §3.2 và [7] Table 2 (giảm 10% tại dòng định mức), áp vào điểm 12,2 A, 23,8 V của Q25 Fig. 6. "ΔV = 0,7 V" trong Q25 là lỗi: 0,7 V là điện áp giới hạn của [8], không phải độ giảm. Trong [8], 10% ứng với 70 mV (tính từ 0,70 V/cell); ở đây giữ nguyên các tốc độ µV nhưng dùng 59,5 mV, nên với cùng tốc độ thì tuổi thọ FC ngắn hơn 15% (thiên về an toàn) |

**Chuyển tải, siêu tham số dạng mô hình** (🔵, quét cả hai đầu):
- [7] định nghĩa 0,4185 µV cho **một chu kỳ idle → định mức → idle**, tức Σ|ΔP| = 2·P_rated.
- **Danh nghĩa, quy đổi tương đối** (🟡): N_chg,eq = Σ|ΔP|/(2·P_rated), v_chg = 0,4185 µV.
  - Lý do: cả [7] và [8] đều tính tốc độ suy giảm **trên mỗi cell**, và chu kỳ là idle (10 mA/cm²) ↔ công suất định mức ([7] §2; [8] §3.3.2–3.3.3). Điện áp giới hạn 0,7 V/cell là định nghĩa riêng của [8] §3.2; [7] chỉ ghi định mức của cả stack (10 kW, 100 A). Coi chu kỳ không phụ thuộc kích thước stack là suy luận của mình, không phải phát biểu của [7].
  - Giả thiết còn lại: một nửa biên độ thì gây một nửa hư hại (tuyến tính theo biên độ). [7], [8] chỉ thử chu kỳ toàn biên độ. [8] §3.3 nói tốc độ đổi tải cũng làm thay đổi tuổi thọ nhưng không ghi tốc độ đã thử, nên mô hình không thể hiện được lợi ích của việc đổi tải chậm hơn.
- **Đầu dưới, quy đổi theo kW** (🟢 [14] Eq. 21, Table 2; [Hu20] Eq. 19, Table II): ΔV = v·Σ|ΔP|/(1000·n_cell), với ΔP tính bằng W, nên đơn vị thực chất là kW **trên mỗi cell**.
  - [14] dùng v = 0,0441 µV/ΔkW. [Hu20] dùng 0,04185 µV/kW, bằng 0,4185 µV/chu kỳ của [7] chia cho 10 kW.
  - Với stack của ta (40 cell, 300 W), một chu kỳ idle ↔ định mức có Σ|ΔP| = 600 W, cho ΔV ≈ 6,6·10⁻⁴ µV. Giá trị này **nhỏ hơn danh nghĩa khoảng 630 lần** (667 lần nếu dùng 0,04185 của [Hu20]; code dùng giá trị này vì truy được về [7]) (🟡 tính từ hai công thức trên).
  - Nhận xét (🟡): stack của [7] có công suất 100 W/cell, nên một chu kỳ của [7] ứng với 0,2 kW mỗi cell, tức khoảng 2,1 µV cho mỗi kW/cell. Hệ số của [Hu20] nhỏ hơn mức này khoảng 50 lần, nên cách quy đổi theo kW **không nhất quán** với chính [7]. Con số 50 chỉ là cỡ độ lớn (khoảng 36–71 lần), vì định mức in trong [7] §2 không khớp nhau: 10 kW ở 100 A với 100 cell cần 1,0 V/cell, trong khi Fig. 3 cho khoảng 0,7 V/cell và Fig. 1 cho dòng tải cao khoảng 200 A, tức khoảng 70–140 W/cell.
  - Vì hai đầu khoảng chênh nhau gần 3 bậc độ lớn, phải quét **theo thang logarit**.
- **Đo trên stack hở catốt với tải kiểu drone** (🟡 tự tính từ [Yo24] Fig. 1): **khoảng 1,4–3 µV cho mỗi chu kỳ đầy đủ**. Mô hình danh nghĩa chỉ tính 0,4185 × k_dung = 0,22 µV, nên số này gấp 6–14 lần.
  - Hai stack Horizon 12 W cùng bật/tắt; một stack chạy tải không đổi, một stack đổi tải 36 chu kỳ 0,71 ↔ 0,56 V/cell (giữ mỗi mức 2 s) trong mỗi lần bật. Bài chỉ viết "36 load change"; 36 chu kỳ là suy từ thời gian thử in trong bài (83 h cho 1000 lần, tức 299 s mỗi lần), còn 18 chu kỳ thì chỉ hết 222 s.
  - Từ lần 200 tới lần 1000, ở 0,18 A/cm², stack đầu mất 29 µV/cell mỗi lần bật/tắt, stack sau 95. Phần chênh 66 µV chia cho 36 chu kỳ là 1,8 µV; mỗi chu kỳ đổi khoảng 10 W khi mới và 6 W khi già, trên 12 W định mức, nên quy ra 2,7 µV cho một chu kỳ đầy đủ. Đổi khoảng tính từ lần 200–400 tới 200–1000 thì được 1,4–3 µV.
  - Giả thiết: phần già do bật/tắt ở hai stack bằng nhau. Mỗi kiểu chỉ một stack, và số đo của stack tải không đổi dao động mạnh (lần 800 thấp hơn lần 1000).
- **Ước tính từ chu kỳ chậm** (🟡 tự tính từ [Ph19]; bài chỉ cho tốc độ µV/h, không cho hại mỗi chu kỳ): **khoảng 46 µV cho mỗi chu kỳ đầy đủ nếu chỉ tính ba cell tốt**, gấp khoảng 210 lần mức danh nghĩa của mô hình; **116–164 µV nếu tính cả năm cell**. Stack 5 cell làm mát bằng chất lỏng, chu kỳ 2,4 giờ, mỗi chu kỳ có một lần về không tải (điện áp hở mạch, tự nó cũng làm hại); tăng từ 1 lên 10 chu kỳ mỗi ngày làm tốc độ già gấp đôi ở ba cell tốt.
  - Số này rất yếu: mỗi kiểu tải một stack; hai cell gần cửa vào khí già nhanh gấp 4–5 lần ba cell còn lại; độ ẩm khí đo được cũng khác nhau (khoảng 80% so với 96%); và áp đúng phép trừ đó cho kiểu tải thứ ba (cũng 10 chu kỳ mỗi ngày, biên độ gấp đôi) thì phần hại do chu kỳ ra bằng 0 hoặc âm.
  - Tác giả kết luận tăng biên độ không làm hại thêm, nhưng chỉ so ở dòng thấp; ở 0,5–0,7 A/cm² tốc độ già của kiểu biên độ lớn cao hơn. Chưa đủ để nói hại tính theo số lần hay theo biên độ.
- **Bằng chứng ngược lại, trên stack UAV với tải bay thật** (🟢 [HNEI10]): hai stack 36 cell của UAV Ion Tiger, một bám tải 307 h, một chạy đều 300 h; đường phân cực đầu và cuối trùng nhau trong sai số ở cả hai, trở kháng ở dòng thấp tăng rõ ở stack bám tải và ít hơn hẳn ở stack chạy đều. Loại stack khác (làm mát nước, khí có làm ẩm) và báo cáo không cho tốc độ già bằng số. Nếu hại là 46 µV mỗi chu kỳ và số lần đổi tải mỗi giờ như khi bám tải ở đây, thì 307 h phải làm sụt cỡ vài trăm mV mỗi cell (🟡), nên với loại stack đó mức này gần như bị loại.
- **Vì sao danh nghĩa vẫn là 0,4185:** đây là số duy nhất được bài gốc đo và in thẳng ra cho phép đổi tải, và là số nhỏ, tức **bất lợi cho kết luận của đề tài** (đổi tải càng hại thì cách giữ công suất không đổi càng hơn bám tải). Các mức gần 0; 3; 46 và 164 µV được thử riêng ở §8.4. Code nhân k_dung cho mọi mục, nên khi thử các mức suy từ số đo trên stack thì chia chúng cho k_dung trước.
- Đây là hệ số **quan trọng nhất cho EMS**, vì EMS điều khiển trực tiếp độ dao động tải của FC. Kết luận của nghiên cứu phải được kiểm tra ở cả hai đầu.

**Bổ sung cho stack hở catốt (hiệu chỉnh lại ở v1.0), từ các bài 20, 21, 22, 23, 25 đã đọc toàn văn:**
```
ΔV_cell(I) = k_dung · f_T · (tổng ở trên) + v_ngày · số ngày · g(I)
f_T  = 1 + k_T · max(T_môi trường − 20 °C, 0)
g(I) = [Zh14] Table 1 theo dòng, chia cho trung bình ở 3–5 A (của stack 7 A)
```

| Hệ số | Giá trị danh nghĩa | Nguồn |
|---|---|---|
| v_ngày (cất giữ, ở tải trung bình) | **61 µV/cell/ngày** | 🟡 Hai stack hở catốt độc lập, so ở **cùng mức tải và cùng trạng thái đã chạy phục hồi**. [Zh14]: Horizon H-300 63 cell, 24 °C, 1660 ngày → 61 sau 6 tuần chạy phục hồi. [Pa21]: Ballard, 20 °C, 745 ngày, đo sau 3 lần chạy phục hồi ở 0,87 dòng lớn nhất: 73 mV/cell; quy về tải trung bình → **61–66** |
| g(I) | bảng `g_kho` | 🟢 [Zh14] Table 1: 48–419 µV/h cho cả stack trong khoảng 0–7 A sau phục hồi (thấp nhất ở 1 A, cao nhất ở 7 A) |
| k_dung (phần khi chạy) | **0,52** | 🟡 để tổng khớp [Vi20]: hệ hở catốt 1 kW, 5165 h (1000 h ở 30 °C), 1300 lần bật/tắt, khoảng một năm. Số suy ra từ bài: 13 µV/cell/h × 5165 h = 67 mV, gồm cả cú sụt do ngắt khẩn cấp (54 mV trước cú ngắt) |
| k_T | **0,12 /K** | 🟡 để TỔNG tốc độ già ở 30 °C gấp 1,75 lần ở 20 °C ([Vi20] Table 2, giai đoạn 1 và 2). Tác giả coi phần mất do nóng là hồi phục được, nên dùng như lão hoá vĩnh viễn có thể quá cao; trên 30 °C là ngoại suy |
| v_ss khi tắt không kiểm soát | 82 / 100 / 123 µV mỗi lần | 🔵 [Yo24] Fig. 1 (đọc trên hình, ±10 mV): stack Horizon 12 W hở catốt, tắt máy không purge N₂. Cộng thẳng, không nhân k_dung |

- **Đính chính (v1.0).** Bản trước ghi "hai stack độc lập cho 96 và 92 µV/cell/ngày, khớp nhau". So sánh đó sai: 96 của [Pa21] đo ở 0,87 dòng lớn nhất và **sau** khi chạy phục hồi, còn 92 của [Zh14] là ở 3–5 A và **vừa lấy ra khỏi kho**. So đúng cách, hai stack cho 61–66 và 61. Cũng nhờ so ở cùng mức tải 0,87 mà thấy phần cất giữ **gần tuyến tính theo thời gian** (số mũ 0,91, từ 745 tới 1660 ngày), không chậm dần như đã thử trước đây.
- **Kiểm tra** (`scripts/kiem_lao_hoa_fc_sieu_tu.py`): bộ danh nghĩa cho [Vi20] 64,5 mV (đo 67); [Zh14] sau phục hồi 105 mV (đo 102). Hai phép này dùng để khớp nên không phải kiểm chứng. **[Pa21] không dùng để khớp**: mô hình 68 mV, đo 73 mV. Công suất lớn nhất mất sau 1660 ngày: mô hình 29%, đo 29% ([Zh14] sau phục hồi).
- k_dung, v_ngày, k_T, g(I) đi thành **bộ** (`FC_SETS`), vì [Vi20] không tách phần già khi chạy và khi nghỉ:

| Bộ | k_dung; v_ngày; k_T | Ý nghĩa |
|---|---|---|
| `chuan` | 0,52; 61; 0,12 | danh nghĩa |
| `vua_ra_kho` | 0,36; 92; 0,18, g(I) vừa lấy ra | đầu bi quan: stack chưa được chạy phục hồi. Đoán [Pa21] cao gấp đôi |
| `chay_gia_nhanh` | 0,84; 61; 0,075 | đầu bi quan cho phần khi chạy: khớp [Vi20] nếu coi trong lúc thử chưa có phần già do cất. Mô phỏng vẫn cộng cả hai phần nên bộ này đoán [Vi20] 87 mV (đo 67) |
| `khong_cat_giu` | 0,84; 0; 0,075 | chỉ để so sánh, trái với cả hai stack đã đo |

- **Cả ba linh kiện đều già khi cất kho** (pin §6.3, siêu tụ §5.4, FC ở đây).
- **[Zh14] đọc cẩn thận:** tóm tắt ghi 309 µV/h là "mỗi cell", nhưng Table 1 và Fig. 4 cho thấy đó là **cả stack 63 cell** (309 µV/h × 39.840 h = 12,3 V, không thể là một cell). Phải chia cho 63.
- **Hai trạng thái của [Zh14]:** vừa lấy ra khỏi kho là 92 µV/cell/ngày; sau 6 tuần chạy lại có xung cao tần còn 61. Bài không có stack đối chứng, nên không biết phần hồi là nhờ xung hay chỉ nhờ màng được làm ẩm lại khi chạy. UAV bay đều gần trạng thái đã phục hồi hơn (suy luận, chưa có số đo), nên lấy 61 làm danh nghĩa.
- **Sụt theo dòng:** công suất lớn nhất của stack [Zh14] giảm từ khoảng 313 còn 180 W (−42%), sau phục hồi 222 W (−29%) (🟡 tính từ Fig. 4 và Table 1). Trừ đều mọi dòng chỉ cho −26% và −17%, nên phần già do cất phải nhân g(I). Phần già khi chạy vẫn trừ đều vì chưa có số đo theo dòng. Giả thiết yếu nhất: g(I) không đổi theo thời gian; [Zh14] chỉ đo sau 4,5 năm.
- [Zh25] (stack 3 kW làm mát nước, 1000 h, nghỉ qua đêm) cho thấy điện áp hồi một phần sau mỗi đêm nghỉ và tổng chỉ mất 2,9% ở 0,8 A/cm². Bài không tách được phần già khi nghỉ nên không cấp hệ số.
- Điện áp trung bình không cho thấy hỏng cục bộ ở vài cell: [Yo24] gặp ở cell đầu và cuối stack; [Lu20] gặp chủ yếu quanh cell 11–17 và 25–26, cùng cell 35 và 39 (cell 39 do lỗi của chính nó), không phải ở hai đầu stack.
- [Lu20] (40 cell, làm mát khí, trên 74,6 h, bị quá tải và thiếu khí) mất 118 mV/cell trong khi mô hình cho 1–2 mV, tức nhanh hơn khoảng 100 lần. Vận hành sai thì không mô hình đếm giờ nào đúng.

### 6.2 Lão hoá pin

> **Mục này là mô hình cũ, trước v0.7.** Chỉ còn trong mã để tái lập kết quả cũ (`bata.model = "CA15"`), không dùng cho kết quả nào từ v1.0 trở đi. Người viết chính chưa tự đọc trọn [CA15].

**Lựa chọn khi đó:** thay Wang 2011 (graphite–LFP) bằng **Cordoba-Arenas 2015** ([CA15]).
- Cùng dạng Arrhenius theo Ah, nhưng fit trên **cell pouch 15 Ah NMC-LMO/graphite**: hoá học oxit lớp, gần LiPo hơn LFP.
- Thử với xung xả 5C.
- Có kèm **luật tăng điện trở** (v0.1 chưa có).

```
S_loss[%] = a_C·exp(−22406/(R_g T))·Ah_n^0,48                         (🟢 [CA15] Eq. 10–12)
a_C = 137 + 420·Ratio^0,34 + 9610·(SOC_min − 0,25)³
R_inc[%] = a_R·exp(−51800/(R_g T))·Ah_n                               (🟢 [CA15] Eq. 20–23)
a_R = 3,2053e5 + 1,3674e9·(SOC_min − 0,25)^5,45 + 3,6342e3·exp[0,9179·(5 − CR_eq) + 1,8277·(SOC_min − 0,25)]
Q = Q₀(1 − S_loss/100),   R_pack = R₀[1 + (1 − f_dây)·R_inc/100],   SOH_bat = 1 − S_loss/20%
```

- **Ah_n = Ah_pack·15/32** (🟡): Ah ở đây là tổng throughput sạc + xả (∫|I|dt). Quy về cell 15 Ah theo cùng nguyên tắc Q25 Eq. 10 chuẩn hoá theo dung lượng cell.
- **SOC_min:** SOC thấp nhất của nhiệm vụ. [CA15] Table 1 chỉ thử SOC_min trong **25–45%**.
  - Đầu dưới khớp với giới hạn SOC_min ≥ 0,30 ở §5.2.
  - Đầu trên là vấn đề khi bám tải: nhiệm vụ 2 h hạ cánh ở SOC khoảng 0,84 (v0.4 là 0,94). Các cách cho pin gánh hạ cánh ở khoảng 0,35, nằm trong miền thử. Số hạng (SOC_min − 0,25)^5,45 của a_R tăng rất nhanh ngoài miền thử, nên v0.4 trở về trước cho R_inc lớn gấp khoảng 170 lần ở nhiệm vụ này. Lỗi do bạn Quốc Anh phát hiện (PR #2).
  - Từ v0.4.1 (🟡): kẹp SOC_min về [0,25; 0,45] cho cả a_C và a_R, tức coi lão hoá ở SOC_min cao bằng lão hoá ở biên 45%. Đây là lựa chọn không ngoại suy, không phải kết quả đo: [CA15] không cho biết pin già thế nào khi chỉ xả nông ở SOC cao. Mô hình đúng loại pin là §6.3, mặc định từ v0.7; phần còn thiếu số đo ở §9, mục 6.
- **Ratio** (🔵 0–1, đúng miền của [CA15] Table 1):
  - Trong bài, Ratio là tỉ lệ thời gian xe chạy chế độ "charge-depleting".
  - Với UAV, ánh xạ sang tỉ lệ thời gian SOC giảm ròng. Cách ánh xạ này là lựa chọn của chúng ta, nên quét cả miền.
- **CR_eq:** C-rate sạc khi pin được FC sạc trong lúc bay; CR_eq = 0 nếu không sạc ([CA15] Eq. 23).
- **Hạn chế:** mô hình fit ở 30–45 °C; chạy ở 25 °C là **ngoại suy nhẹ**. Hoá học là NMC-LMO, không phải LCO.
- **Wang 2011** ([9], đã đọc toàn văn) vẫn giữ, nhưng **chỉ để kiểm chứng**: để đối chiếu với Q25 và G23, hai bài dùng mô hình này. Chưa tái tạo Q25 Fig. 17–18; test chỉ kiểm hàm chạy đúng chiều.
  - [9] Eq. 7: E_a = 31700 − 370,3·C (J/mol), z = 0,55. Như vậy **Q25 đúng**, G23 chép sai thành 307,3. C là C-rate xả không đổi của phép thử (1C = 2 A); với profile UAV có dòng thay đổi, chọn C nào là giả định của mình (🟡).
  - Table 3: B = 31630 / 21681 / 12934 / 15512 tại C/2, 2C, 6C, 10C (bài gọi là "A values"). Bài không cho hàm B(C), nói khó mô tả quan hệ này bằng một tương quan toán học đơn giản ([9] §3.3); B ở C-rate khác là code nội suy tuyến tính giữa bốn điểm, ngoài C/2–10C thì giữ giá trị biên (🟡).
  - Ah = số chu kỳ × DOD × 2 Ah, tức **chỉ tính throughput xả** trên cell A123 26650 (2,2 Ah, hạ định mức xuống 2 Ah). Quy đổi cho pack (🟡, không có trong [9]): Ah_n = Ah_xả,pack × 2/32.
  - Mô hình fit ở 15–60 °C; số liệu 0 °C bị loại vì cơ chế lão hoá có thể khác ([9] §3.1).

### 6.3 Lão hoá pin LCO/graphite dạng túi, khớp từ dữ liệu đo (v0.7, mô hình mặc định)

Thay cho [CA15] (§6.2, cell NMC-LMO của xe lai). [CA15] vẫn chọn được bằng `bata.model = "CA15"`.

**Dữ liệu** (dữ liệu gốc tải từ nguồn khi chạy, repo chỉ lưu bảng rút gọn `ket_qua/du_lieu_pin_*.csv`):

| Nhãn | Cell | Phép thử | Dùng để |
|---|---|---|---|
| [PLN] CALCE | LCO/graphite dạng túi 1,5 Ah, 4,2 V, 144 cell | cất kho ở −40, −5, 25, 50 °C; SOC 0, 50, 100%; khoảng 8 tháng | phần cất giữ |
| [DOE] CALCE, mô tả trong [Di19b] (bài 37) | LCO/graphite dạng túi 3,36 Ah, **4,4 V**, 192 cell | chu kỳ đầy ở 10, 25, 45, 60 °C; xả 0,7C, 1C, 2C; sạc tới khi dòng còn C/5 hoặc C/40; tới 700 chu kỳ | phần chu kỳ, điện trở, điểm gãy |
| [PL] CALCE | như [PLN], 16 cell | sạc xả trong một phần dải SOC, 25 °C | độ sâu xả |
| [Tor] Politecnico di Torino | LiPo LCO/graphite dạng túi **22 Ah**, 4,2 V | chu kỳ đầy 1C, khoảng 24 °C, 1125 chu kỳ | kiểm tra phần dung lượng trước điểm gãy (không dùng để khớp phần này); đồng thời dùng để chọn c_r, q_k và đầu trên của điện trở cell |

Pin LiHV của mình sạc tới khoảng 4,35 V, nằm giữa hai mức 4,2 và 4,4 V ở trên.

**Mô hình** (q: % dung lượng mất; khớp bằng `scripts/khop_lao_hoa_pin.py`):
```
q_cal = k_c · exp[−E_a/R·(1/T − 1/298,15)] · exp[b·(SOC − 0,5)] · (ngày/100)^z_cal
q_cyc = k(T) · DoD^n · (EFC/100)^z_cyc
q     = q_cal + q_cyc                    khi q ≤ q_k
q     = q_k + m·(q_cal + q_cyc − q_k)    khi vượt điểm gãy q_k
ΔR    = c_r · r(T) · Δq
```

| Hệ số | Giá trị | Nhãn |
|---|---|---|
| k_c; E_a; b; z_cal | 2,358%; 27,8 kJ/mol; 0,45; 0,5 | 🟡 [PLN], RMSE 0,57%. z_cal 🔵: bộ hệ số ứng với 0,75 và 1,0 khớp gần tốt như nhau (0,61 và 0,68%), xem `CAL_SETS`. Bốn số đi thành bộ |
| k(T) ở 10 / 25 / 45 / 60 °C | 1,75 / 2,18 / 3,56 / 6,45% sau 100 chu kỳ | 🟡 [DOE], RMSE 0,47%. Ứng với **sạc tới khi dòng còn C/5**; sạc tiếp tới khi dòng còn C/40 thì nhanh gấp trung bình 1,22 lần (`khop_lao_hoa_pin.txt` mục B); riêng ở chu kỳ 500, xả 0,7C thì số đo cho 1,3–1,5 lần (10–45 °C). Nội suy theo T, **không** ép Arrhenius: [Di18] cho thấy nó không khớp trên 10–60 °C |
| z_cyc | 0,63 | 🟡 [DOE] |
| n (độ sâu xả) | 2, khoảng 1–3 | 🔵 suy từ [PL]: sau khi trừ phần cất giữ, xả trong dải 40–60% gần như không gây thêm mất dung lượng |
| q_k; m | 10% (8–20); 8 lần (4–17) | 🔵 [Tor] gãy ở khoảng 10%; [DOE] gãy sau khi mất 4,5–20% (trung vị 14%) ở 45–60 °C. Số đo có điểm gãy khi sạc xả liên tục, và ở nhóm cất 50 °C, sạc đầy (sau 3–5 tháng trung vị mất 11–49%, mô hình chỉ cho 7–9%: **không dùng mô hình cho pin cất đầy ở chỗ nóng**); ba nhóm cất còn lại chưa gãy trong 7–8 tháng. Mặc định áp cho tổng (cất + sạc xả), thử cả trường hợp chỉ áp cho phần sạc xả (`gay_o`) |
| r(T) ở 10 / 25 / 45 / 60 °C | 1,1 / 3,3 / 5,2 / 7,0% điện trở **cell** cho mỗi 1% dung lượng | 🟡 [DOE], điện trở đo sau khoảng 120 s xả nên là cận dưới |
| c_r | **2,8** (1–7); v1.0 dùng 1,5 (1–2,4) | 🔵 Bốn số đo ở khoảng 25 °C, % điện trở tăng cho mỗi 1% dung lượng mất: **3,3** ([DOE], LCO, 120 s); **9,2** ([Tor], một cell LiPo LCO 22 Ah, xung 9 s, trung vị 9 lần đo khi mất 2–15%, tứ phân vị 7,8–11,5; `khop_lao_hoa_pin.txt` mục E); **13** và **23** ([Wg13], hai cell NMC 40 Ah đã già cả do cất ở 25–50 °C, so với một cell mới khác). Danh nghĩa theo [Tor]: đúng loại pin và đúng cỡ. [JR20] đo trên cell LCO 5 Ah bằng xung 100 ms chỉ được khoảng 1,1%; không đưa vào khoảng vì xung quá ngắn, chưa thấy hết phần chuyển điện tích |

**Cách đếm khi bay (v1.0):**
- Số chu kỳ tương đương = (điện lượng sạc và xả trong lúc bay **+ lần sạc lại dưới đất**) / (2 × 32 Ah). Trước v1.0 bỏ sót lần sạc dưới đất.
- Giữa hai chuyến, pin cất ở đúng mức sạc lúc hạ cánh (khoảng 35%) rồi sạc đầy ngay trước chuyến sau (`SOC_store = −1`). Cất đầy là một kịch bản riêng.

**Kiểm tra phần dung lượng với [Tor]:** ở chu kỳ 500 / 700 / 900 / 1000, đo được mất 3,7 / 5,1 / 7,5 / 10,4%, mô hình (chưa có điểm gãy) cho 6,0 / 7,4 / 8,7 / 9,3%. Tính trên mọi lần đo, mô hình cao hơn tới khoảng 3,5 điểm % (quanh chu kỳ 350) cho tới chu kỳ khoảng 925, rồi thấp hơn. Sau chu kỳ 1000 cell sụt nhanh (28% ở chu kỳ 1125), đó là lý do phải có điểm gãy.

**Đối chiếu với mô hình của chính tác giả bộ [DOE]** ([Di19b] Eq. 6, Table 3; `scripts/doi_chieu_bai_goc_pin.py`). Cùng số đo, hai cách khớp khác nhau; xả 0,7C, sạc tới C/40:

| 25 °C, chu kỳ | 100 | 200 | 300 | 400 | 500 | 550 | Tới khi mất 20% (ngoại suy) |
|---|---|---|---|---|---|---|---|
| Đo (trung vị 8 cell) | 2,7% | 4,3% | 5,4% | 6,9% | 8,6% | 8,5% | |
| [Di19b], số mũ 0,714 | 2,7% | 4,4% | 5,9% | 7,2% | 8,5% | 9,0% | khoảng 1030 chu kỳ (đọc Fig. 7a) |
| Của mình × 1,22 | 2,7% | 4,1% | 5,3% | 6,4% | 7,3% | 7,8% | 987 chu kỳ |

- Ở 25 °C hai mô hình ra gần như nhau: trong vùng đo, của mình thấp hơn số đo nhiều nhất 1,3 điểm %; ngoại suy tới mức mất 20% thì lệch khoảng 4%.
- Ở 45 °C, sau khi mất 10%, mô hình của mình **quá bi quan**: chu kỳ 500 đo được mất 14,4%, mô hình cho 25,8%, vì nó cho gãy ở 10% còn cell này gãy muộn hơn.
- **Table 3 của bài gốc lệch với hình của chính bài ở hai chỗ.** Số mũ in là b₁ = 0,774, nhưng Fig. 7(b) và số đo đều ứng với khoảng 0,714; dùng 0,774 thì mức mất dung lượng ở 25 °C cao gấp 1,3–1,6 lần số đo. K₂ và b₂ cũng không cho lại Fig. 7(c): ở 25 °C số hạng hai đạt 0,1 ở khoảng chu kỳ 1065 trên hình, còn tính theo bảng thì ở chu kỳ 1200; ở 60 °C tính theo bảng thì gần bằng 0. Vì vậy mức mất 20% của họ được đọc từ Fig. 7(a). Mình không dùng hệ số nào của bảng này.
- **Dòng xả tới 2C không làm pin già nhanh hơn theo số chu kỳ ở 10–45 °C** ([Di19b] §4), đúng như phép khớp của mình (số mũ −0,06).
- **Chưa chắc pin nào cũng gãy:** cell cùng thông số nhưng dùng chất điện ly polymer dạng gel già nhanh hơn ở 45 và 60 °C mà chưa gãy sau khoảng một tháng thử ([Di19b] Fig. 8). Chỉ phép thử 60 °C có sức nặng (đã mất 25–31% mà không gãy); ở 45 °C mới chạy 250 chu kỳ, trong khi cell thường tới khoảng 550 mới gãy. Chưa biết pack Tattu thuộc loại nào, nên §8.7 thử cả trường hợp không có điểm gãy.

**Kiểm tra số chu kỳ với [Sp23]** (cell LCO/graphite dạng túi Melasta 6,55 Ah, 4,2 V; không dùng để khớp; số đọc từ Fig. 14a và Table 2 của bài). Số chu kỳ đầy tới khi mất 15% dung lượng:

| Nhiệt độ | 5 °C | 15 °C | 25 °C | 35 °C | 45 °C |
|---|---|---|---|---|---|
| Đo, sạc 1C | 417 | 1646 | 1177–1468 | 751 | 331 |
| Đo, sạc 2C | 219 | 1315 | 907–941 | 432–518 | |
| Đo, sạc 3C | | 745 | 797 | 432 | |
| Mô hình | ngoài vùng khớp | 1545 | 1236 | 799 | 567 |

- Từ 15 tới 35 °C, sạc 1C: mô hình khớp trong khoảng 10%.
- Ở 45 °C mô hình quá lạc quan. **Ở 5 °C cell hỏng nhanh gấp 3–4 lần** so với 15 °C, điều mà mô hình không tả được, nên phải sạc khi pin ấm. Sạc nhanh hơn 1C cũng làm cell già nhanh hơn, và mô hình cũng không tính.
- **Điện trở lúc mất 15% dung lượng** so với lúc mới: 1,28 lần (5 °C), 1,97 (15 °C), 2,95 (25 °C), 4,0 (35 °C), tức từ khoảng 2 tới 20% cho mỗi 1% dung lượng **trên cùng một loại cell**. Đây là bằng chứng mạnh nhất cho việc không suy được điện trở từ dung lượng.

**Hạn chế:**
- Phần cất giữ chỉ có 8 tháng số đo. Tuổi thọ vài năm là **ngoại suy**.
- Ở 50 °C và SOC 100% cell hỏng hẳn sau khoảng 5 tháng (còn 43–63% dung lượng); mô hình không tả được trường hợp này, nó cho kết quả quá tốt.
- Dòng xả thử cao nhất là 2C; pack của mình lên tới 4–6C trong khoảng 10 s lúc cất cánh. Chưa có số đo cho vùng này.
- Phần chu kỳ đã gồm sẵn thời gian của phép thử, nên cộng thêm phần cất giữ là hơi tính trùng (thiên về an toàn).
- Dung lượng ban đầu của [PLN] lệch khoảng 1,2% so với các lần đo sau (cell để ở SOC 0% còn "tăng" 1,2%); phép khớp có số hạng bù cho độ lệch này.
- **Quan hệ giữa điện trở và dung lượng chênh nhau 5–7 lần giữa các bộ số đo**, do loại cell, lịch sử già và cả cách đo, nên biết pin mất bao nhiêu dung lượng không đủ để biết nó còn hạ cánh được không. Vì vậy giới hạn hạ cánh ở §8.6 tính theo **điện trở đo được**, còn mức mất dung lượng chỉ là số quy đổi.
- Tỉ lệ điện trở của [DOE] và [Tor] lấy từ phép thử chu kỳ, áp cho cả phần cất giữ là giả thiết: trở kháng của [PLN] nhiễu quá, không dùng được. [Wg13] cell B già chủ yếu do cất (200 chu kỳ, 18 tháng ở 25–50 °C) có tỉ lệ 13%, tức cất kho cũng làm điện trở tăng.

## 7. Môi trường

| Thành phần | Mô hình | Nguồn |
|---|---|---|
| Khí quyển 0–11 km | T = 288,15 − 0,0065H; p = 101325·(T/288,15)^5,25588; ρ = p·M₀/(R*T); H = r₀Z/(r₀ + Z) | 🟢 [US76] Table 2, 4; Eq. 18, 23, 33a, 42 (công thức gộp tính từ các phương trình gốc) |
| Ngày nóng / lạnh | Dịch T ở cùng p | 🔵 lựa chọn mô hình hoá, không thuộc tiêu chuẩn. Dùng làm tham số kịch bản |
| Gió nền theo độ cao | u_w = u₂₀·ln(h/z₀)/ln(20/z₀), z₀ = 2 ft (0,61 m) | 🟢 MIL-F-8785C §3.7.3.2 |
| Gió rối | Dryden, bộ lọc H_u, H_v, H_w, rời rạc hoá bằng ZOH | 🟢 MIL-F-8785C §3.7.1.2; [Ma18] Eq. 9, §V.A |
| Tham số rối, h < 1000 ft AGL (305 m) | L_w = h; L_u = L_v = h/(0,177 + 0,000823h)^1,2 [ft]; σ_w = 0,1·u₂₀; σ_u = σ_v = σ_w/(0,177 + 0,000823h)^0,4 | 🟢 MIL-F-8785C §3.7.3.4, Fig. 10–11 |
| Cường độ rối | u₂₀ = 15 / 30 / 45 kt (nhẹ / vừa / mạnh) | 🟢 MIL-F-8785C Fig. 9. **Tham số kịch bản** |
| h > 2000 ft | L = 1750 ft, σ theo Fig. 7 | 🟢 MIL-F-8785C §3.7.2 |
| 1000–2000 ft | Tiêu chuẩn không quy định; dùng dạng MIL-F-8785B: L_u = L_v = 1750^(2/3)·h^(1/3), không có khoảng trống | 🟢 [Ma18] §III |
| Tần số cập nhật gió giật | [Ma18] khuyên không quá 2V/(60c̄) ≈ 2,4 Hz với mô hình chất điểm. Ở đây gió vào ở 10 Hz, tích phân 0,05 s, rồi công suất lấy **trung bình mỗi giây** trước khi đưa vào EMS, nên phần nhanh hơn 1 Hz không tới fuel cell | 🟢 [Ma18] §IV.D; 🟡 c̄ = 0,29 m. Với máy bay có đuôi, bài khuyên bước sóng ≥ 120 lần khoảng cách cánh–đuôi, chặt hơn nhiều; thử ở §8.4 |
| Độ cao, nhiệt độ, độ ẩm → FC | xem §5.1 | 🔵 [13], [12], [At17] |

- Khí quyển dùng độ cao so với mực nước biển (MSL); gió rối dùng độ cao so với mặt đất (AGL). Cần phân biệt trong code.

### 7.1 Gió giật, gió đứng và bộ điều khiển bay (v0.10)

**Vì sao thêm:** bản trước chỉ cho gió giật dọc đổi vận tốc không khí và bỏ qua gió đứng. Nhưng giữ độ cao trong luồng khí đi xuống w thì phải leo so với không khí, tốn thêm W·|w|/η ≈ 360 W cho mỗi 1 m/s, hơn một nửa công suất hành trình.

**Mô hình** (`uavsim/gio.py`): chất điểm dọc, lực nâng theo góc tấn (C_Lα = 2πAR/(AR + 2) = 5,4 /rad, 🟡 lý thuyết cánh hữu hạn), bước 0,05 s. Bộ điều khiển là TECS của [PX4] v1.15.4 với tham số mặc định (🟢); cả hai UAV đo gió dưới đây đều dùng Pixhawk. Kiểm tra: gió đứng đều ±0,5 m/s cho công suất lệch dưới 6% so với cân bằng năng lượng (test tự động).

**Ba nguồn gió:**

| Nguồn | Đo thế nào | σ_u / σ_w mỗi chuyến (m/s) | Tương đương Dryden, u₂₀ |
|---|---|---|---|
| **RAAVEN** ([Cl22]): UAV cánh bằng 2,3 m, bờ hồ Michigan, 5/2021 | đầu đo 5 lỗ; 12 chuyến, mỗi chuyến 51–87 phút dùng được | 0,64–1,90 / 0,21–1,10 | 4–21 kt |
| **BLUECAT5** ([Ba20]): UAV cánh bằng, thung lũng San Luis (Colorado), 7/2018 | đầu đo 5 lỗ; 7 chuyến, mỗi chuyến 17–32 phút dùng được | 0,50–1,63 / 0,20–0,90 | 4–17 kt |
| **Dryden** (MIL-F-8785C) ở 100 m, u₂₀ = 15 / 30 / 45 kt | mô hình | 1,1 / 2,1 / 3,2 và 0,8 / 1,5 / 2,3 | nhẹ / vừa / mạnh |

- **Thư viện gió (v1.0):** 19 chuyến đo thật, lưu ở `ket_qua/gio_thu_vien_*.npz` (chỉ chuỗi rối đã xử lý, không lưu dữ liệu gốc). Mỗi chuyến bay mô phỏng lấy một chuyến đo và một điểm bắt đầu ngẫu nhiên, ghép nối êm khi chuỗi ngắn hơn chuyến bay. Trước v1.0 chỉ có 4 chuỗi, nên các tỉ lệ "đạt" cũ không nói được gì về gió.
- **Vì sao Dryden:** cùng von Kármán, đây là chuẩn cho mô phỏng gió trên đất liền; [CW19] §3 dẫn hai nghiên cứu cho thấy cả hai vẫn hợp lý với UAV nhỏ bay thấp. [CW19] chọn von Kármán vì khớp phổ tốt hơn; ở đây dùng Dryden vì có dạng bộ lọc chính xác.
- **Hai bộ đo độc lập đều rơi vào mức "nhẹ" của Dryden**, thỉnh thoảng gần "vừa". Vậy Dryden nhẹ là điều kiện thường gặp trong hai bộ này; vừa và mạnh là thử thách.
- Khác biệt: thang dài gió đứng đo được khoảng 35–80 m ở hầu hết các chuyến, ngắn hơn 100 m của Dryden ở độ cao 100 m.
- Xử lý (`scripts/rut_du_lieu_gio.py`): RAAVEN dùng cờ đo gió của tác giả, giữ cả lúc lượn vòng; BLUECAT5 chỉ giữ đoạn bay thẳng từ 40 s vì [Ba20] cảnh báo sai số khi vòng gấp. Bỏ trung bình trượt 300 s, giả thiết rối đông cứng của Taylor, lấy mẫu lại theo quãng đường.
- Hạn chế: cả hai đợt đo chọn ngày bay được, nên **không có gió mạnh hay giông**. [Ba20] cảnh báo sai số gió khi vòng gấp. Một phần dao động đo được là nhiễu đầu đo.

## 8. Kiểm chứng và kết quả

### 8.1 Kiểm chứng với Q25 và kiểm tra số

1. **Tái tạo Q25 Fig. 5.** Sai số mục tiêu < 5% mỗi pha. Riêng cất cánh đang lệch −6% (§4).
2. **Kiểm tra H₂** (🟡 tính lại với đường phân cực fit):
   - 690 W trên bus cần 711 W từ FC, tức 237 W mỗi stack. Từ đường fit, điểm làm việc là 9,03 A và 26,25 V.
   - Lượng H₂: 3 × 40 × 9,03 × 6,27·10⁻⁴ ≈ 0,68 g/min.
   - Như vậy 104 g chỉ đủ khoảng **153 phút** nếu FC cấp toàn bộ công suất hành trình, chưa kể P_aux,fc và tổn thất purge. Mô phỏng xác nhận: bám tải ở 21 m/s bay được nhiều nhất 2,2 h khi nguồn còn mới (§8.5); 3 h của Q25 chỉ đạt khi pin gánh thêm và bay chậm hơn.
3. **Chưa làm:** tái tạo xu hướng lão hoá pin ở Q25 Fig. 17–18. `scripts/kiem_chung_q25.py` chỉ kiểm Fig. 5, lượng H₂ và nhiệm vụ 3 h bám tải (cấu hình `Q25_SET`).
4. **Số đo từng linh kiện:** sụt áp pin (§5.3), lão hoá pin (§6.3), fuel cell và siêu tụ (§6.1, §5.4, `scripts/kiem_lao_hoa_fc_sieu_tu.py`).
5. **Test tự động** (`tests/`): bảo toàn năng lượng, giới hạn, công thức hạ cánh, mốc tối ưu không tệ hơn cách nào, và các lỗi đã sửa ở v1.0.

### 8.2 Lựa chọn khi cài đặt code (thư mục `uavsim/`)

Các chỗ mô hình chưa nói rõ, code phải chọn. Mỗi chỗ có lý do:

| Chỗ | Lựa chọn | Lý do |
|---|---|---|
| Vùng công suất của lão hoá FC | So công suất net mỗi stack với **công suất lớn nhất hiện tại** của stack | 🟡 lựa chọn của đề tài: stack già chạy hết sức thì đang ở vùng tải cao. [Hu20] viết ngưỡng theo công suất định mức (cách đó là cách dùng trước v1.0, 300 W cố định) |
| Ba stack | Giống nhau, chia đều công suất, chung một trạng thái lão hoá | 🟡 Q25 không mô tả cách chia |
| Start-stop | 1 lần mỗi nhiệm vụ, FC luôn bật trong nhiệm vụ | 🟢 [14] §4.3.1, §4.3.3 |
| Hình dạng pha chuyển tiếp | Giảm tuyến tính từ P_hover về P hành trình | 🟡 đơn giản hoá Q25 Fig. 5b |
| Pha leo / hạ khi h_cruise > 0 | Góc leo là **tham số kịch bản** (mặc định 3°) | Q25 không có pha leo; độ cao là tham số kịch bản (§1) |
| Gió giật | Cả u_g và w_g đi qua động lực học dọc và bộ điều khiển bay | §7.1 |
| Dryden | Chỉ cài h < 1000 ft AGL (305 m) | Tầng cao hơn cần σ theo MIL-F-8785C Fig. 7, chưa có số |
| Lão hoá pin qua nhiều nhiệm vụ | Phương pháp throughput tương đương khi a_C đổi | 🟡 giữ S_loss liên tục khi tham số nhiệm vụ đổi |
| Vòng đời | Ngoại suy theo khối (mặc định 50 nhiệm vụ), mô phỏng lại sau mỗi khối | 🟡 lão hoá mỗi nhiệm vụ < 0,1% EoL |

### 8.3 Giá linh kiện (tra ngày 21–22/12/2026)

| Linh kiện | Giá dùng | Khoảng thử | Nguồn |
|---|---|---|---|
| Fuel cell, 3 stack | **6.000 USD** (2.000 USD mỗi stack) | 1.500–8.745 USD | Giá niêm yết stack làm mát khí 100–500 W: Hefei Sinopower, made-in-china.com (một giá chung cho cả dải công suất, giá thật phải hỏi hãng). Đầu trên: Horizon H-300 trọn bộ 2.915 USD (fuelcellstore.com). Đầu dưới là giả định 500 USD mỗi stack nếu mua nhiều hoặc chỉ thay MEA (⚪ chưa có báo giá) |
| Pack Tattu 6S HV 32 Ah | **638 USD** (579,82 €, quy đổi 1,1 USD/€) | 400–1.000 USD | gensace.de. Tỉ giá tham chiếu của ECB ngày 22/12/2026 là 1,069 USD/€, tức 620 USD; chênh 3%, nằm trong khoảng thử và không làm đổi lịch thay (§8.7) |
| H₂ | **35,47 USD/kg** | 10–200 USD/kg | Bình quân trạm xe ở California, quý 2/2025 (CEC-600-2026-022, tr. 25–26). Chưa có giá H₂ đóng bình công khai |
| Siêu tụ BCAP0350 | 10,64 USD/cell | | DigiKey (kết quả tra cứu, chưa mở được trang) |
| Điện | 0,20 USD/kWh | chưa thử (khoảng hợp lý 0,08–0,40) | ⚪ giả thiết; tính tay khoảng 0,1 USD mỗi chuyến nên ảnh hưởng nhỏ |

### 8.4 Nguồn đã già thì chia tải thế nào (`scripts/nc1_chia_tai.py`)

**Ba mức già** dùng xuyên suốt: *mới*; *già vừa* (fuel cell x = 0,6, mất khoảng 14% công suất lớn nhất; pin mất 8%); *già* (x = 1,2, mất khoảng 24%; pin mất 15%). 80% phần già của fuel cell là do cất kho.

**Chi phí mỗi chuyến** = H₂ + phần fuel cell già thêm khi chạy + phần pin già thêm do sạc xả + điện. Cách nào (trừ A, A60) hạ cánh với pin dưới 35% thì cộng thêm lượng H₂ tương ứng phần pin dùng lố. Phần già khi cất kho không tính ở đây: của fuel cell thì giống nhau giữa các cách bay; của pin thì cách nào hạ cánh với pin đầy hơn (bám tải) già nhanh hơn một chút khi cất (§6.3), bỏ qua phần này là bất lợi cho HS. Tiền hao mòn fuel cell chia theo mức già lúc thay ở §8.7 (x = 1,7). Chuyến 2 giờ, 21 m/s, ngày 15 °C, trung bình 6 chuyến gió đo thật. Trời mát hơn thì mức già này còn hạ cánh được không là do điện trở pin (§8.6): pack "già" ở đây khoảng 27 mΩ, ở 5 °C đã quá giới hạn.

| Cách bay | Mới | Già vừa | Già |
|---|---|---|---|
| A, bám tải | 5,31 (+73%) | 5,20 (+57%)* | 4,79 (+25%) |
| A60, bám tải có lọc | 4,58 (+49%) | 4,76 (+43%)* | 4,60 (+20%) |
| B, pin gánh 220 W | 4,26 (+39%) | 4,58 (+38%) | 4,69 (+22%) |
| E, gánh 220 W + lọc | 3,22 (+5%) | 3,58 (+8%) | 4,03 (+5%) |
| NT, hai mức có trễ | 3,52 (+15%) | 4,02 (+21%) | 4,11 (+7%) |
| ECMS thích nghi | 3,11 (+1%) | 3,35 (+1%) | 4,03 (+5%) |
| **HS, công suất không đổi** | **3,08 (dưới +1%)** | **3,33 (dưới +1%)** | **4,10 (+7%)** |
| DP, mốc tối ưu | 3,07 | 3,32 | 3,83 |

Đơn vị USD; trong ngoặc là % đắt hơn mốc tối ưu. Mọi ô đều đạt 6/6 chuyến. *Có chuyến gần hết H₂ (A: 4/6, A60: 6/6), phải tắt fuel cell sớm rồi bay nốt bằng pin. Hình: [ket_qua/hinh_3_so_voi_toi_uu.png](ket_qua/hinh_3_so_voi_toi_uu.png).

- **Giữ fuel cell ở một mức công suất không đổi là đủ tốt:** ngang mốc tối ưu khi mới và già vừa, đắt hơn 7% khi già; ngang ECMS mà không cần mô hình trong bộ điều khiển. So với bám tải thì rẻ hơn 42% (mới), 36% (già vừa), 14% (già) với hệ số danh nghĩa. Khi mọi hệ số cùng đổi, trung vị còn 30%, 20% và 5% (§8.10).
- Phần lợi đến từ hai việc: để pin gánh một phần (A → B) và không bắt fuel cell chạy theo gió (B → E → HS). Khi nguồn đã già thì chủ yếu còn phần thứ hai (B → E, −14%).
- **Khi nguồn già, HS không phải cách rẻ nhất:** E và ECMS (4,03) nhỉnh hơn HS (4,10) khoảng 2%. E rẻ hơn vì giữ fuel cell quanh ngưỡng tải cao 0,8, còn HS chạy ở khoảng 0,9 công suất lớn nhất suốt hành trình. ECMS cũng chạy trên 0,8 nhưng tốn ít H₂ hơn vì chỉ chừa 35% pin, còn HS tự nâng lên 39%: pack đã già (27 mΩ) nằm đúng giới hạn khi chừa 35% (khoảng 2 trong 4 điểm % này là do biên 0,01 V/cell ở §5.5). Mốc tối ưu cũng chỉ chừa 35% và không bị ràng buộc bởi ngưỡng điện áp. HS được chọn vì đơn giản, rẻ nhất khi nguồn mới hoặc già vừa, và khi già bay được lâu hơn E một chút (khoảng 3%, `nc2_toc_do_bay_2.txt`). So với ECMS thì chưa tính thời gian bay dài nhất.
- Khoảng cách tới mốc khi già: 7% với luật hao mòn nhảy bậc ở 0,8 công suất lớn nhất; 2% nếu luật này chuyển dần trong ±0,1; 10% nếu phần già khi chạy nhanh hơn (k_dung 0,84).
- **Hại do đổi tải là con số chưa chắc nhất** (§6.1). Mô hình danh nghĩa tính 0,22 µV cho mỗi chu kỳ đầy đủ; các số tự tính từ hai bài khác lớn hơn nhiều: 3 µV (đầu trên của [Yo24]), 46 µV (ba cell tốt của [Ph19]) và 164 µV (cả năm cell). Lấy số lớn hơn thì cách giữ công suất không đổi càng hơn bám tải và các cách pin gánh đều (USD mỗi chuyến, phần 2 và 5). Riêng ECMS: ở 3 µV thì HS rẻ hơn 4% khi mới nhưng đắt hơn 3% khi già; ở 46 và 164 µV thì ECMS không hoàn thành phần lớn số chuyến:

| | Mới: 0,22 µV | 3 | 46 | 164 | Già: 0,22 µV | 3 | 46 | 164 |
|---|---|---|---|---|---|---|---|---|
| Bám tải | 5,31 | 19,6 | 241 | 848 | 4,79 | 9,5 | 83 | 283 |
| Pin gánh 220 W + lọc 60 s | 3,22 | 4,87 | 30 | 100 | 4,03 | 4,90 | 18 | 55 |
| HS, phát hết sức khi cất và hạ cánh | 3,10 | 3,42 | 8,3 | 22 | **4,10** | **4,19** | **5,5** | **9,2** |
| HS, giữ đều cả khi cất và hạ cánh | **3,08** | **3,22** | **5,4** | **11,5** | 4,10 | 4,16 | 5,1 | 7,7 |
| Mốc tối ưu | 3,07 | 3,15 | 4,2 | 7,0 | 3,83 | 3,93 | 4,8 | 7,1 |

  In đậm là bản mà quy tắc ở §5.5 tự chọn: khi mới thì giữ đều được, khi già (27 mΩ) thì phải phát hết sức lúc cất và hạ cánh. So với mốc tối ưu, bản đó đắt hơn 2 và 7% (3 µV), 31 và 14% (46 µV), 65 và 29% (164 µV) khi mới và khi già; bám tải thì đắt gấp 2,3 tới 74 lần HS. Nếu đổi tải gần như vô hại thì HS vẫn rẻ hơn bám tải 27% khi mới và 7% khi già.
- **Gió giật ngắn không quyết định kết luận** (`scripts/nc9_tan_so_gio.py`). Theo [Ma18], mô hình chất điểm chỉ nên nhận gió có bước sóng từ 60 c̄ (17 m với máy bay này) hoặc từ 120 l_T (150 m nếu l_T = 1,25 m; ⚪ giả định, không có bản vẽ máy bay). Đuôi cách cánh khoảng 4,3 c̄, mà [Ma18] chỉ coi là gọn khi không quá 2 c̄, nên phải theo mốc 150 m. Các số ở trên dùng hết gió đo được. Lọc bỏ phần ngắn hơn rồi bay lại sáu chuyến với bốn cách bay (bám tải, bám tải có lọc, pin gánh có lọc, HS); tốc độ bay, quy tắc cho bay và lịch thay chưa thử lại theo cách này:

| USD mỗi chuyến: mới / già vừa / già | Giữ hết gió đo được | Chỉ giữ từ 17 m | Chỉ giữ từ 150 m |
|---|---|---|---|
| Bám tải | 5,31 / 5,20 / 4,79 | 5,32 / 5,20 / 4,80 | 5,14 / 5,10 / 4,74 |
| Pin gánh 220 W + lọc 60 s | 3,22 / 3,58 / 4,03 | 3,24 / 3,60 / 4,06 | 3,24 / 3,61 / 4,08 |
| HS | 3,08 / 3,33 / 4,10 | 3,09 / 3,34 / 4,12 | 3,10 / 3,36 / 4,14 |
| **HS rẻ hơn bám tải** | **42 / 36 / 14%** | **42 / 36 / 14%** | **40 / 34 / 13%** |

  Mọi ô đều đạt 6/6 chuyến. Phần gió dài mang gần hết dao động công suất: độ lệch chuẩn khi hành trình 135 W giữ hết gió, 127 W khi chỉ giữ từ 150 m.
- **Không cần chỉnh thường xuyên, và không cần cho fuel cell phát hết sức lúc cất, hạ cánh.**
  - Với hệ số danh nghĩa, chỉnh mỗi 5 phút hay đặt một lần cho cả chuyến tốn như nhau (chênh dưới 2%). Ở mức 46 µV thì chỉnh mỗi 5 phút tốn hơn đặt một lần 23% khi mới.
  - Chỉnh mỗi 30 phút giữ SOC lúc hạ cánh trong khoảng 1 điểm % quanh mức chừa; đặt một lần cho cả chuyến thì lệch từ −1 tới +6 điểm %. Thêm một lần chỉnh cuối khi còn 10 phút đỡ được 0–1% chi phí với hệ số danh nghĩa; nếu đổi tải hại nhiều (46–164 µV) thì đỡ 5–9% khi mới và già vừa, 2–4% khi già.
  - **Điều bắt buộc là chuyến kéo dài quá dự kiến thì phải chỉnh tiếp** (mỗi 10 phút): chuyến dài thêm 10% mà không chỉnh tiếp thì chỉ 54% số chuyến đạt, có chỉnh tiếp thì 93% (biên 5%, §8.8).
  - Giữ fuel cell đều cả trong các pha thẳng đứng làm điện áp pin lúc hạ cánh thấp hơn 0,02–0,04 V/cell, đổi lại bớt được khoảng một nửa số lần đổi tải.
  - Vì vậy **bản đề xuất, và là bản dùng ở mọi mục sau, là chỉnh mỗi 30 phút, giữ đều suốt chuyến nếu điện áp dự kiến khi làm vậy vẫn đạt ngưỡng; không thì cho fuel cell phát hết sức lúc cất và hạ cánh, và chừa thêm pin nếu vẫn chưa đủ** (§5.5). Giới hạn hạ cánh ở §8.6 là giới hạn khi fuel cell đã phát hết sức.
- **Khi nguồn già, khoảng cách giữa các cách bay thu hẹp**, vì fuel cell già phải chạy gần hết sức dù chia kiểu nào. Lúc đó đòn bẩy lớn hơn là tốc độ bay (§8.5).
- **Bám tải nằm sát giới hạn H₂:** 91 g khi mới; khi già vừa thì 4/6 chuyến chạm 97% bình, phải tắt fuel cell trước khi hạ cánh. Pin lúc đó còn khoảng 70% nên vẫn bay nốt được.
- Độ dài chuyến khác (1; 1,5 và 2,5 giờ, 3 chuyến gió mỗi trường hợp): HS cách mốc 0–3% ở mọi trường hợp bay được; chỗ cách xa nhất vẫn là 7%, ở chuyến 2 giờ khi nguồn già (bảng trên). Ở 2,5 giờ bám tải đạt 3/3 chuyến khi mới, 1/3 khi già vừa, 0/3 khi già; HS đạt hết khi mới và già vừa, còn khi già thì mọi cách, kể cả mốc tối ưu, đều hụt pin. 3 giờ ở 21 m/s thì không cách nào đạt, kể cả mốc; muốn bay 3 giờ phải chậm lại (§8.5).

### 8.5 Nguồn đã già thì bay nhanh hay chậm (`scripts/nc2_toc_do_bay.py`)

Ngày 15 °C, trung bình 4 chuyến gió đo thật (§8.4 dùng 6 chuyến nên số cùng ca lệch nhau chút ít). Hành trình dài nhất là trị nhỏ nhất trong 4 chuyến đó.

| HS, chuyến 2 giờ, USD | 17 m/s | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|
| Mới | 2,35 | 2,48 | 2,64 | 2,84 | 3,07 | 3,35 |
| Già vừa | 2,50 | 2,64 | 2,82 | 3,04 | 3,31 | 3,99 |
| Già | 2,71 | 2,87 | 3,08 | 3,58 | 4,09 | 4,55 |

| Hành trình dài nhất, giờ (km) | 18 m/s | 19 m/s | 20 m/s | 21 m/s |
|---|---|---|---|---|
| HS, mới | 3,70 (240) | 3,44 (235) | 3,18 (229) | 2,92 (221) |
| HS, già vừa | 3,44 (223) | 3,18 (218) | 2,96 (213) | 2,70 (204) |
| HS, già | 3,11 (201) | 2,88 (197) | 2,62 (189) | 2,40 (182) |
| Bám tải, mới | 3,59 (233) | 3,33 (228) | 3,07 (221) | 2,81 (212) |
| Bám tải, già vừa | 3,25 (211) | 3,00 (205) | 2,70 (194) | 2,37 (179) |
| Bám tải, già | 2,96 (192) | 2,74 (187) | 2,51 (181) | 2,33 (176) |

Quãng đường tính trong không khí, gió nền bằng 0. Mọi cách đều được bay nốt bằng pin tới SOC 0,30 sau khi gần hết H₂.

- **HS chỉ bay lâu hơn bám tải 3–14%:** 3–4% khi mới, 6–14% khi già vừa, 3–5% khi già. Tổng năng lượng mang theo như nhau nên khoảng cách không lớn. Bảng của v1.0 cho khoảng cách lớn hơn nhiều vì tính "hết H₂" là hỏng dù pin còn khoảng 70% (§8.11).
- **Bay chậm lại có lợi ở mọi mức già** (khi bay kiểu HS): từ 21 xuống 19 m/s, chuyến 2 giờ rẻ hơn 14% khi mới, 15% khi già vừa, 25% khi già với hệ số danh nghĩa. Khi các hệ số cùng đổi thì "càng già càng lợi" chỉ chắc từ mới sang già vừa (§8.10). Tốc độ rẻ nhất cho cùng một quãng đường gần như không đổi theo mức già (17–18 m/s).
- **Nguồn già bay ở 19 m/s đi được khoảng 2,9 giờ, ngang nguồn mới bay ở 21 m/s** (sai số dò ±0,04 giờ), nhưng quãng đường ngắn hơn: 197 so với 221 km.
- **Lợi ích lớn này là cho nhiệm vụ tính theo thời gian** (quan sát, tuần tra). Tính theo cùng quãng đường 151 km khi gió nền bằng 0 thì 19 m/s chỉ rẻ hơn 21 m/s 4% khi mới, 5% khi già vừa, 14% khi già. Với quãng đường ngắn hơn, tính tay cho thấy lợi thế của bay chậm mất đi khi gió nền ngược quá khoảng 6–7 m/s (mới, già vừa) hoặc 11–13 m/s (già) (🟡); còn 151 km trong gió ngược cỡ đó thì đã sát hoặc vượt sức bay.
- Mức lợi khi già không phải do luật hao mòn nhảy bậc: cho luật này chuyển dần trong ±0,1 thì vẫn rẻ hơn 22%.
- Tốc độ 19 m/s bằng 1,27 lần tốc độ thất tốc. Giữ trên mức nào là đủ an toàn phải do người vận hành quyết định; cột 17 m/s (1,13 lần) chỉ để thấy xu hướng, không phải khuyến nghị.
- **Phần không mới và phần mới:** tối ưu tốc độ bay cùng việc chia công suất trên UAV cánh bằng đã có khi nguồn còn mới ([Ti24]; [Ti23] còn cho lời giải bay khoảng 15 m/s, sát giới hạn dưới của bài toán đó). Phần thêm ở đây là nguồn **đã già**: bay chậm vẫn có lợi ở mọi mức già, và chỉ khi fuel cell được chạy đều.
- **Với bám tải thì không như vậy:** khi nguồn đã già, bay 19 m/s tốn ngang 21 m/s (4,81 so với 4,79 USD cho cùng 2 giờ) và đắt hơn 10% cho cùng 151 km. Bay chậm khi đó chỉ kéo dài được thời gian bay.
- Kết quả dựa trên đường lực cản suy từ một điểm công suất của Q25 với hệ số Oswald 0,60–0,77; hướng của kết luận cho chuyến 2 giờ không đổi trong cả khoảng này, còn phần cùng quãng đường và hành trình dài nhất thì chưa thử lại.

### 8.6 Pin đã già thì còn cất, hạ cánh được không; chừa pin, sấy, giữ ấm và siêu tụ (`scripts/nc4_cat_ha_canh.py`, `scripts/nc8_pin_nho_sieu_tu.py`)

*Viết lại ở v1.1. Kết luận của v1.0 cho phần này sai khi trời mát hoặc lạnh (§8.11).*

**Lúc hạ cánh thường là chỗ điện áp pin thấp nhất** vì pin gần cạn (nếu có sấy trước khi bay thì lúc này pin cũng đã nguội đi). Khi fuel cell còn mới và giữ được pin gần đầy, hoặc khi trời rất lạnh, thì chỗ thấp nhất là lúc cất cánh. **Thứ quyết định là điện trở của pin, không phải dung lượng**, nên giới hạn được tính theo điện trở của cả pack ở 25 °C, SOC 50–70%, dòng nhỏ, xung dài khoảng 30 s (cách đo và quy đổi ở §5.5). Pack mới danh nghĩa là 12 mΩ. [R26] cũng thấy điện trở giới hạn pin UAV trước dung lượng (20 trên 21 cell của bộ số liệu mà bài đó dùng); phần thêm ở đây là trị số cho phép theo nhiệt độ.

**Điều kiện chung của các bảng dưới:** chuyến 2 giờ, **lặng gió cả chuyến, một lần hạ cánh, công suất treo đúng 2850 W**; fuel cell phát hết sức lúc cất và hạ cánh; pin mất 15% dung lượng (mất 0–25% thì giới hạn chỉ đổi 1–2 mΩ); h = 8 W/(m²·K). Gió giật khi hành trình làm pin nóng thêm nên điện áp hạ cánh thật thường cao hơn một chút (§5.5). Số H₂ và số về hỏng một stack lấy từ `nc8`, có gió đo thật khi hành trình.

Hình: [ket_qua/hinh_6_ha_canh_khi_pin_gia.png](ket_qua/hinh_6_ha_canh_khi_pin_gia.png).

**a) Quy tắc cho bay ở §5.5 cho phép điện trở pack tới đâu** (mΩ; dự kiến ≥ 3,15 V/cell lúc hạ, ≥ 3,20 lúc cất; mức chừa pin tự chọn, trong ngoặc là mức chừa khi sát giới hạn):

| Ngoài trời | −10 °C | −5 | 0 | 5 | 10 | 15 |
|---|---|---|---|---|---|---|
| Fuel cell mới | 15 (70%) | 18 (68%) | 22 (65%) | **26** (63%) | 30 (62%) | **35** (59%) |
| Fuel cell đã già (mất 24% công suất) | 10 (55%) | 14 (56%) | 18 (58%) | **22** (59%) | 28 (61%) | **33** (62%) |
| Fuel cell mới, sấy pin tới 25 °C trước khi bay | 25 (85%) | 30 (85%) | 35 (85%) | 40 (85%) | 46 (85%) | 48 (79%) |
| Fuel cell đã già, sấy pin | 14 (55%) | 17 (56%) | 21 (58%) | 25 (59%) | 30 (61%) | 36 (62%) |

- **Bảng trên dừng ở fuel cell mất 24% công suất. Già hơn nữa thì giới hạn giảm nhanh**, vì fuel cell không giữ nổi mức chừa: ở 15 °C là 32 mΩ khi mất 24%, 30 mΩ khi mất 26% và 28 mΩ khi mất 29% (lưới của `nc5_thay_linh_kien.py`, xuất bằng `so_lieu_hinh.py` phần 3). Lịch thay ở §8.7 dùng fuel cell tới 30%, nên cuối đời fuel cell thì chính giới hạn này buộc phải thay pin.
- **Pin già thì cần fuel cell còn khoẻ, và ngược lại.** Fuel cell mới giữ được pin gần đầy suốt chuyến nên pin già vẫn hạ cánh được; fuel cell đã già thì buộc phải xả pin. Vì vậy trời càng lạnh càng không nên để hai linh kiện cùng già.
- Fuel cell mới thì chỗ giới hạn là lúc cất cánh (pin lạnh nhất), nên **sấy pin trước khi bay thêm được 10–16 mΩ**. Fuel cell đã già thì chỗ giới hạn vẫn là lúc hạ, sấy trước chỉ thêm 2–4 mΩ.
- **Các số trên chỉ đủ cho một lần hạ cánh.** Muốn giữ cùng ngưỡng cả khi phải bỏ lần hạ đầu, vọt lên rồi hạ lại, và chừa nhiều pin nhất có thể:

| Hạ được cả lần hai, cùng ngưỡng cho bay | −10 °C | −5 | 0 | 5 | 10 | 15 |
|---|---|---|---|---|---|---|
| Fuel cell mới, chừa 75% | 11 | 14 | 17 | 20 | 24 | 28 |
| Fuel cell đã già, chừa hết mức (55–60%) | 7 | 10 | 12 | 15 | 19 | 23 |
| Fuel cell đã già, chừa 35% | 6 | 8 | 10 | 12 | 15 | 18 |

  Tức mất thêm 3–10 mΩ, và từ 0 °C trở xuống với fuel cell đã già thì ngay pack mới (12 mΩ) cũng không còn dư. **Quy tắc ở §5.5 chỉ tính một lần hạ**; đưa sẵn lần hạ thứ hai vào quy tắc thì an toàn hơn bao nhiêu và mất gì, xem §8.8e. Đây là điều kiện khó nhất trong các điều kiện đã thử.

**b) So các biện pháp**, điện trở lớn nhất (mΩ) để điện áp còn từ 3,0 V/cell (ngưỡng do đề tài đặt, §5.2; không có phần dư cho sai số), fuel cell đã già, chừa 35% trừ khi ghi khác:

| Ngoài trời | −10 °C | −5 | 0 | 5 | 10 | 15 | 25 |
|---|---|---|---|---|---|---|---|
| **Bay luôn** | 14 | 17 | 21 | **25** | 30 | **35** | 48 |
| **Chừa 65% pin** | 15 | 19 | 24 | **29** | 35 | **40** | |
| Lắp siêu tụ 10S2P (kèm DC/DC, đã già) | 15 | 19 | 23 | 27 | 32 | 38 | 51 |
| Sấy tới 25 °C trước khi bay | 17 | 20 | 24 | 28 | 32 | 37 | 48 |
| Sấy và chừa 65% | 20 | 24 | 28 | 33 | 38 | 44 | |
| Giữ ấm bằng khí thải fuel cell, +10 °C | 19 | 22 | 26 | 30 | 35 | 40 | |
| Sấy, rồi giữ ấm bằng khí thải, +20 °C | 34 | 39 | 44 | 50 | 54 | 53 | |
| Sấy và bọc cách nhiệt (h = 2, 🔵 giả thiết) | 41 | 44 | 46 | 48 | 51 | 53 | 52 |
| *Bay luôn, công suất treo +10%* | 12 | 15 | 18 | 22 | 26 | 31 | 42 |
| *Bay luôn, pin đặt chỗ thoáng gió (h = 18)* | 11 | 14 | 18 | 22 | 26 | 31 | 44 |
| ***Bay luôn, phải bỏ lần hạ đầu rồi hạ lại*** | 10 | 12 | 14 | 17 | 20 | 24 | 32 |

Đòi từ 3,2 V/cell thì khi bay luôn chỉ còn 7 / 10 / 12 / 16 / 20 / 24 / 35 mΩ.

- **Từ 15 °C trở xuống, lạnh đi 5 °C thì điện trở cho phép giảm khoảng 3–5 mΩ;** từ 25 xuống 15 °C thì khoảng 6–7 mΩ cho mỗi 5 °C. Pin đang bay tốt ở 15 °C có thể không hạ cánh được ở 5 °C.
- **Chừa nhiều pin hơn là cách đơn giản nhất, không phải lắp gì và làm được ngay, nhưng tốn H₂:** thêm 1–5 mΩ khi fuel cell đã già, 4–5 mΩ khi còn mới. Tính ở 5 °C, pack 20 mΩ: chừa từ 35 lên 65% tốn thêm 13 g H₂ (19%) khi fuel cell còn mới, 17 g (21%) khi đã già, và lúc đó chỉ giữ được 59% (55% ở −10 °C tới 62% ở 15 °C, bảng a).
- **Quy ra dung lượng thì tuỳ bộ số đo, chênh nhau khoảng 5–7 lần.** Bay luôn, 3,0 V/cell, % dung lượng đã mất khi chạm giới hạn:

| Điện trở cell tăng cho mỗi 1% dung lượng mất | −10 °C | −5 | 0 | 5 | 10 | 15 | 25 |
|---|---|---|---|---|---|---|---|
| 3,3% ([DOE], cận dưới) | 8 | 15 | 23 | 34 | > 40 | > 40 | > 40 |
| **9,2% ([Tor], danh nghĩa)** | 3 | 6 | 10 | **13** | 18 | 23 | 35 |
| 13% ([Wg13] cell B) | 2 | 5 | 7 | 10 | 13 | 17 | 25 |
| 23% ([Wg13] cell C) | 1 | 3 | 4 | 6 | 8 | 10 | 15 |

  Vì vậy ngưỡng "thay pin khi mất 20% dung lượng" **không đủ an toàn khi trời mát hoặc lạnh**; với bộ số đo có điện trở tăng nhanh nhất thì không đủ cả ở 25 °C.
- **Tính theo điện trở thì giới hạn chắc hơn nhiều so với tính theo dung lượng.** Cho 11 hệ số chạy trong khoảng của chúng (100 bộ ngẫu nhiên; điện trở cell, điện trở dây, dạng sụt áp, luật tăng điện trở, hệ số toả nhiệt, công suất treo), phân vị 10 / 50 / 90% khi bay luôn, fuel cell đã già, chừa 35%, 3,0 V/cell:

| | −5 °C | 5 °C | 15 °C |
|---|---|---|---|
| Điện trở pack cho phép, mΩ | 12 / 16 / 22 | 19 / 23 / 29 | 29 / 33 / 40 |
| Quy ra dung lượng mất, % | không / không / 5 | không / 2 / 13 | 2 / 6 / 26 |
| Pack mới đã không đạt | 69% số bộ | 27% số bộ | 1% số bộ |
| Chạm giới hạn trước khi mất 20% dung lượng | 100% số bộ | 98% số bộ | 84% số bộ |

  - "Không" là pack mới đã quá giới hạn. Ở −5 °C ngay pack mới cũng không đạt ở 69% số bộ, nên **dưới 0 °C chỉ nên bay khi đã đo điện trở của đúng pack.** Sấy pin trước giúp nhiều khi fuel cell còn mới (bảng a); khi fuel cell đã già thì sấy chỉ hạ 69% xuống 62% số bộ, muốn hơn phải giữ ấm hoặc bọc cách nhiệt suốt chuyến. Chưa tính fuel cell: khởi động lạnh, đóng băng (§9).
  - Hệ số quyết định là hệ số n của Butler–Volmer (§5.3) và hai năng lượng kích hoạt khi lạnh, tỉ phần chuyển điện tích và công suất treo ở 15 °C. Các hệ số của dạng sụt áp mới đối chiếu được trên cell khác loại (§5.3).
- **Giữ ấm pin bằng khí thải của fuel cell** (kịch bản, chưa thử thật; khối lượng ống dẫn chưa tính). Ba stack bỏ đi khoảng 700 W nhiệt khi hành trình (nguồn đã già); nếu dẫn một phần khí thải qua khoang pin để không khí quanh pin ấm hơn ngoài trời 10 °C thì pin chỉ nhận vào khoảng 8–17 W (h = 8–18 W/(m²·K)). Khi đó điện trở cho phép tăng khoảng 5 mΩ nếu h = 8, 7–10 mΩ nếu h = 18. So với chừa thêm pin thì ngang nhau ở 10–15 °C, còn từ 5 °C trở xuống thì giữ ấm hơn 1–4 mΩ; ấm hơn nữa thì gần như không thêm được vì chỗ giới hạn chuyển sang lúc cất cánh. Sấy trước rồi mới giữ ấm thì thêm 11–14 mΩ nếu ấm hơn 10 °C, 18–25 mΩ nếu ấm hơn 20 °C. Chưa tính: ngày nóng phải chuyển hướng luồng khí này để pin không già nhanh, độ ẩm của khí thải, khối lượng và lực cản của ống dẫn. Dùng nhiệt thải fuel cell trên UAV đã được tính cho việc sấy khí nạp của chính fuel cell ([Ja25]); chưa thấy bài nào dùng cho pin, nhưng chưa tìm kỹ.

**c) Siêu tụ chỉ có ích khi fuel cell còn khoẻ mà pin đã già.** Bảng dưới là điện trở pack cho phép (mΩ) theo ngưỡng cho bay, mức chừa pin chọn tốt nhất cho từng ô (hàng "2 nhánh" và hàng sấy pin: dò 35–85%, phần 8; các hàng còn lại: 55–75% khi fuel cell mới, 35–75% khi đã già), giới hạn dòng pin chọn tốt nhất riêng cho lúc cất và lúc hạ, siêu tụ nạp đầy lại khi hành trình; mỗi ô có siêu tụ ghi *siêu tụ mới / siêu tụ đã già hết mức*:

| Ngoài trời | −10 °C | −5 | 0 | 5 | 10 | 15 |
|---|---|---|---|---|---|---|
| **Fuel cell mới**, không siêu tụ | 14,7 | 18,0 | 21,6 | 25,9 | 30,5 | 35,5 |
| 1 nhánh (+1,1 kg) | 17,0 / 16,2 | 20,9 / 19,9 | 24,9 / 23,9 | 29,7 / 28,4 | 34,9 / 33,4 | 40,7 / 39,0 |
| **2 nhánh (+1,7 kg)** | 18,9 / 17,8 | 23,6 / 22,4 | 31,3 / 28,2 | **37,0 / 33,4** | 43,6 / 39,2 | **50,5 / 45,5** |
| 3 nhánh (+2,3 kg) | 20,5 / 19,1 | 25,3 / 23,8 | 31,6 / 29,0 | 38,2 / 35,5 | 45,3 / 42,2 | 53,0 / 49,7 |
| 4 nhánh (+2,9 kg) | 19,7 / 17,4 | 26,1 / 24,7 | 34,2 / 31,3 | 40,7 / 37,4 | 48,0 / 44,5 | 56,5 / 52,3 |
| *so sánh: sấy pin tới 25 °C, không siêu tụ* | *25,9* | *30,3* | *35,3* | *40,7* | *46,5* | *48,0* |
| **Fuel cell đã già**, không siêu tụ | 10,3 | 13,4 | 17,4 | 22,0 | 27,4 | 33,4 |
| 1 nhánh | 10,1 / 10,1 | 13,0 / 13,0 | 16,6 / 16,4 | 20,9 / 20,5 | 25,9 / 25,3 | 31,5 / 30,9 |
| **2 nhánh** | 10,5 / 9,9 | 13,5 / 13,0 | 17,2 / 16,4 | **21,4 / 20,7** | 27,0 / 25,5 | **32,6 / 31,5** |
| *so sánh: sấy pin tới 25 °C, không siêu tụ* | *13,9* | *17,4* | *21,3* | *25,7* | *30,5* | *35,9* |
| 3 nhánh | 10,9 / 10,3 | 13,9 / 13,2 | 18,2 / 16,6 | 22,6 / 21,3 | 27,8 / 26,1 | 33,6 / 31,6 |
| 4 nhánh | 11,6 / 10,3 | 15,1 / 13,4 | 18,9 / 17,0 | 23,6 / 21,3 | 28,8 / 26,3 | 35,7 / 31,8 |

- **Fuel cell còn mới: hai nhánh thêm được 4–15 mΩ (siêu tụ mới) hoặc 3–10 mΩ (cuối tuổi thọ).** Lúc đó pin được giữ gần đầy nên lúc hạ không đáng ngại, chỗ giới hạn là đỉnh tải 10 s lúc cất cánh, đúng loại đỉnh mà siêu tụ đỡ được. Trời càng ấm càng được nhiều. Từ nhánh thứ ba, mỗi nhánh thêm 2–4 mΩ, và ở −10 °C nhánh thứ tư làm giảm vì khối lượng. Fuel cell già vừa thì chưa tính.
- **Fuel cell đã già: siêu tụ không giúp gì, có khi hại** (hai nhánh: từ −2 tới +0,2 mΩ). Chỗ giới hạn là lúc hạ cánh, kéo dài 25–35 s, và khối lượng thêm làm fuel cell không giữ nổi pin đầy: ở 5 °C, SOC lúc hạ tụt từ 0,59 xuống 0,46 với hai nhánh, mất đúng phần siêu tụ góp được.
- **Trời lạnh thì sấy pin trước khi bay hơn hai nhánh siêu tụ còn mới 3–7 mΩ mà không nặng thêm** (từ 10 °C trở xuống, fuel cell còn mới); ở 15 °C thì siêu tụ hơn 2–3 mΩ. *Bản trước so khi mức chừa của siêu tụ chỉ được dò tới 75% còn sấy pin tới 85%; phần 8 dò lại cả hai trên cùng khoảng 35–85%, kết luận không đổi.* Vì vậy siêu tụ chỉ đáng xét khi không sấy được pin, hoặc khi trời ấm mà pin đã rất già.
- **Cái giá:** một / hai / ba / bốn nhánh tốn thêm khoảng 5–7 / 8–12 / 11–16 / 14–21% H₂ cho chuyến 2 giờ. Nặng thêm còn làm giảm khả năng chịu hỏng một stack: ở 15 °C, nguồn đã già và pin mất 10% thì không siêu tụ và 1–2 nhánh về được, 3–4 nhánh thì không (3 nhánh trượt ở ngay mép ngưỡng tự đặt).
- **Mang pin nhỏ hơn rồi dùng siêu tụ bù cũng không lợi** (pin 12–32 Ah, 0–2 nhánh). Pin nhỏ hơn tốn H₂ hơn dù nhẹ hơn (24 Ah: +8–10%), vì điện sạc dưới đất phải thay bằng H₂; và khi nguồn già thì hỏng một stack ở giữa chuyến là không về được dù ở 15 °C.
- **Về tiền thì lắp siêu tụ suốt không lợi ở nhiệt độ nào** (15 tới −5 °C, một chuyến mỗi ngày): đắt hơn 2–12% mỗi năm, chưa kể tiền siêu tụ; còn sấy pin thì rẻ hơn 7% ở 0 °C và 24% ở −5 °C (§8.7).

### 8.7 Khi nào thay linh kiện nào (`scripts/nc5_thay_linh_kien.py`)

*Tính lại ở v1.1: gần hết H₂ thì tắt fuel cell và bay nốt bằng pin, không còn bị coi là hỏng; mọi cách bay cùng một quy tắc cho bay; pin chừa theo điện trở. So với v1.0, khoảng cách giữa các cách bay nhỏ đi nhiều (§8.11).*

**Cách tính:** trạng thái là mức già của fuel cell và pin; cứ 10 ngày chọn giữ, thay pin, thay fuel cell hoặc thay cả hai, sao cho tổng chi phí (linh kiện, H₂, mỗi lần dừng thay 100 USD, chiết khấu 5%/năm) nhỏ nhất **và chuyến 2 giờ luôn được cho bay**: chuyến dự kiến qua quy tắc cho bay ở §5.5, và ba chuyến gió đo thật đều hoàn thành. Bay ở 15 °C, cất ở 25 °C, trừ khi ghi khác. Giải bằng quy hoạch động. Số báo cáo là chi phí quy đều mỗi năm, gồm cả bộ đầu tiên.

"Trong vùng có số đo" nghĩa là không cho fuel cell già quá x = 1,7 (mất khoảng 30% công suất, mức lớn nhất [Zh14] đã đo) **hoặc chạy quá 5165 giờ** (phép đo dài nhất trên stack hở catốt, [Vi20]), và pin không quá 20%. Tìm thời điểm thay fuel cell theo chi phí trung bình nhỏ nhất đã có ở [7] §4; phần thêm ở đây là hai linh kiện cùng lúc, ràng buộc còn bay được, và phần già khi cất kho.

HS, 21 m/s, trong vùng có số đo, USD mỗi năm:

| Tần suất | Thay lệch nhau, tối ưu | Luôn thay cả hai một lượt | Ngưỡng thông dụng (FC sụt 10% điện áp ở dòng định mức, pin mất 20%) |
|---|---|---|---|
| 1 chuyến/tuần | **1.810** | 1.821 (+1%) | 6.433 (gấp 3,6) |
| 1 chuyến/ngày | **2.968** | 3.137 (+6%) | 7.656 (gấp 2,6) |
| 4 chuyến/ngày | **7.813** | 7.814 (0%) | 11.767 (gấp 1,5) |

Lịch thay tối ưu:

| Tần suất | Fuel cell | Pin |
|---|---|---|
| 1 chuyến/tuần | sau 4,4 năm, khi mất 31% công suất lớn nhất | sau 5,5 năm, khi mất 19% dung lượng (pack 31 mΩ) |
| 1 chuyến/ngày | sau 3,7 năm, khi mất 30% | sau 3,3 năm, khi mất 18% (30 mΩ) |
| 4 chuyến/ngày | sau 1,7 năm, khi mất 21% (chạm trần 5165 giờ) | sau 1,7 năm, khi mất 16% (28 mΩ) |

- **Ngưỡng "sụt 10% điện áp" bắt thay fuel cell quá sớm**: lúc đó stack mới mất khoảng 10% công suất lớn nhất và máy bay vẫn bay được nhiệm vụ. Thay theo khả năng bay được rẻ hơn 1,5–3,6 lần tuỳ tần suất bay, ở giá 6.000 USD mỗi bộ. Nếu một bộ chỉ 1.500 USD thì còn 1,2–2,8 lần; nếu 8.745 USD thì 1,6–3,7 lần. Với bám tải kết luận cũng vậy (1,7–3,5 lần).
- **Ở 15 °C với luật danh nghĩa, thay pin khi pack ở khoảng 28–31 mΩ là rẻ nhất** (mất 16–19% dung lượng), sớm hơn một chút so với ngưỡng cho bay 33–35 mΩ ở §8.6a. Lý do là tiền: pin già góp ít điện hơn và phải chừa nhiều hơn nên tốn thêm H₂. Giá H₂ từ 10 lên 200 USD/kg kéo mốc thay từ 20% xuống 13%; giá pin từ 400 lên 1.000 USD đẩy mốc này từ 16% lên 20%. Khi trời lạnh, hoặc điện trở tăng nhanh hơn luật danh nghĩa, thì chính ngưỡng cho bay buộc phải thay (bảng dưới).
- **Với fuel cell, điểm dừng là giới hạn của số đo, không phải của máy bay.** Lời giải chạm trần x = 1,7 hoặc trần 5165 giờ ở mọi tần suất bay và hầu hết trường hợp thử bên dưới, nên 30% **chưa phải** ngưỡng tối ưu đã chứng minh. Bỏ trần thì ở 21 m/s fuel cell dùng tới mất 35–36% công suất và chi phí giảm thêm 9–18%; ở 19 m/s thì lời giải chạy tới hết bảng tính (x = 3,2, mất 45–48%) và giảm thêm 23–32%. Chưa có số đo nào cho stack già hơn mức đó.
- **Mức 30% là sau khi đã chạy phục hồi.** Cùng stack đó, vừa lấy ra khỏi kho đo được mất 42% ([Zh14]). Vì vậy phải chạy phục hồi rồi mới đo để quyết định thay.
- **Thay lệch nhau hay cùng lúc:** chênh 1%, 6%, 0% **khi fuel cell dừng ở vùng có số đo**. Thay cùng lúc chỉ phí nhiều khi pin hết đời trước, vì phải bỏ fuel cell, thứ đắt nhất, khi còn dùng được (một chuyến mỗi ngày). Pin bền hơn thì chỉ phí phần pin còn lại, rẻ hơn (một chuyến mỗi tuần). Với bốn chuyến mỗi ngày, fuel cell chạm trần 5165 giờ đúng lúc pin hết đời nên không phí, và đây là do trần số đo: **ngoại suy, bỏ trần thì thay cùng lúc đắt hơn 6 / 16 / 18%** (mỗi tuần một, mỗi ngày một, mỗi ngày bốn chuyến), vì fuel cell còn dùng được rất lâu sau khi pin hết đời. Thay cùng lúc thành tối ưu khi mỗi lần dừng thay tốn từ khoảng 100 USD (bốn chuyến mỗi ngày), 170 USD (một chuyến mỗi tuần), 830 USD (một chuyến mỗi ngày; nội suy giữa các mức đã thử 0 / 100 / 300 / 1.000 USD). Vậy **"phải thay lệch nhau" không phải là kết luận chung**.
- **Đòi máy bay chịu được hỏng một stack ở giữa chuyến** (phút 60, về được với SOC > 0,10 và ≥ 3,0 V/cell, ở 15 °C, cả ba chuyến gió): chi phí gần như không đổi (1.813 / 2.969 / 7.813 USD mỗi năm), pin thay sớm hơn tối đa một điểm %. Bay mỗi ngày một chuyến thì càng không nên thay cả hai một lượt: đắt hơn thay lệch nhau 8% thay vì 6%; hai tần suất kia vẫn dưới 1%.
- **Khi bay HS, fuel cell già chủ yếu vì nằm kho:** 97% nếu bay mỗi tuần một chuyến, 85% mỗi ngày một chuyến, 58% mỗi ngày bốn chuyến (bám tải: 94 / 68 / 34%). Bay ít không giữ được fuel cell.
- **Bay ở 19 m/s** rẻ thêm 2% (một chuyến mỗi tuần), 9% (mỗi ngày) và 10% (bốn chuyến mỗi ngày).
- **Bám tải** đắt hơn HS 5 / 17 / 17% ở 21 m/s (1.900 / 3.480 / 9.175 USD mỗi năm), 7 / 26 / 26% ở 19 m/s. Gánh cố định 220 W có lọc thì gần bằng HS (đắt hơn 1–2%).
- **Giá gần như không làm đổi lịch thay** (mới thử cho một chuyến mỗi ngày). Fuel cell 1.500–8.745 USD, pin 400–1.000 USD, H₂ 10–100 USD/kg, mỗi lần dừng thay 0–300 USD: vẫn thay fuel cell ở trần 30%, pin khi mất 15–20% dung lượng (27–31 mΩ), chỉ tổng chi phí đổi (1.646–4.616 USD mỗi năm). H₂ 200 USD/kg thì thay pin sớm hơn (13%).
- **Lịch thay pin do tốc độ già và điểm gãy của pin, nhiệt độ ngày bay, luật tăng điện trở và cách chừa pin quyết định.** HS, 21 m/s, một chuyến mỗi ngày, mọi chuyến đều bay ở nhiệt độ ghi trong bảng, không giữ ấm pin:

| Trường hợp | USD mỗi năm | Thay pin sau | Khi mất dung lượng | Điện trở pack lúc đó |
|---|---|---|---|---|
| 15 °C, luật danh nghĩa (9,2% mỗi 1%) | 2.968 | 3,3 năm | 18% | 30 mΩ |
| 15 °C, điện trở tăng 3,3% mỗi 1% ([DOE]) | 2.954 | 3,5 năm | 20% (trần số đo) | 19 mΩ |
| 15 °C, 13% mỗi 1% ([Wg13] cell B) | 2.989 | 3,1 năm | 14% | 32 mΩ |
| 15 °C, 23% mỗi 1% ([Wg13] cell C) | 3.084 | 2,5 năm | 9% | 33 mΩ |
| 15 °C, pin già do sạc xả nhanh gấp 2,5 | 3.172 | 1,8 năm | 20% (trần số đo) | 31 mΩ |
| 15 °C, sạc tới khi dòng còn C/40 (già do sạc xả nhanh gấp 1,22) | 2.994 | 3,0 năm | 19% | 30 mΩ |
| 15 °C, điểm gãy của pin chỉ tính phần sạc xả, hoặc không có điểm gãy | 2.877 | 7,3 năm | 17% | 29 mΩ |
| 30 °C, cất ở 35 °C | 3.412 | 1,9 năm | 20% (trần số đo) | 32 mΩ |
| **5 °C** | 3.054 | 3,5 năm | 12% | 24 mΩ |
| 5 °C, luôn chừa 35% | 3.282 | 1,5 năm | 7% | 19 mΩ |
| **0 °C** | 3.299 | 1,8 năm | 7% | 19 mΩ |
| 0 °C, luôn chừa 35% | 4.910 | 0,3 năm | 3% | 15 mΩ |
| **−5 °C** | 4.366 | 0,7 năm | 5% | 17 mΩ |
| −5 °C, luôn chừa 35% | không được cho bay dù pin còn mới | | | |
| −5 °C, điện trở tăng 23% mỗi 1% | 7.594 | 0,2 năm | 2% | 18 mΩ |

  - Ở 15 °C, dung lượng lúc thay chạy từ 9 tới 20% và tuổi thọ pin từ 1,8 tới 7,3 năm tuỳ giả thiết lão hoá, nhưng **điện trở lúc thay vẫn là 29–33 mΩ** (trừ luật [DOE], khi trần 20% dung lượng tới trước, và trừ khi fuel cell già theo bộ hệ số bi quan: 22 mΩ, mất 10%, vì lúc đó fuel cell được dùng tới khi mất 36% công suất). Vì vậy nên theo dõi điện trở pin cùng với công suất lớn nhất của fuel cell, không theo dõi dung lượng hay số năm.
  - **Trong các giả thiết đã thử ở 15 °C, có hay không có điểm gãy làm tuổi thọ pin đổi nhiều nhất, nhưng gần như không đổi chi phí và ngưỡng thay** (phần 6). Không có điểm gãy thì pin dùng được 7,3 thay vì 3,3 năm (mỗi ngày một chuyến), 3,3 thay vì 1,7 năm (mỗi ngày bốn chuyến), 13,3 thay vì 5,5 năm (mỗi tuần một chuyến); chi phí giảm 2–4%, và vẫn thay khi pack ở 28–29 mΩ. Tuổi thọ trên 5 năm là ngoại suy xa ngoài 8 tháng số đo. HS vẫn rẻ hơn bám tải 14–15% trong cả ba trường hợp (thử ở mỗi ngày một chuyến).
  - **Sạc tới C/5 rồi dừng, thay vì sạc tiếp tới C/40**, giữ được pin lâu hơn khoảng 10–20% khi bay hằng ngày; chi phí chỉ giảm khoảng 1%. Tác giả bộ số đo coi ảnh hưởng này là rất nhỏ ở 10–25 °C ([Di19b] §5). Mọi số khác trong mục này tính theo kiểu sạc tới C/5; phần điện nạp được ít hơn một chút khi dừng sớm thì chưa tính. Số đo là của cell [DOE]; hãng sản xuất cell đó khuyến nghị C/40 ([Di19b] §2).
  - **Trời lạnh thì chừa pin theo điện trở làm pin dùng được lâu hơn hẳn:** gấp 2,3 lần ở 5 °C, gấp khoảng 5 lần ở 0 °C so với luôn chừa 35%, và rẻ hơn 7% và 33% mỗi năm.
  - Bay hằng ngày ở −5 °C mà không giữ ấm pin thì vẫn phải thay pin khoảng 9 tháng một lần (hơn 2 tháng một lần nếu điện trở tăng 23% mỗi 1%): nên sấy hoặc giữ ấm (§8.6).
- **Con số chi phí phụ thuộc nhiều nhất vào giá H₂ và giá fuel cell** (H₂ 10–100 USD/kg: 2.311–4.616 USD mỗi năm; fuel cell 1.500–8.745 USD mỗi bộ: 1.646–3.775). Trong các giả thiết lão hoá thì phần già khi cất kho của fuel cell ảnh hưởng lớn nhất ở 15 °C: hệ số bi quan (vừa lấy ra khỏi kho) cho 3.603 USD mỗi năm và 2,7 năm phải thay; giả sử không già khi cất (trái số đo) thì còn 2.174 USD và 6,7 năm (chạm trần 5165 giờ).
- **HS rẻ hơn bám tải ở cả 16 trường hợp đã thử**, từ 9 tới 22% (một chuyến mỗi ngày).
- **Trời lạnh thì sấy pin trước khi bay là cách rẻ nhất; lắp siêu tụ thì đắt hơn ở mọi nhiệt độ đã thử** (phần 5; HS, 21 m/s, một chuyến mỗi ngày, siêu tụ lắp suốt, kế hoạch bay có siêu tụ được dò riêng cho từng mức già). USD mỗi năm, trong ngoặc là so với không làm gì; dòng dưới là số năm dùng được của pin:

| Bay ở | Không biện pháp | Sấy pin tới 25 °C | Siêu tụ 1 nhánh, đã già | Siêu tụ 2 nhánh, mới / đã già |
|---|---|---|---|---|
| 15 °C | 2.968 | 2.967 (0%) | 3.053 (+3%) | 3.087 / 3.090 (+4%) |
| | pin 3,3 năm | 3,3 | 3,4 | 3,5 / 3,4 |
| 5 °C | 3.054 | 3.020 (−1%) | 3.132 (+3%) | 3.161 / 3.183 (+4%) |
| | 3,5 | 3,2 | 3,2 | 3,0 / 2,7 |
| 0 °C | 3.299 | **3.071 (−7%)** | 3.499 (+6%) | 3.444 / 3.478 (+4 / +5%) |
| | 1,8 | **3,6** | 1,7 | 1,7 / 1,7 |
| −5 °C | 4.366 | **3.320 (−24%)** | 4.911 (+12%) | 4.448 / 4.809 (+2 / +10%) |
| | 0,7 | **1,8** | 0,6 | 0,7 / 0,6 |

  - Các số này **chưa cộng** tiền cell siêu tụ (10–37 USD mỗi năm cho hai nhánh) và tiền DC/DC, nên siêu tụ thật ra còn bất lợi hơn. Sấy pin tốn vài xu điện mỗi chuyến, chưa tính vào.
  - Siêu tụ nâng giới hạn khi fuel cell còn mới (§8.6c) mà vẫn không giúp pin dùng lâu hơn, vì pin còn phải qua giai đoạn fuel cell đã già: lúc đó siêu tụ không đỡ được gì mà vẫn tốn thêm H₂ vì khối lượng.
  - Chưa thử: chỉ lắp siêu tụ khi fuel cell vừa thay mà pin đã già, rồi tháo ra khi fuel cell già đi; các tần suất bay khác. Mức chừa pin khi có siêu tụ được dò thô hơn (nấc 7,5 điểm %), có thể tính thừa cỡ 1% chi phí.
- **Siêu tụ (nếu lắp)** thay theo thời gian cất, không theo số chuyến: 4–22 năm khi giữ 2,52 V ở 25 °C, tuỳ dùng số đo của [Ko10] (5,8 năm nếu lấy 2500 h ở 2,5 V, 70 °C theo hình 9 của bài; 4,0 năm nếu lấy 1600 h theo phần chữ của chính bài đó) hay luật [Kv15], khoảng 10–54 USD tiền cell mỗi năm cho hai nhánh (20 cell), chưa kể DC/DC và H₂ tốn thêm vì khối lượng; ở 40 °C chỉ còn 1,4–5,8 năm.
- **Chưa tính:** hỏng đột ngột (thủng màng, đảo cực một cell), nguy cơ này tăng theo tuổi mà chưa có số liệu; công kiểm tra; giá trị còn lại của linh kiện cũ. Phần dư của từng điều kiện được nội suy trên lưới (0,2 theo x tới x = 2, sau đó 0,4; 1,25–2,5% theo dung lượng tới 20%, sau đó 5%), nên các mốc chỉ đúng tới cỡ đó, và các số khi bỏ trần thì thô hơn.

Hình: [ket_qua/hinh_7_thay_linh_kien.png](ket_qua/hinh_7_thay_linh_kien.png).

### 8.8 Phải đo mức già nào trước chuyến, chừa bao nhiêu pin (`scripts/nc3_chua_pin.py`)

300 chuyến ngẫu nhiên cho mỗi hàng. Mức già bốc đều: fuel cell x từ 0,2 tới 1,4, pin mất 0–18% dung lượng; mỗi pin một luật tăng điện trở riêng (3,3–23% cho mỗi 1% dung lượng, đều theo thang log) trừ khi ghi khác; gió lấy ngẫu nhiên trong 19 chuyến đo thật; sai số cảm biến ngẫu nhiên. Cách bay và quy tắc cho bay theo §5.5, biên 5%. **Đạt** = SOC ≥ 0,30 lúc bắt đầu hạ cánh và ≥ 3,0 V/cell ở mọi pha. Gần hết H₂ thì tắt fuel cell và bay nốt bằng pin nên không tính là hỏng.

**a) Mỗi phép đo chặn một kiểu hỏng** (phần 7). Cùng một điều kiện khó cho mọi hàng: 5 °C, chuyến 2,5 giờ, dạng sụt áp của pin và công suất treo thật khác công thức; phép đo nào bị bỏ thì coi linh kiện đó còn mới:

| Đo gì | Bay hết | Đạt | Hỏng vì | Phải tắt fuel cell sớm | Lúc cất cánh dưới 3,0 V/cell |
|---|---|---|---|---|---|
| **Cả ba** (dung lượng pin, điện trở pin, công suất lớn nhất của fuel cell) | 102/300 | **102 (100%)** | | 7 | 0/102 |
| Bỏ dung lượng pin | 122/300 | 99 (81%) | **SOC 22**, điện áp 3 | 8 | 0/122 |
| Bỏ điện trở pin | 178/300 | 140 (79%) | **điện áp 37**, SOC 1 | 11 | **13/178** |
| Bỏ công suất fuel cell | 197/300 | 159 (81%) | **SOC 34**, điện áp 12 | **72** | 0/197 |
| Không đo gì | 300/300 | 119 (40%) | SOC 176, điện áp 110 | 36 | 27/300 |

**b) Ở 15 °C, khi pin không sát giới hạn điện áp: chuyến 2 giờ biết dung lượng pin là đủ, chuyến 2,5 giờ cần thêm công suất fuel cell.** Mọi pin cùng luật tăng điện trở danh nghĩa (phần 2, 3); "chỉ đo pin" là đo cả dung lượng và điện trở:

| Biết mức già nhờ | 2 giờ: đạt / cho bay | 2,5 giờ: đạt / cho bay (trong 300) |
|---|---|---|
| Biết đúng (lý tưởng) | 300/300 | 202/202 |
| **Đo cả pin và fuel cell (shunt)** | **299/299** | **192/194** |
| Chỉ đo pin | 300/300 | 262/300 (87%); 65 chuyến phải tắt fuel cell sớm |
| Chỉ đo fuel cell | 124/300 (41%) | 115/268 (43%) |
| Không đo, coi như còn mới | 122/300 (41%) | 127/300 (42%) |
| Không đo, coi như già nhất | từ chối hết | từ chối hết (thật ra 252 chuyến bay được) |
| Đo cả hai, Hall chỉnh điểm 0 trước bay | 298/298 | 181/188 (96%) |
| Đo cả hai, Hall không chỉnh | 290/294 (99%) | 161/175 (92%) |

299/299 nghĩa là tỉ lệ đạt ít nhất 98,8% (khoảng tin cậy 95%, Clopper–Pearson). Hình: [ket_qua/hinh_5_can_do_gi.png](ket_qua/hinh_5_can_do_gi.png).

- **Không biết dung lượng pin thì chuyến hụt dự trữ mỗi khi pin đã mất quá khoảng 7%** (biên 5% chỉ che được tới đó). Con số "59% số chuyến hỏng" phụ thuộc cách bốc mức già ở trên; mốc 7% thì không.
- **Với chuyến 2 giờ có thể thay phép đo dung lượng bằng biên 15%:** coi pin như mới nhưng chừa thêm 15% thì đạt 300/300, chỉ tốn thêm 1,7 g H₂ (0,08 USD) so với có đo; biên 10% thì chưa đủ (81%).
- **Đo công suất lớn nhất của fuel cell chủ yếu cần khi chuyến gần giới hạn H₂.** Ở chuyến 2,5 giờ, không đo thì fuel cell già tốn H₂ hơn dự kiến, phải tắt sớm và pin phải gánh phần còn lại: 13% số chuyến hụt. Ở chuyến 2 giờ, bỏ phép đo này thì 300/300 vẫn đạt ở 15 °C với luật danh nghĩa, và 599 trong 603 chuyến đạt khi pin và máy bay thật khác mô hình (15, 5 và −5 °C, bảng c). Vẫn phải đo định kỳ để biết khi nào thay (§8.7).
- **Cảm biến Hall** có chỉnh điểm 0 trước mỗi chuyến dùng được cho chuyến 2 giờ; ở chuyến 2,5 giờ có 7/188 chuyến hỏng, không chỉnh thì 14/175 (8%).

**c) Phải đo điện trở pin, không suy từ dung lượng được** (phần 6). Dạng sụt áp, công suất treo và luật tăng điện trở của từng pin bốc riêng, quy tắc cho bay chỉ biết giá trị danh nghĩa. Chuyến 2 giờ, số chuyến đạt / bay hết trong 300:

| Biết điện trở pin nhờ | 15 °C | 5 °C | −5 °C | Mức chừa và H₂ trung bình ở 5 °C (trên các chuyến bay hết của từng hàng, không so thẳng giữa các hàng) |
|---|---|---|---|---|
| Không đo, coi như pin mới | 283/300 (94%) | 233/300 (78%) | 163/299 (55%) | 35%, 72,7 g |
| Suy từ dung lượng, luật danh nghĩa 9,2% | 287/298 (96%) | 198/209 (95%) | 69/79 (87%) | 43%, 75,7 g |
| Suy từ dung lượng, luật xấu nhất 23% | 154/154 | 82/83 | 36/41 | 44%, 74,4 g |
| Đo (±10%), luôn chừa 35% | 231/231 | 129/129 | 21/22 | 35%, 70,0 g |
| **Đo (±10%), chừa theo điện trở** | **262/262** | **203/203** | **92/93** | 42%, 75,2 g |
| Như trên, tính lại sau khi cất cánh | 261/261 | 194/194 | 87/87 | 41%, 74,5 g |
| Đo pin, không đo fuel cell (coi như mới), chừa theo điện trở | 271/272 | 218/219 | 110/112 | 40%, 74,7 g |

- Mọi chuyến hỏng đều vì điện áp pin xuống dưới 3,0 V/cell. Nếu cứ bay hết 300 chuyến mà không đo thì điện áp xuống dưới 3,0 V/cell **lúc hạ cánh** ở 17 / 67 / 135 chuyến và **lúc cất cánh** ở 6 / 27 / 81 chuyến (15 / 5 / −5 °C). Lúc hạ thường thấp hơn lúc cất; chiều ngược lại xảy ra ở 0 / 15 / 36 chuyến.
- **Chừa pin theo điện trở cho bay được nhiều chuyến hơn hẳn luôn chừa 35% mà vẫn an toàn như nhau:** 262 thay vì 231 ở 15 °C, 203 thay vì 129 ở 5 °C, 93 thay vì 22 ở −5 °C. Mức chừa trung bình là 37 / 42 / 54%, cao nhất khoảng 61 / 66 / 70%.
- **Khi đã đo và dùng ngưỡng 3,15 / 3,20 V/cell thì chỉ một trong 558 chuyến hỏng** (ở −5 °C), và không lần cất cánh nào xuống dưới 3,0 V/cell. Cái giá là từ chối oan: trong số bị từ chối, 29, 47 và 77 chuyến thật ra bay được.
- **Tính lại sau khi cất cánh** làm dự kiến sát hơn (§5.5) nhưng buộc 1 / 9 / 6 chuyến quay xuống. Các lần quay xuống này đều hạ được với từ 3,0 V/cell. Trong bộ thử này nó không cứu thêm được gì đáng kể (87/87 so với 92/93 ở −5 °C), nên chỉ là lớp bảo vệ thêm, đáng dùng khi trời lạnh hoặc khi số đo điện trở đã cũ.
- **Ngưỡng 3,15 / 3,20 được chọn trên một bộ 300 chuyến khác** (phần 8, hạt giống 0–299), dò 3,05 / 3,10 / 3,15 lúc hạ và 3,10 / 3,20 / 3,30 lúc cất: đây là cặp lỏng nhất mà không chuyến nào hỏng ở cả ba nhiệt độ. Các bảng trên dùng bộ chuyến còn lại nên không dính vào việc chọn này.

**d) Chừa bao nhiêu cho gió và cho chuyến kéo dài** (phần 1, 4; chuyến dự kiến 2 giờ, 15 °C, luật điện trở danh nghĩa; gió chỉ tính lúc hành trình):

- **Gió tới mức vừa (Dryden 30 kt) không đòi chừa thêm pin** khi biết đúng mức già: với biên 5%, HS đạt 300/300 trong gió đo thật và trong cả bốn mức gió mô phỏng Dryden 10–30 kt. SOC lúc hạ cánh hụt so với mức chừa của chính chuyến đó nhiều nhất 0,8 điểm % trong gió đo thật; ở Dryden 30 kt thì 99% số chuyến hụt không quá 4 điểm %, nhiều nhất 7. Chưa thử mức mạnh (45 kt), và chưa thử gộp sai số cảm biến (riêng nó đã ăn khoảng 4 trong 5 điểm % biên) với Dryden 20–30 kt. Kết luận cũ "gió vừa phải chừa thêm 15%" là do lỗi bộ lọc (§8.11).
- **Chuyến kéo dài hơn dự kiến** (có đo, tiếp tục chỉnh công suất sau giờ dự kiến): biên 5% mà chuyến dài thêm 10% thì 93% đạt, dài thêm 20% thì 80%; biên 10% thì 100% và 96%. Nếu đặt công suất xong rồi giữ nguyên khi quá giờ thì chỉ còn 54% và 11% (biên 5%). Mỗi 5 điểm % biên tốn thêm khoảng 2,4 g H₂.
- **Chừa nhiều hơn không phải lúc nào cũng an toàn hơn:** biên 15% với chuyến dài thêm 20% vẫn có 11/299 chuyến hỏng, vì chừa nhiều pin thì tốn H₂ và phải tắt fuel cell sớm (48 chuyến).
- H₂ thật thấp hơn dự kiến trung bình khoảng 2 g. Phân vị 5–95% là −5,6 tới −0,1 g khi biết đúng mức già (2,5 giờ), và −6,1 tới +1,2 g khi đo bằng shunt (2 giờ), tức vẫn có chuyến tốn hơn dự kiến một chút. Quy tắc cho bay nghiêng về phía thận trọng: ở 2,5 giờ, đo cả hai, trong 106 chuyến bị từ chối có 73 chuyến thật ra bay được.

**e) Tính sẵn cho lần hạ cánh thứ hai** (`scripts/nc10_ha_lan_hai.py`). Cùng 300 chuyến ngẫu nhiên của bảng c, chuyến 2 giờ, cùng hai ngưỡng 3,15 và 3,20 V/cell. Mỗi chuyến được lập kế hoạch theo hai cách, rồi bay thử cả khi hạ được ngay lẫn khi phải bỏ lần hạ đầu: vọt lên 10 s (lực nâng 1,25 lần trọng lượng), treo 10 s, hạ lại từ 30 m.

| Đạt / được cho bay | 15 °C | 5 °C | −5 °C |
|---|---|---|---|
| Kế hoạch một lần hạ, hạ được ngay (như bảng c) | 262/262 | 203/203 | 92/93 |
| **Kế hoạch một lần hạ, phải hạ lại** | **218/262 (83%)** | **155/203 (76%)** | **67/93 (72%)** |
| Kế hoạch tính cả lần hạ thứ hai, hạ được ngay | 220/220 | 135/135 | 30/30 |
| **Kế hoạch tính cả lần hạ thứ hai, phải hạ lại** | **219/220** | **135/135** | **29/30** |
| Mức chừa trung bình: một lần / hai lần hạ | 37 / 45% | 42 / 58% | 54 / 75% |
| H₂ tốn thêm khi tính cả lần hạ thứ hai (chuyến mà cả hai kế hoạch đều cho bay) | 8% | 19% | 26% |

- **Lập kế hoạch cho một lần hạ mà phải hạ lại thì 17–28% số chuyến hỏng**, tất cả do điện áp. Tính sẵn lần hạ thứ hai thì chỉ còn 2 trong 385 chuyến hỏng, không phải chỉnh lại ngưỡng.
- **Cái giá:** số chuyến được cho bay giảm 16% ở 15 °C, 33% ở 5 °C và 68% ở −5 °C, kèm phần H₂ tốn thêm ở bảng. Quy tắc cũng từ chối thừa: 21, 29 và 35 trong số chuyến bị từ chối thật ra vẫn hạ lại được.
- Nên tính sẵn lần hạ thứ hai ở nơi có thể phải bỏ lần hạ đầu, nhất là khi trời lạnh. Quy tắc mặc định trong đề tài vẫn tính một lần hạ, nên mọi bảng khác ở §8.8 chỉ đúng khi hạ được ngay.

### 8.9 Hỏng một stack giữa chuyến (`scripts/nc6_su_co.py`)

Mất một trong ba stack ở phút 60 của chuyến 2 giờ rồi quay về ngay, 15 °C. SOC lúc bắt đầu hạ cánh, xấu nhất trong 3 chuyến gió:

| | Bám tải 21 m/s | HS 21 m/s | HS 19 m/s |
|---|---|---|---|
| Mới | 0,61 | 0,37 | 0,45 |
| Già vừa | 0,43 | 0,25 | 0,36 |
| Già | 0,23 | **0,16** | 0,29 |

- Với hệ số danh nghĩa và khi biết đúng mức già, mọi trường hợp đều về và hạ cánh được theo ngưỡng khẩn cấp tự đặt (SOC ≥ 0,10 và ≥ 3,0 V/cell), nhưng nguồn đã già bay HS 21 m/s thì chỉ vừa đủ: 0,16 và 3,03 V/cell. Phần dư 0,03 V/cell này nhỏ hơn sai lệch do pin và công suất treo thật khác công thức (§8.8c), nên ca này chưa coi là chắc về được. So với mức dự trữ 0,30 thì khi nguồn đã già cả ba cách đều ăn vào dự trữ, HS ở 21 m/s nhiều nhất và đã thiếu từ mức già vừa. Đây là **cái giá thật của việc dùng pin đều suốt chuyến**: đến giữa chuyến pin không còn đầy như khi bám tải.
- **Trời lạnh hoặc pin già hơn nữa thì có thể không về được.** Fuel cell già (x = 1,2), bay HS 21 m/s, hỏng một stack ở phút 60, lặng gió (`nc8_pin_nho_sieu_tu.txt`):

| | 5 °C, pin mất 10% | 5 °C, mất 20% | 15 °C, mất 10% | 15 °C, mất 20% |
|---|---|---|---|---|
| Luôn chừa 35%, không áp quy tắc cho bay | 2,97 V/cell, **không về được** | 2,53, không | 3,13, về được | 2,88, không |
| Chừa theo điện trở (§5.5) | **3,05 V/cell, về được** | không được cho bay | 3,13, về được | 2,97, không |

- Với ngưỡng cho bay thì ba ô "không" của hàng đầu đã bị từ chối từ trước khi bay. Trường hợp được cho bay mà vẫn không về được khi hỏng một stack là 15 °C, pin mất 20%, chừa theo điện trở: **quy tắc cho bay chưa tính tới việc hỏng một stack.**
- Muốn chịu được sự cố này thì phải bay chậm lại, chừa thêm pin, hoặc không để hai nguồn cùng già (§8.7).
- Bay 19 m/s lấy lại khoảng một phần ba chỗ chênh so với bám tải khi mới, hơn một nửa khi già vừa, và toàn bộ khi già.

### 8.10 Kết luận có đứng vững không (`scripts/nc7_do_nhay.py`)

300 bộ, mỗi bộ đổi cùng lúc 29 hệ số chưa chắc chắn (khí động, công suất treo, fuel cell, pin, lão hoá, giá); điện trở pack lúc mới 9,5–29 mΩ. Mỗi kết luận được tính lại cho từng bộ, chuyến 2 giờ, 15 °C, gió đo thật:

| Kết luận | Mới | Già vừa | Già |
|---|---|---|---|
| HS rẻ hơn bám tải, 21 m/s | 300/300 bộ; trung vị −30% (−74 tới −20) | 299/300; −20% (−57 tới −5) | 254/300; **−5% (−38 tới +1)** |
| ... chỉ tính các bộ mà cả hai cùng hoàn thành chuyến | 300/300; −30% | 148/149; −19% | 54/57; −7% |
| HS bay 19 m/s rẻ hơn bay 21 m/s | 299/300; −14% (−19 tới −8) | 299/300; −20% (−24 tới −14) | 296/300; −22% (−26 tới −6) |
| Còn bay được 2 giờ ở 21 m/s: HS / bám tải | 100% / 100% số bộ | 52% / 54% | 20% / 22% |
| Bám tải phải tắt fuel cell sớm vì gần hết H₂ | 37% số bộ | 82% | 2% |

Trong ngoặc: phân vị 5 và 95%.

- **Chắc:** nguồn mới và già vừa thì HS rẻ hơn hẳn bám tải; với HS, chuyến 2 giờ ở 19 m/s rẻ hơn ở 21 m/s ở mọi mức già.
- **"Càng già càng lợi" khi bay chậm chỉ chắc một nửa** (tính theo từng bộ hệ số mà cả hai chuyến cùng hoàn thành; số liệu từng bộ xuất bằng `so_lieu_hinh.py` phần 4): nguồn già vừa lợi hơn nguồn mới ở 148/151 bộ, nhưng từ già vừa sang già phần lợi chỉ tăng ở 32/61 bộ. Khi nguồn đã già, trung vị phần lợi là 19%, chỉ 5/61 bộ đạt trị danh nghĩa 25%.
- **Cách bốc hệ số:** hại do đổi tải, giới hạn tốc độ đổi công suất và giá H₂ bốc đều theo thang log. Vì vậy 217/300 bộ có hại do đổi tải thấp hơn danh nghĩa; chỉ tính các bộ còn lại thì HS rẻ hơn bám tải 50, 33 và 18% (trung vị; mới, già vừa, già). Trong mỗi bộ, bộ điều khiển biết đúng các hệ số của bộ đó.
- **Không chắc:** khi nguồn đã già, HS chỉ hơn bám tải vài %, và 15% số bộ thì không hơn. HS cũng **không** làm máy bay bay được trong nhiều trường hợp hơn bám tải; khi già nó chỉ bay lâu hơn 3–5% (§8.5) và ít H₂ hơn khoảng 14%.
- Hệ số chi phối mức chênh giữa HS và bám tải: mức hại do đổi tải (mạnh nhất), rồi công suất quạt, công suất thiết bị trên máy bay và tốc độ già ở tải trung bình; khi nguồn mới còn có giá pin và giới hạn tốc độ đổi công suất. Lợi ích của bay chậm thì phụ thuộc giá H₂ (khi nguồn mới), hệ số Oswald e, hiệu suất đẩy và tốc độ già ở tải trung bình.
- **Pin mất 8% hay 15% dung lượng còn bay được không thì không nói trước được:** 48% số bộ hệ số cho thấy nguồn già vừa (pin mất 8%) đã không bay được ở 15 °C, và 80% số bộ với nguồn già (pin mất 15%). Hệ số quyết định đều là điện trở (điện trở cell lúc mới, luật tăng điện trở, tỉ phần chuyển điện tích). Đây là lý do phải đo điện trở của đúng pack đang dùng (§8.6, §8.8), không phải là kết luận rằng pin già thì không bay được.
- **Mức hại do đổi tải** là chỗ yếu nhất về số liệu. Bản thân chi phí của HS ít phụ thuộc hệ số này: gần như không đổi khi hại từ 0 tới danh nghĩa, thêm 5% khi mới và 2% khi già ở mức 3 µV (bám tải tăng gấp 3,7 và 2,0 lần, §8.4). Nhưng ở mức 46–164 µV ([Ph19], stack làm mát bằng chất lỏng) thì chi phí của HS cũng tăng 1,8–3,7 lần khi mới và 1,3–2,2 lần khi già. 300 bộ ở đây chỉ quét tới 3 µV.

### 8.11 Đính chính những điều đã viết trước đây

| Đã viết | Đúng ra là |
|---|---|
| (v1.0) "Bám tải ở 21 m/s hết H₂ khi fuel cell mới mất 9–11% công suất, nên phải thay sau 0,5–1,0 năm" (tốn gấp 2,4–3,5 lần HS); bảng hành trình dài nhất của bám tải | **Do coi hết H₂ là hỏng dù pin còn khoảng 70%, một luật bất công với bám tải.** Cho mọi cách bay tắt fuel cell khi gần hết H₂ rồi bay nốt bằng pin thì bám tải chỉ đắt hơn 5–17% mỗi năm (21 m/s) và HS chỉ bay lâu hơn 3–14% (§8.5, §8.7) |
| (v1.0) "Pin mất tới 20% dung lượng vẫn cất và hạ cánh được từ −10 °C trở lên; ngưỡng thay pin không do điện áp quyết định" | **Sai khi trời mát hoặc lạnh.** Sụt áp lúc lạnh bị đoán thiếu khoảng một phần ba, và điện trở tăng theo tuổi lấy quá thấp (§5.3, §6.3). Giới hạn đúng tính theo điện trở đo được: 25 mΩ ở 5 °C, 17 mΩ ở −5 °C (từ 3,0 V/cell, chừa 35%, §8.6) |
| (v1.0) "Mức gánh tính theo chuyến với biên 5% là đủ", tức mọi mức già đều chừa 35% pin | Đủ cho năng lượng, **không đủ cho điện áp** khi pin già hoặc trời lạnh. Mức chừa phải chọn theo điện trở và nhiệt độ, từ 35% tới 85% (trong bộ thử không sấy pin cao nhất là 70%) (§5.5, §8.8) |
| (v1.0) "Chuyến 2 giờ chỉ cần biết dung lượng pin là đủ" | Chỉ đủ cho phần dự trữ năng lượng. Phải đo thêm điện trở pin (§8.8) |
| (v1.0) "Đo công suất lớn nhất của fuel cell: chạy tải cao vài giây" | Phải giữ tải 1–2 phút, vì điện áp stack hở catốt cần 30–62 s mới ổn định ([Gu24], §5.5) |
| "Ở 5 °C pin mới cũng không cất cánh được, phải sấy hoặc dùng siêu tụ" | Sai, do mô hình sụt áp và đường OCV sai. Ở 5 °C pin mới cất và hạ cánh được với hệ số danh nghĩa; dưới 0 °C thì ngay pin mới cũng sát giới hạn (§8.6) |
| "Siêu tụ giúp cất cánh an toàn hơn khi trời lạnh hoặc pin già"; rồi (v1.0) "siêu tụ giúp rất ít" | Cả hai đều thiếu điều kiện. **Fuel cell còn khoẻ mà pin đã già thì siêu tụ có ích** (hai nhánh thêm 3–14 mΩ), vì chỗ giới hạn là đỉnh tải 10 s lúc cất cánh. Fuel cell đã già thì không giúp gì, có khi hại, vì khối lượng của nó (§8.6c) |
| "FC già thì phải chừa pin 45–65%", "gió vừa phải chừa thêm 15%" | Lý do cũ (thiếu năng lượng) sai, do lỗi bộ lọc: về năng lượng thì biên 5% là đủ, cả ở Dryden 30 kt. Mức chừa 45–65% chỉ cần khi điện trở pin và nhiệt độ đòi (§8.8) |
| "Hai stack độc lập cho 96 và 92 µV/ngày khi cất kho" | So khác mức tải và khác trạng thái. Cùng mức tải và cùng đã chạy phục hồi: 61–66 và 61 |
| "FC cất kho già chậm dần" | Chưa đủ số đo để nói. So hai stack khác hãng, mỗi stack một thời điểm, ra số mũ 0,91 theo thời gian nếu coi hai stack già như nhau; mô hình lấy tuyến tính là giả thiết (§6.1). [Wa19] thấy già chậm dần là khi chạy, không phải khi cất |
| "Cảm biến Hall không chỉnh 0 tệ hơn cả không đo" | Sai, do coi sai số hai chuyến liên tiếp là độc lập. Hall không chỉnh vẫn đạt 99% ở chuyến 2 giờ và 92% ở chuyến 2,5 giờ, còn không đo thì 41% và 42% |
| "FC êm chỉ cách mốc tối ưu 4–8%" | Mốc cũ cũng dính lỗi. Tính lại: E cách 5–8%, HS cách 0–7% |
| (v1.0) Cách bay đề xuất: chỉnh lại mỗi 10 phút, fuel cell phát hết sức khi cất và hạ cánh | Chỉnh mỗi 30 phút và giữ đều cả khi cất, hạ cánh thì rẻ bằng hoặc rẻ hơn và bớt một nửa số lần đổi tải; chỉ phát hết sức khi điện áp dự kiến sát ngưỡng (§8.4) |
| Pack LiPo của NASA ([Ho24]) có dung lượng 43 Ah, nên quy về 32 Ah được 23 mΩ | 43 Ah là tổng lithium trong mô hình điện hoá. Dung lượng pack khoảng 22–26 Ah, quy về được 12–14 mΩ, sát trị danh nghĩa 12 mΩ (§5.2) |
| H₂ mất 5,6% do xả khí là số đo ([DBF26] Table 6) | Là kết quả mô phỏng ở §5, Fig. 19 của bài; tác giả ghi chưa kiểm chứng đủ (§5.1) |
| Hai ngưỡng tải 0,2 / 0,8 của [Hu20] tính theo công suất lớn nhất | [Hu20] tính theo công suất định mức; [Sh25] mới tính theo công suất lớn nhất của hệ. Lấy theo công suất lớn nhất **hiện tại** của stack là lựa chọn của đề tài (§6.1) |
| Tốc độ già ở tải trung bình 1–6 µV/h có nguồn | Là giả thiết của đề tài, mới đối chiếu được gián tiếp (§6.1) |
| (Cùng ngày) Mô hình của tác giả bộ dữ liệu pin mất 20% sau 1136 chu kỳ ở 25 °C, lệch 13% với mô hình ở đây | Tính từ K₂, b₂ in trong bảng, mà bảng không khớp hình của chính bài. Đọc từ Fig. 7(a) thì khoảng 1030 chu kỳ, lệch 4% (§6.3) |
| (Cùng ngày) Tàu hoả của [Ag25] có xét còn chạy được không khi nguồn đã già | Bài chỉ xét cấu hình khi nguồn còn mới (tong_quan mục D) |
| "Thay FC khi sụt 12% điện áp" | Ngưỡng này là mép lưới quét. Tính lại: dùng tới hết vùng có số đo, tức mất khoảng 30% công suất lớn nhất hoặc 5165 giờ chạy; đó cũng là giới hạn của số đo, không phải mức tối ưu đã chứng minh |

## 9. Những điểm còn mở

| # | Mục | Vì sao quan trọng | Cách giải quyết |
|---|---|---|---|
| 1 | Điện trở của pack Tattu 6S 32 Ah lúc mới và khi già | Quyết định pin còn hạ cánh được không và bao lâu phải thay (§8.6, §8.7). Dạng phụ thuộc dòng và nhiệt độ mới đối chiếu được trên cell khác loại ([Wg13]); còn thiếu trị số và dạng của chính pack này, và tốc độ tăng theo tuổi | Đo xung 30 s, 1–2C, SOC 50–70%, pack ở 20–30 °C, khi mới và vài tháng một lần (§5.5); đọc điện áp và dòng lúc cất, hạ cánh trong log bay |
| 2 | Hại do đổi tải của stack hở catốt | Quyết định HS hơn bám tải bao nhiêu tiền (§8.4, §8.10). Số suy từ ba bài là 0,42 / 1,4–3 / 46–164 µV mỗi chu kỳ đầy đủ ([7], [Yo24], [Ph19]; mô hình danh nghĩa tính 0,22 sau khi nhân k_dung), còn [HNEI10] không thấy đường phân cực đổi sau 307 h bám tải | Thử nhiều stack hở catốt với biên độ và tốc độ như gió giật thật |
| 3 | Fuel cell già hơn mức mất 30% công suất | Lịch thay dừng ở đây vì hết số đo, không phải vì máy bay (§8.7) | Số đo dài hơn 4,5 năm cất kho (ở trạng thái đã chạy phục hồi) hoặc hơn 5165 giờ chạy |
| 4 | Fuel cell vừa bay vừa cất: hai phần già có cộng được không, có hồi lại không | Bộ hệ số `chuan` và `chay_gia_nhanh` cho chi phí khác nhau 6%, `vua_ra_kho` khác 21% | Số đo giữa kỳ trên stack dùng đều |
| 5 | Hỏng đột ngột của stack già (thủng màng, đảo cực) | Dùng fuel cell lâu hơn thì nguy cơ này tăng, chi phí chưa tính (§8.7) | Số liệu độ tin cậy theo tuổi |
| 6 | Lão hoá pin LiHV: điểm gãy, dòng 4–6C, cất giữ trên 8 tháng | Tuổi thọ pin là ngoại suy (§6.3) | Số đo trên đúng cell |
| 7 | Giá stack thay riêng, giá H₂ đóng bình | Hai số ảnh hưởng lớn nhất tới chi phí mỗi năm (§8.7) | Báo giá |
| 8 | Công suất quạt theo độ cao: ρ/ρ₀ hay (ρ₀/ρ)² | Ảnh hưởng khi bay cao, trời nóng | Nguồn đo quạt fuel cell ở áp suất thấp |
| 9 | Đường lực cản thật của EV-350, tốc độ thất tốc khi mang tải | Lợi ích của việc bay chậm lại (§8.5) | Dữ liệu bay thật ở vài tốc độ |
| 10 | Vị trí đặt pin trên máy bay (hệ số toả nhiệt h) | Pin nguội nhanh hay chậm khi bay lạnh (§8.6) | Tham số kịch bản; h quét 8–18 W/(m²·K) |
| 11 | DC/DC hai chiều có ghi khối lượng, khung và mạch cân bằng siêu tụ | Chỉ làm siêu tụ bất lợi thêm, không đổi kết luận (§8.6) | Datasheet |
| 12 | Cất và hạ cánh khi có gió; công suất treo thật của máy bay | Mọi pha thẳng đứng tính lặng gió. Công suất treo cao hơn 5–10% là điện trở pin cho phép giảm rõ (§8.6) | Đọc công suất và dòng lúc cất, hạ cánh trong log bay ở vài mức gió |
| 13 | Phải bỏ lần hạ đầu, hạ lần hai | Các giới hạn điện trở tính cho một lần hạ cánh, không chờ, không bay lại; đã thử đưa lần hạ thứ hai vào quy tắc (§8.8e), nhưng quy tắc mặc định vẫn tính một lần | Quyết định của người vận hành: có tính sẵn lần hạ thứ hai hay không |
| 14 | Fuel cell dưới 0 °C: khởi động lạnh, đóng băng | Mô hình coi stack chạy như ngày ấm; số đo môi trường của stack hở catốt chỉ có từ 0 °C ([12]), và [Pa21] thấy stack qua chu kỳ đóng băng già nhanh hơn | Số đo khởi động lạnh của stack hở catốt |
| 15 | Ngưỡng 3,0 V/cell và lực của động cơ nâng khi pack còn 18 V | Quyết định mọi giới hạn hạ cánh (§5.2, §8.6) | Hỏi hãng pin; datasheet động cơ và bộ điều tốc |
| 16 | Gió nền | Lợi ích của bay chậm tính cho nhiệm vụ theo thời gian; nhiệm vụ theo quãng đường mà ngược gió thì khác (§8.5) | Thử tốc độ bay theo gió ngược |
| 17 | **Giới hạn 24 V của Protium-300 ([Pro300] §3.3) chưa có trong các kết quả ở §8** | Khi stack già chạy hết sức, mô hình cho điện áp xuống 21,4 V, dưới cả mức tự ngắt 22 V. Áp giới hạn thì công suất lớn nhất khi già còn 500 W thay cho 616 W trên bus; ở 21 m/s, 15 °C, không chuyến nào trong sáu chuyến gió đạt, ở 19 m/s cả sáu đạt (cấu hình bus 48 V, `ket_qua/kiem_bao_cao_48v_1.txt`). Các giới hạn và lịch thay ở §8.4–8.9 với nguồn già vì vậy đang lạc quan | Thêm giới hạn vào `uavsim/fuelcell.py`, chạy lại nc1–nc10 |
