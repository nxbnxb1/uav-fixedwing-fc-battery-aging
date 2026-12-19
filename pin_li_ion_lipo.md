# Phân Tích Lựa Chọn & Mô Hình Lão Hóa Pin Đệm (Li-ion / LiPo) cho UAV Cánh Bằng

> **Phạm vi & giả định tích hợp với `mo_hinh.md`:** Trong hệ **PEMFC + Pin + Siêu tụ** của UAV cánh bằng cỡ 10–25 kg (bus **24 V / 6S**, **28,8 V / 8S** hoặc **36–48 V / 10S–12S**), pin đóng vai trò **bộ đệm năng lượng trung tần (mid-frequency energy buffer)** và **nguồn dự phòng hạ cánh khẩn cấp** khi cạn hoặc ngắt $\text{H}_2$. Tài liệu này đánh giá thuần về **hiệu năng điện – nhiệt, mật độ năng lượng, độ rõ cơ chế lão hóa và độ phù hợp vận hành**, không xét yếu tố giá thành.

---

## 1. Vai trò & tiêu chí lựa chọn pin đệm

Khác với UAV thuần pin (chỉ tối ưu Wh/kg), pin lai trong hệ Fuel Cell phải đồng thời thỏa mãn:

1. **Nội trở DC thấp ($R_{\text{dc}}$):** Giảm sụt áp tức thời ($\Delta V = I \cdot R_{\text{dc}}$) và giảm nhiệt tỏa tự thân ($P_{\text{loss}} = I^2 R_{\text{dc}}$) khi leo dốc hoặc bay ngược gió.
2. **Tuổi thọ chu kỳ cao & dữ liệu hóa học minh bạch:** Có sẵn datasheet chuẩn nhà sản xuất và cấu trúc cell công nghiệp chuẩn hóa (ví dụ 21700) để dễ đối chiếu/hiệu chỉnh mô hình SEI & Arrhenius.
3. **Hiệu năng ở nhiệt độ thấp:** UAV cánh bằng bay cao dễ xuống vùng $-10\,^\circ\text{C}$ đến $5\,^\circ\text{C}$, nơi nội trở tăng vọt và nguy cơ lithium plating cao.
4. **Dòng xả liên tục đủ lớn mà vẫn giữ C-rate vừa phải:** Tránh chạy sát giới hạn nhiệt $70\text{–}80\,^\circ\text{C}$.

---

## 2. So sánh các ứng viên cell Li-ion 21700 & pack LiPo đóng sẵn

### 2.1. Nhóm cell công nghiệp Li-ion 21700 (tự đóng pack — tối ưu cho mô hình hóa lão hóa)

