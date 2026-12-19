# Phân Tích Lựa Chọn & Mô Hình Lão Hóa Pin Nhiên Liệu (PEMFC) cho UAV Cánh Bằng

> **Phạm vi & giả định tích hợp với `mo_hinh.md`:** Do không truy cập trực tiếp được nội dung file `mo_hinh.md` trong repository, tài liệu này chuẩn hóa thông số theo phân khúc **UAV cánh bằng lai (hybrid fixed-wing UAV) cỡ 10–25 kg** (công suất hành trình tham chiếu **500–800 W**, bus DC **24 V / 6S–8S** hoặc **48 V / 12S**). Các ký hiệu trạng thái và phương trình suy giảm được viết độc lập để ghép trực tiếp vào `mo_hinh.md` hoặc Simulink mà không phụ thuộc chi phí/giá thành.

---

## 1. Mục tiêu kỹ thuật & tiêu chí đánh giá

Với kiến trúc **PEMFC + Pin + Siêu tụ**, Fuel Cell đóng vai trò **nguồn năng lượng nền tần số thấp (low-frequency base load)**: gánh toàn bộ công suất hành trình ổn định ($P_{\text{cruise}}$) và nạp duy trì pin đệm trong ngưỡng SoC an toàn. Trọng tâm lựa chọn gồm:

1. **Mật độ công suất riêng ($\text{W/kg}$)** của toàn bộ phân hệ (stack + bộ điều khiển + van điều áp + bình chứa $\text{H}_2$ COPV).
2. **Độ mở của đặc tính điện áp $V_{\text{FC}}(I_{\text{FC}})$** và khả năng truy xuất số cell ($N_{\text{cell}}$) để hiệu chỉnh mô hình suy giảm.
3. **Độ rõ ràng của cơ chế lão hóa LT-PEMFC** ($\le 65\,^\circ\text{C}$) và dải vận hành (nhiệt độ, độ cao bay, độ tinh khiết $\text{H}_2$).
4. **Tính tương thích bus điện áp & giới hạn động học** ($dP_{\text{FC}}/dt$, thời gian khởi động, cơ chế xả nước/purge).

---

## 2. So sánh các ứng viên PEMFC tiêu biểu

### 2.1. Bảng thông số kỹ thuật cốt lõi (trọng tâm hiệu năng & độ phù hợp bay)

