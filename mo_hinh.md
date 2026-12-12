# Mô hình hệ thống: UAV cánh bằng VTOL lai PEMFC + pin (phiên bản 0.1, dự thảo để chốt)

*12/12/2026.*

**Phạm vi đã chọn:** động học bay 3-DOF chất điểm, hệ nguồn, lão hoá và môi trường.
**Nền tảng:** Mugin EV-350 theo Quintana 2025 (Q25).

**Quy ước nguồn:**
- Mỗi phương trình và tham số đều ghi nguồn. Chỉ dùng bài đã đọc toàn văn (mã bài xem [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md)).
- 🟢 = lấy trực tiếp từ bài đã đọc.
- 🟡 = suy ra hoặc hiệu chỉnh từ số liệu của bài đã đọc (có ghi cách tính).
- 🔴 = chưa xử lý, đang tìm nguồn. Khi xử lý xong, mỗi mục 🔴 sẽ thành 🟢/🟡, hoặc thành 🔵 **siêu tham số** (khoảng giá trị có nguồn + phân tích độ nhạy) theo [HUONG_DAN.md](HUONG_DAN.md).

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
          Lão hoá pin: ΔQ, SOH_bat    Lão hoá FC: ΔV, SOH_fc, RUL
                    └──── phản hồi về mô hình nguồn (dung lượng, điện áp) ────┘