| Thông số | **Molicel INR-21700-P50B** | **Molicel INR-21700-P45B** | **Molicel INR-21700-P42A** | **iFlight Fullsend INR21700-40T (6S1P đóng sẵn)** |
|---|---|---|---|---|
| **Điện áp danh định** | 3,6 V | 3,6 V | 3,6 V | 22,2 V *(pack 6S1P)* |
| **Dung lượng điển hình / min** | **5,0 Ah** (18,0 Wh) | **4,5 Ah** (16,2 Wh) / min 4,35 Ah | **4,2 Ah** (15,12 Wh) / min 4,0 Ah | **4,0 Ah** (88,8 Wh) |
| **Khối lượng cell (max)** | ~**70 g** *(tính theo 18 Wh / 265 Wh/kg ≈ 67,9 g điển hình)* | **70 g (max)** | **70 g (max)** | Pack lắp sẵn |
| **Mật độ năng lượng khối lượng** | **265 Wh/kg** *(hãng công bố)* / **257,1 Wh/kg** *(ở 70 g max)* | **242 Wh/kg** *(hãng công bố)* / **231,4 Wh/kg** *(ở 70 g max)* | **190–216 Wh/kg** *(tùy tính ở min hay typical)* | Mật độ cao chuyên tầm xa |
| **Mật độ năng lượng thể tích** | **714 Wh/L** | **643 Wh/L** *(thông số thương mại)* | **535 Wh/L** | Nhỏ gọn FPV 7–10" |
| **Nội trở (Impedance)** | **12,8 mΩ** *(trang chính thức Molicel)* | **AC 7 mΩ** (30% SoC) / **DC 15 mΩ** (50% SoC) | **AC 10 mΩ** (1 kHz) / **DC 16 mΩ** (10 A/1 s) | — *(phụ thuộc cấu trúc hàn pack)* |
| **Dòng xả liên tục cực đại** | **60 A** (12C) | **45 A** (10C, ngắt nhiệt 80 °C) | **45 A** *(giảm chu kỳ khi xả cao)* | Thấp hơn LiPo, cần siêu tụ đỡ xung |
| **Sạc nhanh cực đại** | **5C (25 A)** | **3C (13,5 A, ngắt nhiệt 70 °C)** / chuẩn 4,5 A | **8,4 A** / chuẩn 4,2 A | — |
| **Tuổi thọ chu kỳ công bố** | **1 400 chu kỳ** *(xả 100 W, gấp đôi P45B)* | **~700 chu kỳ** *(cùng điều kiện xả 100 W)* | **500 chu kỳ** *(sạc 4,2 A / xả 10 A tới 80%)* | Không công bố chi tiết |
| **Hiệu năng lạnh / nhiệt độ** | Đỉnh **238 W @ −10 °C** | Xả tốt môi trường lạnh | Sạc −20~60 °C *(khuyến cáo >0 °C để tránh plating)*, xả −40~60 °C | — |
| **Độ minh bạch dữ liệu lão hóa** | Rất cao (mới nhất, ít bài báo cũ hơn P42A) | Rất cao (datasheet PDF v1.2 rõ ràng) | **Cao nhất** (rất phổ biến trong bài báo học thuật) | Trung bình (giấu cell match/tab) |

### 2.2. Nhóm pack LiPo đóng sẵn (thử nghiệm nhanh, xả xung rất cao)

| Pack LiPo 6S (22,2 V) | Dung lượng | Khối lượng | Mật độ năng lượng | Dòng xả liên tục / đỉnh | Đầu nối & đặc tính nổi bật |
|---|---|---|---|---|---|
| **SLS XTRON 4000mAh 6S1P 40C/80C** | 4,0 Ah (88,8 Wh) | **595 g** | **149,2 Wh/kg** | **160 A (40C)** / **320 A (80C)** | XT90 chống tia lửa; sạc tối đa 4C (16 A); hợp cất cánh mạnh nhưng tuổi thọ ngắn hơn Li-ion 21700. |
| **Tattu 6S 6000mAh 35C** | 6,0 Ah (133,2 Wh) | — | Cân bằng tầm trung | 35C *(210 A lý thuyết)* | XT60; cân bằng giữa dòng đệm và năng lượng dự phòng. |
| **Auline UAV 6800mAh 6S1P 35C** | 6,8 Ah (151,0 Wh) | — | Trung bình khá | 35C | XT60; nhà sản xuất đo xác thực bằng **NEWARE CT 4004** (giảm sai lệch dung lượng ảo). |
| **Tattu 16000mAh 6S1P 30C (G-Tech)** | 16,0 Ah (355,2 Wh) | — | Cao *(stacking)* | **96 A liên tục** *(theo trang thông số Tattu)* | Công nghệ xếp chồng (lamination) giảm **27% nội trở** so với cell cuộn; giữ **80% sau 500 chu kỳ**; nhiệt độ **−20 °C đến 60 °C**. |
| **Tattu 22000mAh 6S 25C** | 22,0 Ah (488,4 Wh) | — | **~200 Wh/kg** | 25C | XT90; chọn lọc đồng đều cell chặt chẽ; chỉ hợp làm nguồn dự phòng lớn cho UAV nặng / VTOL. |