| Thông số | **Intelligent Energy IE-SOAR 800** | **H3 Dynamics AEROSTAK 1000-LV** | **H3 Dynamics AEROSTAK 1000-HV** | **H3 Dynamics AEROSTAK 500** | **H3 Dynamics AEROSTAK 1500** | **Horizon H-1000XP** *(Bệ thử HIL)* |
|---|---|---|---|---|---|---|
| **Số cell ($N_{\text{cell}}$)** | Không công bố (tích hợp kín) | **50 cell** | **65 cell** | **45 cell** | **55 cell** | **50 cell** |
| **Công suất liên tục định mức** | **800 W** | **1 000 W** | **1 000 W** | **500 W** | **1 500 W** | **1 000 W** |
| **Công suất đỉnh (kèm pin lai)** | 2 400 W *(nhà phân phối)* / 7 500 W *(trang IE, phụ thuộc pin)* | **3 250 W** | **3 800 W** | **2 750 W** | **4 000 W** | Phụ thuộc pin/tụ ngoài |
| **Dải điện áp ngõ ra** | **24–48 V DC** *(DC-DC chỉnh áp sẵn)* | **28,0–47,5 V** *(raw stack)* | **35,0–61,8 V** *(raw stack)* | **28,0–42,8 V** *(raw stack)* | **32,0–51,3 V** *(raw stack)* | **~30 V @ 33,5 A** *(nominal)* |
| **Dòng điện liên tục** | Phụ thuộc mức áp DC-DC đặt | **0–35 A** | **0–30 A** | **0–20 A** | **0–50 A** | **33,5 A** @ 30 V |
| **Khối lượng module/stack** | **1,45 kg** *(+0,315 kg van điều áp)* | **2,15 kg** | **2,10 kg** | **~1,58 kg** *(suy từ 316 W/kg)* | **3,00 kg** | **5,00 kg** *(gồm quạt & vỏ)* |
| **Công suất riêng (module)** | **551,7 W/kg** *(453,3 W/kg kèm van)* | **465,1 W/kg** | **476,2 W/kg** | **316 W/kg** | **500,0 W/kg** | **200,0 W/kg** |
| **Mật độ thể tích** | — *(FC: 230,5×108,4×119,8 mm; Box: 202,2×107×45,15 mm)* | **197 W/L** *(279×127×143 mm)* | **210 W/L** *(194×127×193 mm)* | **146 W/L** *(214×123×130 mm)* | **180 W/L** *(339×143×172 mm)* | 203×104×264 mm |
| **Hiệu suất** | — *(mật độ hệ thống 600–800 Wh/kg)* | ~50% *(mức tham chiếu brochure H3D)* | ~50% *(mức tham chiếu brochure H3D)* | ~50% *(mức tham chiếu brochure H3D)* | ~50% *(mức tham chiếu brochure H3D)* | **59% đỉnh stack / 40% toàn hệ @ 30 V** |
| **Áp suất & độ tinh khiết $\text{H}_2$** | Bình 350 bar; đầu ra **0,9 ± 0,1 bar** | **0,6–0,8 bar**, **99,998%** | **0,6–0,8 bar**, **99,998%** | **0,6–0,8 bar**, **99,998%** | **0,6–0,8 bar**, **99,998%** | **0,50–0,65 bar** (7,2–9,4 PSI), **99,99% khô** |
| **Lưu lượng $\text{H}_2$ cực đại** | — | **< 11,2 L/phút** | **< 11,2 L/phút** | **< 5,6 L/phút** | **< 16,8 L/phút** | **12,5 L/phút** @ định mức |
| **Làm mát & nhiệt độ môi trường** | Không khí; **−5 °C đến +40 °C** *(khởi động 5–40 °C)* | Không khí; **0–35 °C** | Không khí; **0–35 °C** | Không khí; **0–35 °C** | Không khí; **0–35 °C** | Không khí, tự tạo ẩm; **5–35 °C**, $T_{\text{stack,max}} = 65\,^\circ\text{C}$ |
| **Thời gian khởi động / Độ cao** | Trần **3 000 m** *(theo IE; nhà phân phối nêu 5 000 m)* | **< 20 s** | **< 20 s** | **< 20 s** | **< 20 s** | Tự duy trì (self-sustainable), van purge điện tử |
| **Pin lai gợi ý từ hãng** | **6S–12S** *(một số phiên bản 12S–16S)* | **LiPo 8S (>100C)** | **LiPo 10S (>100C)** | — | **LiPo 9S (>100C)** | Tuỳ chọn DC-DC & bank siêu tụ `UCB50V1.25F` |
| **Bảo hành / Tuổi thọ thương mại** | **1 000 giờ** *(chịu lỗi đơn điểm SPOF)* | — | — | — | — | Hệ thí nghiệm giáo dục / Eco-marathon |

> **Tham chiếu lịch sử (benchmark NATO):** Dòng **Horizon / HES Aeropak** từng được ghi nhận đạt hiệu suất **46%** trong báo cáo kỹ thuật *NATO STO-TR-SET-173-Part-II*.

### 2.2. Đánh giá sâu từng ứng viên