```

## 1. Nền tảng Mugin EV-350

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Khối lượng cất cánh tối đa (MTOW) m | 22 kg | 🟢 Q25 §2.3 |
| Khối lượng rỗng | 6,7 kg | 🟢 Q25 Table 1 |
| Diện tích cánh S | 1 m² | 🟢 Q25 Table 1 |
| Sải cánh b | 3,5 m | 🟢 Q25 Table 1 |
| Độ giãn dài cánh AR = b²/S | 12,25 | 🟡 tính từ Table 1 |
| Vận tốc hành trình / tối đa / thất tốc | 21 / 30 / 15 m/s | 🟢 Q25 Table 1 |
| C_L,max ≈ 2mg/(ρ₀ V_stall² S) | ≈ 1,57 | 🟡 tính từ Table 1, giả định V_stall đo ở MTOW, mực nước biển ISA |
| Cấu hình đẩy | 4 rotor nâng (24″, MS8014) + 1 pusher (21″, AT7215) | 🟢 Q25 Table 1 |
| Thời gian bay hành trình của nhiệm vụ chuẩn | 3 h | 🟢 Q25 §2.4 |

## 2. Động học bay 3-DOF (pha bay bằng)

**Trạng thái:** x = [x, y, h, V, γ, ψ].
**Điều khiển:** u = [T, α, φ] (lực đẩy, góc tấn, góc nghiêng cánh).
**Phương trình** (🟢 G23 Eq. 1–2; viết theo h = −z):

```
ẋ = V cosγ cosψ + w_x
ẏ = V cosγ sinψ + w_y
ḣ = V sinγ      + w_h
V̇ = (T cosα − D − m g sinγ) / m
γ̇ = [(T sinα + L) cosφ − m g cosγ] / (m V)
ψ̇ = (T sinα + L) sinφ / (m V cosγ)
θ = α + γ
```

- 🔴 Các số hạng gió w_x, w_y, w_h trong phương trình động học là phần **bổ sung** của chúng ta. G23 viết phương trình cho trường hợp không gió và dùng gió Dryden trong Simulink, nhưng không ghi phương trình. Cách đơn giản và phổ biến là cộng gió vào động học. Cần chốt có dùng cách này hay đưa gió vào vận tốc tương đối với không khí.
- Văn bản trích xuất của G23 mất dấu trừ ở phương trình ż. Ở đây viết lại theo h nên không bị ảnh hưởng.

**Giới hạn** (🟡 dùng khung giới hạn của G23 Table 3, thay giá trị vận tốc bằng của EV-350):
- V ∈ [15, 30] m/s
- γ ∈ [−20°, 20°] (G23 áp giới hạn này cho góc pitch)
- φ ∈ [−45°, 45°]
- α ∈ [−5°, 16°]

**Cách dùng cho EMS:** dùng chế độ chuẩn tĩnh. Với quỹ đạo tham chiếu (V, γ, ψ̇) cho trước, giải đại số ra (T, α, φ), rồi tính P_load. Không cần tích phân đầy đủ, trừ khi muốn mô phỏng phản hồi gió. 🔴 Cần chốt.

## 3. Lực khí động

```
L = ½ ρ V² S C_L          D = ½ ρ V² S C_D          (🟢 G23 Eq. 3)
C_D = C_D0 + K C_L²,      K = 1/(π e AR)            (🔴 dạng polar parabol)
```

- G23 dùng đường cong C_L(α), C_D(α) được fit cho máy bay của họ, nhưng chỉ có ở dạng hình vẽ (Fig. 2). Q25 **không** công bố số liệu khí động nào.
- 🔴 Hệ số Oswald e là giả định (thường 0,7–0,85). **Cần nguồn hoặc dữ liệu của nhóm.**
- 🟡 **Hiệu chỉnh C_D0 từ Q25:**
  - Công suất điện khi bay hành trình đọc từ Q25 Fig. 5 là P_cr ≈ 690 W (sai số đọc khoảng ±20 W).
  - Ở 21 m/s và MTOW: C_L,cr = 2mg/(ρ₀V²S) = 0,80.
  - Cân bằng lực: D = η_p·P_cr/V. Do đó **C_D0 phụ thuộc vào hiệu suất đẩy η_p** (🔴 chưa có nguồn).
  - Ví dụ: η_p = 0,60 và e = 0,8 cho D ≈ 19,7 N, L/D ≈ 11, C_D ≈ 0,073, C_D0 ≈ 0,052.
  - Các con số này chỉ minh hoạ cách tính, **chưa phải giá trị chốt**.

## 4. Công suất yêu cầu

**Pha bay bằng (pusher):**
```
P_prop = T·V / (η_prop · η_motor)        (🟡 G23 Eq. 9)
```
- Văn bản G23 in thành "T·V·η_prop·η_motor", tức là nhân hiệu suất. Như vậy sai về mặt vật lý, nên ở đây dùng chia, coi là lỗi đánh máy của bài.
- 🔴 Hiệu suất η_prop·η_motor chưa có nguồn. Q25 có dữ liệu hầm gió nhưng không công bố.

**Pha VTOL** (🟡 fit từ Q25 Fig. 5, với lực đẩy cho trong Q25 §2.4):

| Pha | Lực đẩy T/W | Thời gian | P đọc từ Fig. 5 | P_hover·(T/W)^1,5 |
|---|---|---|---|---|
| Khởi động | 0,75 | 30 s | ≈ 1850 W | 1851 W |
| Cất cánh | 1,25 | 10 s | ≈ 4240 W | 3983 W |
| Hover | 1,00 | 10 s | ≈ 2850 W | (điểm chuẩn) |
| Hạ cánh | 0,60 | 20 s | ≈ 1380 W | 1324 W |

```
P_VTOL = P_hover · (T/W)^1.5,   P_hover ≈ 2850 W
```
- Sai số so với số đọc từ hình: −6% (cất cánh), +0% (khởi động), −4% (hạ cánh).
- Dạng mũ 1,5 ở đây là fit thực nghiệm trên số liệu Q25. Nếu muốn giải thích bằng lý thuyết động lượng (momentum theory) thì cần thêm tài liệu.
- **Chuyển tiếp** (60 s): công suất giảm dần từ khoảng 2850 W về khoảng 690 W (🟢 Q25 Fig. 5b). Mô hình hoá bằng hàm dốc tuyến tính hoặc bậc thang như trong hình.

**Phụ tải** (điện tử, payload): P_aux, 🔴 chưa có số liệu. G23 dùng tải xung 3–4 kW trong 50 s cho radar, nhưng con số đó thuộc UAV 40 kg của họ, không áp được cho EV-350.

```
P_load = P_prop (hoặc P_VTOL) + P_aux
```

## 5. Hệ nguồn

**Cấu hình:** kiến trúc active của Q25 (🟢 Q25 §2.1). FC đi qua DC/DC lập trình được. Pin nối vào bus.

```
P_load = η_dc · P_fc,net + P_bat
```

### 5.1 PEMFC

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Số stack × công suất | 3 × 300 W, gộp thành 900 W | 🟢 Q25 §2.5 |
| P_fc,max sau DC/DC | 873 W, suy ra η_dc ≈ 0,97 | 🟢 / 🟡 Q25 §2.7 |
| Số cell mỗi stack | 40 | 🟢 Q25 Eq. 3 |
| Phụ tải nội của FC | ≥ 10 W mỗi stack | 🟢 Q25 §2.5 |
| H₂ mang theo | 104 g | 🟢 Q25 Table 5 |

**Đường phân cực của một stack** (🟡 điểm đọc từ Q25 Fig. 6; đo ở 25 °C, RH 50%, H₂ 0,7 bar):

| I (A) | 0 | 0,7 | 1,3 | 2,0 | 3,0 | 4,0 | 5,3 | 6,7 | 8,2 | 9,8 | 10,6 | 12,2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V (V) | 34,0 | 33,0 | 31,4 | 30,5 | 29,6 | 29,2 | 28,8 | 27,9 | 26,7 | 25,6 | 25,0 | 23,8 |

- Tại 4 A, dữ liệu tách thành hai cụm (28,7 V và 30,0 V); bảng lấy giá trị trung bình.
- Mô hình: nội suy tuyến tính từng đoạn V_st,0(I), hoặc fit một dạng bán thực nghiệm. 🔴 Cần chốt.
- Điểm 12,2 A × 23,8 V ≈ 290 W khớp với công suất danh định 300 W.

**H₂ tiêu thụ** (🟢 Q25 Eq. 3; 🟡 đối chiếu với định luật Faraday):
```
ṁ_H2 = a · n_cell · P_fc / v_fc,   a = 6.3·10⁻⁴ g/min
```
- Hệ số a đúng bằng M_H2/(2F) = 6,27·10⁻⁴ g/(A·min). Với 300 W, công thức cho 0,3143 g/min (giá trị trong Q25) khi v_fc ≈ 24 V, khớp với Fig. 6.
- Văn bản Q25 không ghi rõ n_cell nằm ở tử số; đây là cách đọc của tôi sau khi kiểm tra đơn vị.

### 5.2 Pin LiPo 6S1P

| Tham số | Giá trị | Nguồn |
|---|---|---|
| Điện áp danh định / dung lượng / năng lượng | 22,8 V / 32 Ah / 729,6 Wh | 🟢 Q25 §2.6 |
| SOC ban đầu | 100% | 🟢 Q25 Table 5 |

```
SOC(t) = SOC₀ − ∫ η_bat · i_bat dτ / C_bat        (🟢 Q25 Eq. 6)
η_bat = 1 khi xả, 0,95 khi sạc                    (🟢 Q25; G23 dùng 0,99/0,95)
V_bat = V_OC(SOC) − R(SOC)·I_bat                  (🟢 dạng R-int, G23 Eq. 6)
```
- 🔴 Đường V_OC(SOC) và R(SOC) của pack LiPo 32 Ah **chưa có**. Cần datasheet hoặc thử nghiệm của nhóm. G23 có đường cong cho cell của họ nhưng chỉ ở dạng hình.
- 🔴 Giới hạn SOC: G23 dùng [0,4; 0,9], Q25 không nêu. Cần chốt.

## 6. Lão hoá

### 6.1 Lão hoá PEMFC: mô hình đếm điều kiện vận hành

**Cấu trúc** (🟢 cả Q25 Eq. 4–5 và G23 Eq. 5 đều dùng dạng này):
```
ΔV_cell = v1·N_ss + v2·T_low + v3·(chuyển tải) + v4·T_mid + v5·T_high
SOH_fc  = 1 − ΔV_cell / ΔV_EoL ,   ΔV_EoL = 10% điện áp danh định
```
- Vùng công suất (🟢 Q25 §2.5): thấp ≤ Pmax/3 < trung bình ≤ 2Pmax/3 < cao.

**Hệ số: hai bài lệch nhau, chưa chốt được** 🔴:

| Điều kiện | Q25 Table 2 | G23 Table 1 |
|---|---|---|
| Start-stop | 13,79 µV/chu kỳ | 13,79 µV/chu kỳ |
| Công suất thấp / idling | 8,662 µV/h | 8,622 µV/h |
| Chuyển tải | 0,0441 µV/ΔkW (tính theo **biên độ**) | 0,4815 µV/(kW/s) (tính theo **tốc độ**) |
| Công suất trung bình | 4,881 µV/h | (không có) |
| Công suất cao | 10 µV/h | 10,00 µV/h |

- Cần đọc **bài 8 (Chen 2015)** và **bài 9 (Pei 2008)** để chốt hệ số, định nghĩa "chuyển tải" và định nghĩa "idling".
- 🔴 Q25 ghi "ΔV = 0,7 V" trong khi định nghĩa EoL là giảm 10% điện áp. Không rõ 0,7 V tính cho một cell hay cho cả stack. Cần làm rõ.

**Phản hồi lão hoá vào mô hình nguồn** (🟡 theo cách K26 §4.6 giảm điện áp stack theo chu kỳ; dạng tịnh tiến là lựa chọn của chúng ta):
```
V_st(I) = V_st,0(I) − n_cell · ΔV_cell
```
Hệ quả: cùng một công suất phải kéo dòng lớn hơn, nên tốn H₂ hơn.

### 6.2 Lão hoá pin: mô hình Arrhenius theo Ah-throughput

```
ΔQ_cell(%) = B(c)·exp(−E_a(c)/(R·T))·Ah^z,   z = 0,55,   T = 298,2 K     (🟢 Q25 Eq. 7; G23 Eq. 7)
Q = Q₀·(1 − ΔQ/100)                                                      (🟡 phản hồi dung lượng)
SOH_bat = 1 − ΔQ/20%   (EoL khi mất 20% dung lượng)                      (🟢 Q25, G23)
```
- B = 31630 / 21681 / 12934 / 15512 tại c = 0,5 / 2 / 6 / 10.
  - G23 ghi 31630; Q25 ghi "31.630", tức dấu chấm là dấu phân cách hàng nghìn.
  - Đã kiểm tra: phải là 31630 thì mới cho số chu kỳ hợp lý.
  - 🔴 Với c-rate nằm giữa các điểm bảng: nội suy, cần chốt cách nội suy.
- 🔴 **E_a = 31700 − 370,3·c** (Q25) hay **−307,3·c** (G23)? Cần **bài 10 (Wang 2011)**.
- 🔴 **Lệch hoá học:**
  - Mô hình Wang 2011 xây cho cell graphite–LiFePO₄, nhưng EV-350 dùng **LiPo**.
  - Cả Q25 lẫn G23 đều áp mô hình này cho pin không phải LFP.
  - Cần chọn: (a) chấp nhận và ghi rõ là hạn chế; (b) tìm mô hình lão hoá cho LiPo/NMC (sẽ nhờ tải khi cần).
- 🔴 Ah trong mô hình Wang tính trên **cell của họ**. Khi áp cho pack 32 Ah cần chuẩn hoá theo throughput trên mỗi cell; Q25 Eq. 10 chia cho Q_cell. Cần chốt cách quy đổi.
- 🔴 Sự tăng điện trở trong theo lão hoá chưa có nguồn, tạm bỏ qua.

## 7. Môi trường

| Thành phần | Mô hình | Trạng thái |
|---|---|---|
| Khí quyển ρ(h), T(h) | ISA tầng đối lưu | 🔴 công thức chuẩn, cần dẫn tài liệu chuẩn (ví dụ U.S. Standard Atmosphere 1976, miễn phí) |
| Gió rối | Dryden (G23 dùng bản trong Simulink Aerospace Toolbox) | 🔴 cần tài liệu chuẩn MIL-F-8785C / MIL-HDBK-1797 |
| Gió nền | gió đều theo hướng | 🔴 giả định |
| Độ cao ảnh hưởng FC | M24 Table 3: −17% P_max ở 3239 m | 🔴 chỉ có vài điểm từ review. Đề xuất **chưa đưa vào v0.1** vì EV-350 bay thấp |
| Nhiệt độ pin | cố định 25 °C | 🟢 Q25 (giả định của bài) |

## 8. Kiểm chứng mô hình (đề xuất)

1. Tái tạo profile công suất của Q25 Fig. 5 (khởi động → cất cánh → hover → chuyển tiếp → 3 h hành trình → hạ cánh). Sai số mục tiêu < 5% ở mỗi pha.
2. Kiểm tra H₂ với 104 g (Q25 Table 5). **Tính sơ bộ** (🟡 từ Fig. 6 và Eq. 3):
   - Muốn có 690 W trên bus, FC phải cấp 690/0,97 ≈ 711 W, tức khoảng 237 W mỗi stack. Từ Fig. 6, điểm làm việc là khoảng 9,2 A và 26 V.
   - Lượng H₂: 3 × 6,27·10⁻⁴ × 40 × 9,2 ≈ 0,69 g/min.
   - Như vậy 104 g chỉ đủ khoảng **150 phút** nếu FC cấp toàn bộ công suất hành trình. Phần còn lại của 3 h phải do pin 729,6 Wh bù.
   - Cần kiểm tra lại khi chạy mô phỏng, và ghi nhận đây là chi tiết Q25 không nói rõ.
3. Tái tạo xu hướng của Q25 Fig. 17–18: SOH pin gần như không đổi sau 1 nhiệm vụ, ΔV của FC tăng theo chiến lược.

## 9. Những điểm cần chốt (theo mức ưu tiên)

| # | Câu hỏi | Ai/cái gì giải quyết |
|---|---|---|
| 1 | Hiệu suất đẩy η_prop·η_motor và hệ số Oswald e, từ đó suy ra C_D0 | Dữ liệu nhóm hoặc tài liệu. Nếu không có: chọn giả định và phân tích độ nhạy |
| 2 | V_OC(SOC), R(SOC) của pin LiPo 6S 32 Ah | Datasheet hoặc thử nghiệm |
| 3 | Hệ số lão hoá FC, định nghĩa chuyển tải/idling, ΔV_EoL | Đọc bài 8, 9 |
| 4 | E_a của mô hình pin; có dùng mô hình LFP cho LiPo không | Đọc bài 10, quyết định của bạn |
| 5 | Gió: cộng vào động học hay dùng vận tốc không khí; Dryden có cần không | Quyết định của bạn và tài liệu chuẩn |
| 6 | P_aux (điện tử, payload) | Dữ liệu nhóm |
| 7 | Dùng chế độ chuẩn tĩnh hay tích phân đầy đủ | Đề xuất: chuẩn tĩnh cho EMS |