### 2.3. So sánh chiến lược: Cell 21700 tự đóng pack vs LiPo đóng sẵn
* **Cell 21700 (`P50B` / `P45B` / `P42A`) thắng tuyệt đối cho bài toán dài hạn & mô hình lão hóa:** Mật độ năng lượng cao hơn **~55–72%** so với LiPo xả cao (231–265 Wh/kg vs 149 Wh/kg trên SLS XTRON 4000mAh), tuổi thọ chu kỳ cao gấp **1,4×–2,8×**, vỏ thép trụ an toàn cơ học và đặc biệt dễ kiểm tra từng thông số (IR, $dQ/dV$, nhiệt độ bề mặt). **Điểm cần lưu ý:** bắt buộc thiết kế pack ≥ 2P (nếu không ghép siêu tụ lớn), hàn kẽm/busbar đồng nickel đủ tiết diện + **BMS có cân bằng cell & đo nhiệt NTC**.
* **LiPo đóng sẵn thắng khi cần thử nghiệm bay ngay hoặc tải VTOL đỉnh >150 A trong không gian nhỏ:** Tuy nhiên tuổi thọ chu kỳ thực tế ở C-rate cao khó kiểm soát, nội trở tăng nhanh và phồng túi pouch khi giữ ở 100% SoC lâu (đặc biệt bất lợi khi gắn chung với Fuel Cell thường giữ pin đệm ở trạng thái đầy!).

---

## 3. Tính toán mở rộng pack (Pack Scaling) theo cấu hình bus UAV

Tính toán thuần trên khối lượng cell (khi thiết kế thực tế cần cộng thêm **~10–15%** khối lượng cho khung giữ, busbar đồng/niken, BMS, cảm biến NTC và dây nguồn XT60/XT90):

| Cấu hình | Điện áp danh định | Dung lượng | Năng lượng | Khối lượng cell | Dòng xả max | $R_{\text{dc}}$ pack | Tổn hao nhiệt @ 60 A ($I^2 R_{\text{dc}}$) | Phù hợp với PEMFC |
|---|---|---|---|---|---|---|---|---|
| **P50B — 6S2P** | 21,6 V | 10,0 Ah | 216,0 Wh | **0,84 kg** | **120 A** | **38,4 mΩ** | **138,2 W** | IE-SOAR 800 (bus 24 V / 6S) |
| **P50B — 6S3P** | 21,6 V | 15,0 Ah | 324,0 Wh | **1,26 kg** | **180 A** | **25,6 mΩ** | **92,2 W** | IE-SOAR 800 (đệm + dự phòng dài) |
| **P50B — 8S2P** | 28,8 V | 10,0 Ah | 288,0 Wh | **1,12 kg** | **120 A** | **51,2 mΩ** | **184,3 W** | **AEROSTAK 1000-LV** (hãng gợi ý 8S) |
| **P50B — 10S2P** | 36,0 V | 10,0 Ah | 360,0 Wh | **1,40 kg** | **120 A** | **64,0 mΩ** | **230,4 W** | **AEROSTAK 1000-HV** / IE-SOAR 48 V |
| **P45B — 6S2P** | 21,6 V | 9,0 Ah | 194,4 Wh | **0,84 kg** | 90 A | 45,0 mΩ | 162,0 W | IE-SOAR 800 (baseline chuẩn) |
| **P45B — 6S3P** | 21,6 V | 13,5 Ah | 291,6 Wh | **1,26 kg** | 135 A | 30,0 mΩ | 108,0 W | IE-SOAR 800 |
| **P45B — 8S2P** | 28,8 V | 9,0 Ah | 259,2 Wh | **1,12 kg** | 90 A | 60,0 mΩ | 216,0 W | AEROSTAK 1000-LV |
| **P42A — 6S2P** | 21,6 V | 8,4 Ah | 181,4 Wh | **0,84 kg** | 90 A | 48,0 mΩ | 172,8 W | Tham chiếu học thuật bus 6S |
| **P42A — 6S3P** | 21,6 V | 12,6 Ah | 272,2 Wh | **1,26 kg** | 135 A | 32,0 mΩ | 115,2 W | Tham chiếu học thuật bus 6S |

> **Nhận xét nhiệt cực kỳ quan trọng:** Ở dòng 60 A, chuyển từ **P42A 6S2P** sang **P50B 6S3P** giảm nhiệt tỏa ngay trong pack từ **172,8 W xuống 92,2 W (giảm 46,6%)** — giúp giảm trực tiếp gia tốc lão hóa Arrhenius! Nếu ghép thêm **siêu tụ EDLC** để cắt đỉnh xung, pin sẽ hầu như chỉ chạy dưới **20–30 A (≤ 2C)**, giữ mát hơn nhiều.