#### A. Intelligent Energy IE-SOAR 800 — *Tối ưu cho bay thực tế & độ tin cậy hệ thống*
* **Ưu thế hiệu năng:** Tỷ lệ công suất/khối lượng cao nhất trong nhóm bay thật (**551,7 W/kg** riêng module), dải nhiệt độ âm tốt hơn (**−5 °C** khi đang bay) phù hợp UAV cánh bằng hoạt động trên cao. Tích hợp sẵn **DC-DC chỉnh áp 24–48 V**, van quản lý và kiến trúc **chống lỗi đơn điểm (SPOF)**, giúp thời gian tích hợp lên khung bay ngắn và an toàn hơn.
* **Hạn chế đối với nghiên cứu lão hóa:** Vì điện áp ngõ ra đã đi qua bộ DC-DC bên trong, dữ liệu điện áp stack thô $V_{\text{stack}}(I)$ và số cell không lộ trực tiếp trên bus — muốn định danh chính xác các tham số suy giảm điện hóa cần log telemetry nội bộ hoặc làm việc trực tiếp với tài liệu OEM.

#### B. H3 Dynamics AEROSTAK 1000-LV / 1000-HV / 500 — *Tối ưu cho mô hình hóa lão hóa + bay UAV cánh bằng*
* **Ưu thế hiệu năng & nghiên cứu:** Công bố rõ **số cell** (45 / 50 / 65), **dải điện áp stack thô**, lưu lượng $\text{H}_2$ cực đại và cấu hình pin lai khuyến nghị. Đặc biệt **AEROSTAK 1000-LV** (50 cell, 28,0–47,5 V, 2,15 kg) rất phù hợp UAV cánh bằng tải trung bình khi muốn mô phỏng trực tiếp điện áp phân cực $V_{\text{FC}}(I)$ và ghép chính xác với hệ số suy giảm theo đơn vị **$\mu\text{V/cell·h}$** hoặc **%/cycle**.
* **Cân nhắc chọn LV vs HV:**
  * Chọn **1000-LV (50 cell, 28,0–47,5 V)** nếu bus UAV là **8S (~29,6 V)** hoặc **24 V–36 V** (giảm tỷ số hạ áp trên DC-DC buck, tổn hao chuyển mạch thấp hơn).
  * Chọn **1000-HV (65 cell, 35,0–61,8 V)** nếu chọn **bus 48 V / 10S–12S** để giảm dòng truyền tải ($I = P/V$), giảm tiết diện dây và tổn hao $I^2R$.
  * Chọn **AEROSTAK 500 (45 cell, ~1,58 kg)** cho UAV cánh bằng nhẹ cần công suất hành trình **300–450 W**.
* **Hạn chế:** Dải nhiệt khí nạp hẹp hơn IE-SOAR (**0–35 °C**) và yêu cầu độ tinh khiết hydro cực cao (**99,998%** — tránh ngộ độc xúc tác Pt).

#### C. Horizon H-1000XP — *Tối ưu cho bệ thử nghiệm HIL mặt đất, KHÔNG dùng bay UAV nhỏ*
* **Lý do loại khỏi cấu hình bay:** Khối lượng **5,0 kg** (200 W/kg — nặng gấp **2,3–3,4 lần** IE-SOAR/AEROSTAK), chưa tính bình khí và DC-DC ngoài.
* **Lý do giữ lại cho repo:** Thiết kế mở (open-frame), có sẵn **50 cell**, van cấp + van purge điện tử, giao tiếp serial ghi dữ liệu thời gian thực và hiệu suất đỉnh stack công bố rõ (**59%**, toàn hệ **40%** @ 30 V). Cực kỳ phù hợp để đo thực nghiệm đường $U–I$, dòng purge và xác thực tham số lão hóa trước khi triển khai trên stack hàng không nhẹ.

---

## 3. Phân tích ghép bình $\text{H}_2$ (COPV 350 bar) & mật độ năng lượng hệ thống

Theo tiêu chuẩn kỹ thuật hàng không (Ballard & H3 Dynamics), đánh giá Fuel Cell cho UAV **bắt buộc tính cả stack + van điều áp + bình chứa $\text{H}_2$**, vì bình chứa mới là phần chi phối khối lượng tổng thể trên hành trình dài.

Giả sử ghép **AEROSTAK 1000-LV (2,15 kg)** + **van điều áp tham chiếu (0,315 kg)** với bình **H3D Series A (350 bar)** (năng lượng điện hữu ích quy đổi ở hiệu suất **50%** theo brochure H3D):

| Bình $\text{H}_2$ (350 bar) | Thể tích | Khối lượng $\text{H}_2$ | Khối lượng bình | Tổng khối lượng hệ FC ($m_{\text{sys}}$) | Năng lượng điện ($E_{\text{el}}$) | Mật độ năng lượng hệ ($E_{\text{el}}/m_{\text{sys}}$) | Thời gian bay @ $P_{\text{cruise}} = 650\text{ W}$ |
|---|---|---|---|---|---|---|---|
| **Series A5** | 5 L | 120 g | 1,65 kg | **4,12 kg** | **2 000 Wh** | **486,0 Wh/kg** | **3,08 giờ** |
| **Series A9** | 9 L | 216 g | 2,65 kg | **5,12 kg** | **3 600 Wh** | **703,8 Wh/kg** | **5,54 giờ** |
| **Series A12** | 12 L | 288 g | 3,30 kg | **5,76 kg** | **4 800 Wh** | **832,6 Wh/kg** | **7,38 giờ** |
| **Series A20** | 20 L | 480 g | 7,05 kg | **9,52 kg** | **8 000 Wh** | **840,8 Wh/kg** | **12,31 giờ** |

*Kiểm chứng thực tế:* Theo white paper của Ballard Power Systems, một UAV cánh bằng **20–25 kg** bay hành trình ở **550–750 W** tiêu thụ khoảng **41 g $\text{H}_2$/giờ @ 650 W**, đạt **6–8 giờ** với **246–328 g $\text{H}_2$** — khớp rất sát với cấu hình **A12 (288 g $\text{H}_2$, ~7 giờ)** phía trên. Khi bay dài, mật độ năng lượng **832–841 Wh/kg** vượt xa pack Li-ion đơn thuần (200–250 Wh/kg).

---

## 4. Cơ chế lão hóa LT-PEMFC & mô hình toán học đưa vào `mo_hinh.md`

> **Lưu ý tránh sai số học thuật:** UAV dùng **LT-PEMFC (Low-Temperature, $\le 65\,^\circ\text{C}$, màng Nafion)**. Tuyệt đối **không lấy nhầm** hệ số suy giảm của **HT-PEMFC (160–180 °C, màng PBI)** (thường cao tới 26–600 $\mu\text{V/cycle}$ hoặc 100–330 $\mu\text{V/h}$) để gán vào mô hình bay UAV.

### 4.1. Bốn cơ chế suy giảm vật lý chi phối

| Chế độ vận hành | Cơ chế vật lý - điện hóa chính | Hậu quả trực tiếp lên thông số mô hình |
|---|---|---|
| **1. Start–Stop** ($n_2$, số chu kỳ bật/tắt) | Hình thành mặt phân cách $\text{H}_2$/không khí ở cực dương (anode) → thế phân cực cục bộ rất cao ở cực âm (cathode) → ăn mòn nền carbon & hòa tan/kết tụ Pt. | Suy giảm **diện tích hoạt tính điện hóa (ECSA)** → tăng tổn hao kích hoạt $V_{\text{act}}$ và tăng mạnh độ sụt áp khởi động. |
| **2. Biến động tải — Load Cycling** ($n_1$, số chu kỳ dao động công suất) | Nhiệt độ, áp suất và độ ẩm màng biến thiên liên tục → màng phồng-co cơ học; thiếu nước ở tải thấp, ngập nước (flooding) ở tải cao và thiếu khí cục bộ (gas starvation). | Tăng nội trở màng $R_{\text{ohm}}$, nứt/thủng vi mô (pinhole), mất ổn định áp cell. |
| **3. Chạy không tải / tải rất thấp — Idling** ($t_1$, giờ) | Điện áp mỗi cell tiến sát mạch hở (**OCV** ~0,9–1,0 V) → sinh các gốc tự do ($\cdot\text{OH}$) tấn công chuỗi polymer của màng. | Phá hủy hóa học màng điện phân → rò khí $\text{H}_2$ xuyên màng (crossover), giảm hiệu suất nhiên liệu & OCV. |
| **4. Tải cao kéo dài — High Power** ($t_2$, giờ) | Đói khí (starvation), ngập nước kênh dẫn, điểm nóng cục bộ (hot spots). | Thiêu kết (sintering) hạt xúc tác Pt, tăng tổn hao khuếch tán $V_{\text{conc}}$ và suy giảm màng nhanh. |