---

## 4. Cơ chế lão hóa Li-ion & mô hình toán học đưa vào `mo_hinh.md`

### 4.1. Các cơ chế vật lý chính
1. **Phát triển lớp SEI (Solid Electrolyte Interphase):** Xảy ra cả khi nghỉ (calendar aging) lẫn khi sạc/xả (cycling), tiêu thụ ion lithium khả dụng (**LLI — Loss of Lithium Inventory**) và tăng nội trở. Tốc độ tăng theo hàm mũ của **điện áp cell / SoC** và **nhiệt độ** (Arrhenius), thường tỷ lệ với $t^{0.5}$ đến $t^{0.75}$.
2. **Mạ Lithium (Lithium Plating):** Xảy ra khi **nạp pin** (hoặc dòng nạp ngược từ Fuel Cell / phanh tái sinh) ở **nhiệt độ thấp ($< 0\text{–}5\,^\circ\text{C}$)**, **C-rate cao** hoặc **SoC gần 100%**. Gây tụt dung lượng phi tuyến (knee point) và rủi ro đoản mạch dendrite.
3. **Nứt hạt vật liệu điện cực (Particle Cracking / LAM):** Do ứng suất cơ học khi các ion $\text{Li}^+$ xen kẽ/tách khỏi mạng tinh thể liên tục ở $\Delta\text{DoD}$ sâu và dòng xả/nạp cao.
4. **Phân hủy điện phân & hòa tan kim loại chuyển tiếp:** Tăng tốc mạnh khi giữ cell ở **$V > 4,1\text{ V}$** và **$T > 40\,^\circ\text{C}$** (trường hợp rất hay gặp nếu UAV đỗ dưới nắng hoặc FC sạc đầy 100% liên tục trong khi chờ cất cánh).

### 4.2. Mô hình lão hóa lịch (Calendar Aging — Schmalstieg et al., 2014, hóa học NMC)

Đây là khung phương trình kinh điển để tách riêng **suy giảm dung lượng** và **tăng nội trở** theo điện áp giữ ($V$, đơn vị V), nhiệt độ ($T$, đơn vị K) và thời gian ($t$, đơn vị ngày):

$$C_{\text{cal}}(t) = 1 - \alpha_{\text{cap}} \cdot t^{0.75}, \qquad R_{\text{cal}}(t) = 1 + \alpha_{\text{res}} \cdot t^{0.75}$$

$$\alpha_{\text{cap}}(V, T) = (7.543 \cdot V - 23.75) \times 10^6 \cdot \exp\!\left(-\frac{6976}{T}\right)$$

$$\alpha_{\text{res}}(V, T) = (5.270 \cdot V - 16.32) \times 10^5 \cdot \exp\!\left(-\frac{5986}{T}\right)$$

> **Giới hạn hiệu lực:** Dữ liệu gốc được fit trên cell NMC trong vùng điện áp khuyến nghị **$V \le 4,1\text{ V}$** (chính tác giả đã loại bỏ điểm 4,162 V vì lão hóa tăng vọt phi tuyến). Khi áp dụng cho Molicel P45B/P50B, giữ nguyên cấu trúc phương trình và re-fit hệ số tiền mũ theo dữ liệu kiểm chứng cell.

**Kiểm tra độ nhạy sau 1 năm ($t = 365$ ngày) bằng mô hình Schmalstieg:**

| Điện áp cell ($V$) | 20 °C ($\Delta C / \Delta R$) | 25 °C ($\Delta C / \Delta R$) | 35 °C ($\Delta C / \Delta R$) | 45 °C ($\Delta C / \Delta R$) |
|---|---|---|---|---|
| **3,70 V** (~45–50% SoC) | −1,61% / +3,60% | **−2,39% / +5,07%** | −5,12% / +9,72% | −10,42% / +17,90% |
| **3,85 V** (~60–65% SoC) | −2,04% / +4,49% | −3,05% / +6,33% | −6,51% / +12,13% | −13,26% / +22,35% |
| **4,00 V** (~80% SoC) | −2,48% / +5,39% | −3,70% / +7,58% | −7,90% / +14,55% | −16,10% / +26,80% |
| **4,10 V** (~90–95% SoC) | −2,77% / +5,98% | −4,13% / +8,42% | **−8,83% / +16,16%** | **−17,99% / +29,76%** |

→ *Ý nghĩa vận hành cho UAV:* Chỉ riêng việc hạ mức sạc duy trì từ **4,10 V xuống 3,70–3,85 V** và tránh giữ pin nóng ở 35–45 °C đã giúp **cắt giảm ~3,7× tốc độ suy giảm dung lượng lịch**!

### 4.3. Mô hình lão hóa chu kỳ (Cycle Aging — Wang et al., 2011)

Cấu trúc bán thực nghiệm theo **C-rate ($c$)**, **nhiệt độ ($T$, K)** và **tổng điện lượng xả tích lũy ($Ah$ throughput)**:

$$Q_{\text{loss}}[\%] = B(c) \cdot \exp\!\left(-\frac{E_a(c)}{R \cdot T}\right) \cdot (Ah)^z$$

với:
* $R = 8.314\ \text{J/(mol·K)}$
* $E_a(c) = 31700 - 370.3 \cdot c \ [\text{J/mol}]$
* $z = 0.55$
* Quy ước ngưỡng cuối đời (EOL): $Q_{\text{loss}} = 20\%$ ($\text{SOH} = 1 - Q_{\text{loss}}/20\%$).

> **Lưu ý hiệu chỉnh:** Bộ hằng số $(31700, 370.3, 0.55)$ gốc được xác định trên **cell LFP (A123 ANR26650M1)**. Khi áp dụng vào Molicel P45B/P50B (NMC/NCA), dùng dạng hàm mũ Arrhenius – Ah này làm *template*, và cần hiệu chỉnh $B(c)$ và $E_a(c)$ từ dữ liệu datasheet (ví dụ Molicel P42A: 500 chu kỳ @ 10 A tới 80%; P50B: 1 400 chu kỳ @ 100 W).

**Hệ số tăng tốc Arrhenius $\exp\!\big(-E_a(c)/(RT)\big)$ quy chuẩn theo mốc (1C, 25 °C = 1,00×):**

| C-rate ($c$) | 15 °C | 25 °C | 35 °C | 45 °C | 55 °C |
|---|---|---|---|---|---|
| **0,5C** | 0,60× | 0,93× | 1,40× | 2,06× | 2,97× |
| **1,0C** | 0,64× | **1,00×** | 1,51× | 2,21× | 3,18× |
| **2,0C** | 0,75× | 1,16× | 1,74× | 2,55× | 3,64× |
| **4,0C** | 1,03× | 1,57× | 2,33× | **3,37×** | 4,77× |
| **6,0C** | 1,40× | 2,11× | 3,10× | 4,46× | **6,26×** |

→ Ở **4C–6C và nhiệt độ tự đốt nóng 45–55 °C**, tốc độ lão hóa tăng vọt **3,4× đến 6,3×** so với chế độ đệm êm **1C, 25 °C**. Điều này lý giải vì sao **siêu tụ EDLC** phải gánh phần xung nhọn thay pin!

---

## 5. Ràng buộc thiết kế & điều phối BMS / EMS trên UAV

1. **Cửa sổ SoC hành trình 30%–80%** (tương ứng ~$3,55\text{–}4,00\text{ V/cell}$): Không để Fuel Cell nạp ép lên 4,20 V khi bay hành trình — giảm đồng thời SEI tốc độ cao và nguy cơ lithium plating khi cần nạp lại nhanh.
2. **Bảo vệ nhiệt khi sạc lạnh:** Khóa nạp ngược từ Fuel Cell vào pin khi nhiệt độ cell **$< 0\text{–}5\,^\circ\text{C}$** (cho phép xả nhưng không nạp dòng cao). Thiết kế khe thông gió ram-air nhẹ cho khối cell 21700 trong thân UAV.
3. **Dự phòng hạ cánh khẩn cấp:** Dung lượng năng lượng tối thiểu của pack đệm phải đảm bảo UAV quay về hoặc hạ cánh an toàn tối thiểu **10–15 phút** ở công suất hành trình (ví dụ ở 650 W: cần ≥ 160–220 Wh hữu dụng sau khi trừ 20% dự trữ đáy → **6S3P P50B (324 Wh)** hoặc **8S2P P50B (288 Wh)** đạt chuẩn dư dả!).
4. **Cơ chế cân bằng & giới hạn dòng:** Dùng Smart BMS có đo nhiệt NTC trên ít nhất 2 điểm (giữa pack và gần cực dương) và nối tiếp cầu chì / công tắc ngắt điện tử thích hợp.