### 4.2. Mô hình tích lũy suy giảm bán thực nghiệm (Pei et al., 2008 / khung H2MODUS)

Hàm tốc độ suy giảm tương đối (%/giờ vận hành):

$$\dot{D}_{\text{FC}}(t) = k_p \left( P_1 n_1 + P_2 n_2 + P_3 t_1 + P_4 t_2 \right)$$

Tuổi thọ ước tính đến ngưỡng suy giảm cuối đời $\Delta P$ (**EOL**):

$$T_f = \frac{\Delta P}{k_p \left( P_1 n_1 + P_2 n_2 + P_3 t_1 + P_4 t_2 \right)}$$

| Hệ số | Ý nghĩa | Giá trị chuẩn (Pei et al. / H2MODUS) | Đơn vị | Biến đầu vào trong EMS |
|---|---|---|---|---|
| $P_1$ | Dao động tải (load change) | **`0.0000593`** | %/cycle | $n_1$: số chu kỳ thay đổi công suất / giờ |
| $P_2$ | Bật–tắt (start–stop) | **`0.00196`** *(tham chiếu tương đương: $13.79\text{–}14\ \mu\text{V/cycle}$)* | %/cycle | $n_2$: số lần start–stop / giờ |
| $P_3$ | Chạy không tải (idling, gần OCV) | **`0.00126`** *(tham chiếu: $8.662\ \mu\text{V/h}$)* | %/giờ | $t_1$: tỷ lệ thời gian idling / giờ ($\text{h/h}$) |
| $P_4$ | Tải cao kéo dài (high power) | **`0.00147`** *(tham chiếu: $\sim 10\ \mu\text{V/h}$)* | %/giờ | $t_2$: tỷ lệ thời gian tải cao / giờ ($\text{h/h}$) |
| $k_p$ | Hệ số hiệu chỉnh môi trường/stack | `1.0` *(đường cơ sở)* — hiệu chỉnh `> 1` khi bay cao/rung/ẩm khắc nghiệt | — | Tinh chỉnh từ thực nghiệm |
| $\Delta P$ | Ngưỡng suy giảm EOL | **`10%`** *(Pei 2008, sụt áp 10%)* hoặc **`20%`** *(H2MODUS)* | % | Tiêu chuẩn kết thúc vòng đời |

### 4.3. Ghép lão hóa vào phương trình điện áp stack

Trong `mo_hinh.md`, điện áp stack tức thời tại dòng $I_{\text{FC}}$ và độ lão hóa tích lũy $D_{\text{FC}}(t)$ [%] có thể biểu diễn theo dạng nhân suy giảm chuẩn:

$$V_{\text{FC}}(I_{\text{FC}}, D_{\text{FC}}) = N_{\text{cell}} \cdot \left[ E_{\text{ocv}} - V_{\text{act}}(I_{\text{FC}}) - V_{\text{ohm}}\!\left(I_{\text{FC}}, R_{\text{ohm}}\right) - V_{\text{conc}}(I_{\text{FC}}) \right] \cdot \left(1 - \frac{D_{\text{FC}}(t)}{100}\right)$$

*(Khi cần chi tiết sâu hơn, có thể tách tốc độ tăng $R_{\text{ohm}}(D)$ và giảm mật độ dòng trao đổi $i_0(D)$ tương ứng với suy giảm ECSA để nắm bắt hiện tượng sụt áp mạnh ở vùng dòng cao khi về cuối vòng đời.)*