---

## 6. Đoạn mã mẫu tích hợp vào mô phỏng (Python / tương đương MATLAB)

```python
import math

def schmalstieg_calendar_factor(V_cell, T_celsius):
    """Hệ số suy giảm lịch theo Schmalstieg et al. (2014), T in C, t in days."""
    T_K = T_celsius + 273.15
    alpha_cap = (7.543 * V_cell - 23.75) * 1e6 * math.exp(-6976.0 / T_K)
    alpha_res = (5.270 * V_cell - 16.32) * 1e5 * math.exp(-5986.0 / T_K)
    return alpha_cap, alpha_res

def wang_ea_arrhenius(c_rate, T_celsius):
    """Thành phần Arrhenius của mô hình Wang et al. (2011) theo C-rate và nhiệt độ."""
    R = 8.314
    Ea = 31700.0 - 370.3 * c_rate
    return math.exp(-Ea / (R * (T_celsius + 273.15)))
```

---

## 7. Chốt đề xuất lựa chọn Pin

* **Ưu tiên 1 (Hiệu năng + mật độ năng lượng + tuổi thọ cao nhất cho UAV bay thật):** **Molicel INR-21700-P50B** đóng cấu hình **6S3P** (cho IE-SOAR 800 @ 24 V) hoặc **8S2P** (cho AEROSTAK 1000-LV @ ~28,8–33,6 V) — 1 400 chu kỳ @ 100 W, nội trở thấp nhất, hoạt động tốt tới −10 °C.
* **Ưu tiên 2 (Cân bằng xác thực mô hình & sẵn tài liệu kỹ thuật):** **Molicel INR-21700-P45B** (datasheet PDF v1.2 rõ AC 7 mΩ / DC 15 mΩ) hoặc **Molicel INR-21700-P42A** (nhiều dữ liệu aging học thuật nhất để kiểm chứng đường cong suy giảm).
* **Ưu tiên 3 (Thử nghiệm bay gấp / tải VTOL xung rất cao, không đặt nặng mô hình lão hóa dài hạn):** **SLS XTRON 4000mAh 6S1P 40C/80C** (gọn nhẹ 595 g, chịu 160 A liên tục / 320 A burst) hoặc **Tattu 16000mAh 6S1P 30C** (công nghệ lamination cho UAV nặng).

---

## 8. Tài liệu tham khảo & datasheet

1. Molicel — *INR-21700-P50B Official Product Page*: https://www.molicel.com/inr-21700-p50b/
2. Molicel — *INR-21700-P45B Official Product Datasheet (v1.2 PDF)*: https://www.molicel.com/wp-content/uploads/INR21700P45B_1.2_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf
3. Molicel — *INR-21700-P42A Official Product Datasheet (V4 PDF)*: https://www.molicel.com/wp-content/uploads/INR21700P42A-V4-80092.pdf
4. Tattu — *16000mAh 6S1P 22.2V 30C UAV LiPo Battery*: https://www.tattuworld.com/products/tattu-16000mah-6s1p-22-2v-30c-uav-lipo-battery-with-as150-xt150-plug.html
5. Schmalstieg, J., Käbitz, S., Ecker, M., & Sauer, D. U. (2014) — *From Accelerated Aging Tests to a Lifetime Prediction Model: Analyzing Lithium-Ion Batteries (EVS27)*: https://www.citelec.org/EVS27/download.php?f=papers/EVS27-2870281.pdf
6. Wang, J. et al. (2011) — *Cycle-life model for graphite-LiFePO4 cells*, được tổng hợp tham số tại *Optimal Charging of Li-Ion Batteries with Coupled Electro-Thermal Dynamics* (UC Berkeley): https://ecal.studentorg.berkeley.edu/pubs/IEEE-TVT-ETAC-HEP_Final.pdf