### 4.4. So sánh định lượng tác động của EMS lên tuổi thọ Fuel Cell ($k_p = 1$)

Áp dụng trực tiếp công thức Pei / H2MODUS cho 3 chiến lược điều phối năng lượng giả định trên cùng nhiệm vụ bay cánh bằng:

| Kịch bản vận hành | $n_1$ (cycle/h) | $n_2$ (start-stop/h) | $t_1$ (idling h/h) | $t_2$ (high load h/h) | Tốc độ suy giảm ($\dot{D}_{\text{FC}}$, %/h) | Tuổi thọ $\Delta P = 10\%$ | Tuổi thọ $\Delta P = 20\%$ |
|---|---|---|---|---|---|---|---|
| **FC gánh trực tiếp tải UAV** *(không đệm hiệu quả)* | 60 | 0,50 | 0,15 | 0,30 | **0,00517 %/h** | **~1 935 h** | **~3 870 h** |
| **FC + Pin đệm** *(có giới hạn dốc $dP/dt$)* | 10 | 0,33 | 0,05 | 0,10 | **0,00145 %/h** | **~6 898 h** | **~13 795 h** |
| **FC + Pin + Siêu tụ** *(EMS lọc tần số tối ưu)* | 2 | 0,25 | 0,01 | 0,02 | **0,00065 %/h** | **~15 370 h** | **~30 741 h** |

> **Chú ý kỹ thuật quan trọng:** Con số `~6 898 h` đến `~15 370 h` là **ước tính lý tưởng với $k_p = 1$** nhằm thấy rõ **tỷ lệ cải thiện 3,6× đến 7,9×** nhờ cắt giảm $n_1, t_1, t_2$. Trong thực tế bay UAV, các yếu tố rung động khung thân, thay đổi áp suất khí quyển, bụi bẩn và độ ẩm biến thiên đẩy $k_p > 1$ — đó là lý do các hãng hàng không như Intelligent Energy đưa mức bảo hành thương mại thực tế **1 000 giờ**.

---

## 5. Ràng buộc tích hợp & cấu hình điều khiển cho UAV

```text
[Bình H2 COPV 350 bar] --> [Van điều áp 0.6–0.9 bar] --> [PEMFC Stack]
                                                               |
                                            [DC-DC 1 chiều + Diode chống dòng ngược]
                                                               |  (giới hạn dP/dt!)
                                                               v
                                                      === BUS DC (24V/48V) ===
```

1. **Giới hạn độ dốc công suất (slew-rate limiter):** Khống chế $\left|dP_{\text{FC}}/dt\right|$ ở mức thấp (khuyến nghị vùng vận hành mượt, tách biệt xung > 0,05–0,1 Hz đẩy sang pin và siêu tụ) để hạn chế $n_1$ và hiện tượng gas starvation.
2. **Dải công suất vàng:** Giữ Fuel Cell chạy trong khoảng **25%–80% $P_{\text{rated}}$** (Ballard ghi nhận suất tiêu hao $\text{H}_2$ đạt tối thiểu quanh vùng 25–50% $P_{\max}$). Cắt vùng `< 15%` để tránh idling gần OCV ($t_1$) và cắt vùng `> 85%` để tránh ngập nước/nóng cục bộ ($t_2$).
3. **Diode chặn dòng ngược & khởi động một lần:** Bắt buộc mắc diode lý tưởng hoặc DC-DC một chiều để ngăn dòng hồi/dòng từ pin nạp ngược vào stack. Tránh tắt/bật stack giữa chuyến bay ($n_2 \le 1$ lần/chuyến).
4. **Hiệu chỉnh áp suất theo độ cao:** Ở độ cao 2 000–3 000 m, mật độ oxy ($\text{O}_2$) giảm làm tăng tổn hao khuếch tán cathode và đòi hỏi quạt cấp khí quay nhanh hơn (tăng tải ký sinh BoP) — cần bù thêm hệ số độ cao vào $k_p$ hoặc giới hạn $P_{\text{rated}}$ theo mật độ không khí.

---

## 6. Đoạn mã mẫu tích hợp vào mô phỏng (Python / tương đương MATLAB)

```python
def pemfc_degradation_step(n1_cycles, n2_startstop, t1_idle_h, t2_high_h, kp=1.0):
    """Tính phần trăm suy giảm PEMFC tích lũy theo Pei et al. (2008) / H2MODUS."""
    P1 = 0.0000593  # %/cycle (load change)
    P2 = 0.00196    # %/cycle (start-stop)
    P3 = 0.00126    # %/h     (idling near OCV)
    P4 = 0.00147    # %/h     (high power)
    d_pct = kp * (P1 * n1_cycles + P2 * n2_startstop + P3 * t1_idle_h + P4 * t2_high_h)
    return d_pct
```

---

## 7. Chốt đề xuất lựa chọn Fuel Cell

* **Ưu tiên 1 (Bay UAV thực tế, ưu tiên độ tin cậy & khối lượng nhẹ):** **Intelligent Energy IE-SOAR 800** (1,45 kg, 551,7 W/kg, dải −5 °C đến +40 °C, DC-DC 24–48 V tích hợp, bảo hành 1 000 giờ).
* **Ưu tiên 2 (Cân bằng bay UAV + nghiên cứu lão hóa minh bạch số cell):** **H3 Dynamics AEROSTAK 1000-LV** (50 cell, 28,0–47,5 V, 2,15 kg) hoặc **AEROSTAK 500** (45 cell, ~1,58 kg) ghép bình **Series A12 (350 bar, 3,30 kg)**. Nếu thiết kế bus 48 V / 10S–12S thì nâng lên **AEROSTAK 1000-HV** (65 cell, 2,10 kg).
* **Ưu tiên 3 (Chỉ dùng bệ thử HIL / hiệu chuẩn tham số `mo_hinh.md`):** **Horizon H-1000XP** (50 cell, 5,0 kg, mở hoàn toàn telemetry U–I và van purge).

---

## 8. Tài liệu tham khảo & datasheet

1. Intelligent Energy — *IE-SOAR 800 Hydrogen Fuel Cell*: https://www.intelligent-energy.com/our-products/ie-soar-fuel-cells-for-uavs/ie-soar-800/
2. H3 Dynamics — *AEROSTAK & H2 Storage Brochure (2022–2023)*: https://uavpropulsiontech.com/wp-content/uploads/2023/03/H3D_H2Brochure_2023.pdf
3. Horizon Educational — *H-1000 XP Fuel Cell System*: https://www.horizoneducational.com/h-1000-xp-fuel-cell-system/p1407
4. Ballard Power Systems — *Hydrogen Fuel Cells for UAVs Refueling Developments (White Paper)*: https://info.ballard.com/hubfs/Premium%20Content/Hydrogen%20Fuel%20Cells%20for%20UAVs%20Refueling%20Developments/WP-Hydrogen-Fuel-Cells-for-UAVs-Refueling-Developments.pdf
5. Pei, P., Chang, Q., & Tang, T. (2008) — *A quick evaluating method for automotive fuel cell lifetime*, Int. J. Hydrogen Energy 33(14):3829–3836: https://www.researchgate.net/publication/223177658_A_quick_evaluating_method_for_automotive_fuel_cell_lifetime
6. H2MODUS (2025) — *EMS Comparison Tool and Core Model (Eq. 3-22, degradation parameters P1–P4)*: https://www.han.nl/projecten/2023/h2-modus/H2modus-EMS-Comparison-Tool-and-Core-Model.pdf
7. NATO STO — *Power Sources for Unmanned Applications (STO-TR-SET-173-Part-II, Aeropak ref.)*: https://publications.sto.nato.int/publications/STO%20Technical%20Reports/STO-TR-SET-173-Part-II/$$TR-SET-173-Part-II-ALL.pdf
