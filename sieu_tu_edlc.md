# Phân Tích Lựa Chọn & Mô Hình Lão Hóa Siêu Tụ Điện (EDLC) cho UAV Cánh Bằng

> **Phạm vi & giả định tích hợp với `mo_hinh.md`:** Trong kiến trúc lai **PEMFC + Pin + Siêu tụ** cho UAV cánh bằng (bus **24 V / 6S**, **28,8–33,6 V / 8S** hoặc **48 V / 12S**), siêu tụ điện hai lớp (**EDLC — Electric Double-Layer Capacitor**) đảm nhận **cắt đỉnh công suất tần số cao (high-frequency peak shaving)** — hấp thụ dòng giật khi cất cánh, gió giật (gusts), thay đổi góc lái/ga đột ngột và lọc gợn chuyển mạch để bảo vệ cả **PEMFC** lẫn **pin Li-ion**. Tài liệu này tập trung hoàn toàn vào **hiệu năng điện – nhiệt, khối lượng, cơ chế lão hóa và cấu trúc ghép bus**, không xét giá thành.

---

## 1. Mục tiêu kỹ thuật & tiêu chí lựa chọn EDLC

1. **Điện trở nối tiếp tương đương cực thấp ($\text{ESR}_{\text{DC}}$):** Quyết định sụt áp tức thời ($\Delta V = I \cdot \text{ESR}$), hiệu suất truyền công suất và nhiệt lượng sinh ra ($I_{\text{RMS}}^2 \cdot \text{ESR}$).
2. **Thông số nhiệt tích hợp sẵn ($R_{ca}$, $C_{th}$):** Cho phép mô hình hóa chính xác nhiệt độ lõi cell $\theta_c(t)$ — yếu tố chi phối trực tiếp tốc độ lão hóa Eyring.
3. **Biên độ điện áp cell chịu đựng (derating margin):** Siêu tụ rất nhạy cảm với quá áp; chọn đúng số cell nối tiếp ($N_s$) sẽ nhân tuổi thọ lên nhiều lần mà không tăng độ phức tạp.
4. **Cân đối năng lượng hữu dụng vs khối lượng:** Tùy mục tiêu là lọc xung **dưới 1 giây** (PWM/ESC) hay đỡ pha **leo cao / gió giật 5–15 giây**.
5. **Chịu rung động khung bay:** Phù hợp tiêu chuẩn rung cơ học (ví dụ `IEC 61373` trên các dòng công nghiệp) khi gắn trên thân UAV cánh bằng.

---

## 2. So sánh các ứng viên cell & module EDLC tiêu biểu

### 2.1. Bảng thông số kỹ thuật cốt lõi (từ datasheet nhà sản xuất)

| Thông số | **Maxwell BCAP0025 P270** | **Maxwell BCAP0310 P270 T10** | **Maxwell BCAP0350 E270 T11** | **Eaton XL60 (3000 F)** *(Bệ HIL / tải nặng)* | **Eaton XLR-48 Module** *(Bệ HIL bus 48 V)* | **Eaton TV Series** *(3,0 V cỡ nhỏ)* |
|---|---|---|---|---|---|---|
| **Điện áp định mức ($V_R$)** | **2,70 V** | **2,70 V** *(abs max 2,85 V)* | **2,70 V** *(abs max 2,85 V)* | **2,70 / 2,85 / 3,00 V** | **48,6 V** *(surge 51,3 V)* | **3,00 V** |
| **Điện dung danh định ($C_0$)** | **25 F** | **310 F** *(min initial)* | **350 F** *(min initial)* | **3 000–3 400 F** | **166 F** | **3,3–100 F** |
| **$\text{ESR}_{\text{DC}}$ ban đầu** | **Max 25 mΩ** / Typ 16 mΩ (10 ms), 27 mΩ (5 s) | **Max 2,2 mΩ** | **Max 3,2 mΩ** | Siêu thấp *(chi tiết tùy mã 2,7/2,85/3,0 V)* | **Max 5 mΩ** | Tùy mã dung lượng |
| **Dòng rò (72 h @ 25 °C / 20 °C)** | **49 μA** (max) | **0,45 mA** (max) | **0,30 mA** (max) | Rất nhỏ | **5,2 mA** (nom) | Chuẩn IEC62391-1 |
| **Dòng liên tục ($\Delta T = 15\,^\circ\text{C}$)** | — | **25 $\text{A}_{\text{RMS}}$** *(41 A @ $\Delta T$=40 °C)* | **21 $\text{A}_{\text{RMS}}$** *(34 A @ $\Delta T$=40 °C)* | — | **86 $\text{A}_{\text{RMS}}$** | — |
| **Dòng đỉnh / xung** | — | **250 A** (abs max) | **170 A** (abs max) | — | **2 200 A** (xung 1 s) | — |
| **Năng lượng mỗi cell/mod ($\frac{1}{2}CV^2$)** | **91,1 J** (0,025 Wh) | **1 130 J** (0,314 Wh) | **1 276 J** (0,354 Wh) | **10 935 J** (3,04 Wh @ 2,7 V) | **54 Wh** (196 kJ) | Tới **450 J** (ở 100 F, 3 V) |
| **Thông số nhiệt ($R_{ca}$ / $C_{th}$)** | — | **10,9 °C/W** / **60 J/°C** *(dòng BC)* | **10,9 °C/W** / **60 J/°C** | — | **$R_{th} = 0,4\,^\circ\text{C/W}$** | — |
| **Khối lượng & kích thước** | Ø16,0 × 27,5 mm *(cần cân thực tế mẫu mua)* | **60 g**, Ø33,3 × 61,5 mm | Ø33,3 × 61,5 mm *(cùng vỏ BC, cần cân xác nhận)* | **525 g**, Ø60,3–60,7 × 138 mm | Module công nghiệp IP65 nặng | Cell trụ nhỏ xuyên lỗ |
| **Dải nhiệt độ làm việc** | −40 °C đến +65 °C | −40 °C đến +65 °C | −40 °C đến +65 °C | −40 °C đến +65 °C *(+85 °C derate)* | −40 °C đến +65 °C *(+85 °C derate 41 V)* | −40 °C đến +65 °C *(+85 °C derate 2,5 V)* |
| **Tuổi thọ định mức & chu kỳ** | 1 000 h @ 65 °C, 2,7 V | **10 năm DC @ 25 °C / 500 000 chu kỳ** | **10 năm DC @ 25 °C / 500 000 chu kỳ** | **1 500 h @ max V, T / 1 000 000 chu kỳ** *(1 000 h cho bản 3,0 V)* | **1 500 h @ 65 °C, 48,6 V / 1 000 000 chu kỳ** | 1 000 h @ max V, T / **500 000 chu kỳ** |
| **Tiêu chuẩn rung / độ bền** | Chuẩn công nghiệp | Chuẩn dòng Maxwell BC | Chuẩn dòng Maxwell BC | **IEC 61373 Cat. 1 Class B**, UL 810A | **IEC 61373 Cat. 1 Class B**, IP65 | — |

### 2.2. Đánh giá sâu từng lựa chọn

* **Maxwell BCAP0310 P270 T10 vs BCAP0350 E270 T11 — *Lựa chọn tối ưu nhất cho UAV cánh bằng + nghiên cứu lão hóa*:**
  * Dù dung lượng nhỏ hơn 11% (310 F so với 350 F), **BCAP0310** có **ESR tối đa thấp hơn 31%** (2,2 mΩ so với 3,2 mΩ), **dòng đỉnh cao hơn 47%** (250 A so với 170 A) và **dòng liên tục cao hơn 19%** (25 A vs 21 A ở $\Delta T = 15\,^\circ\text{C}$). Nếu ưu tiên **giảm sụt áp và chịu xung gió giật/leo gắt mạnh**, chọn **BCAP0310**; nếu ưu tiên **tích trữ năng lượng nhỉnh hơn + dòng rò thấp hơn (0,30 vs 0,45 mA)**, chọn **BCAP0350**.
  * Cả hai đều được cộng đồng học thuật mô phỏng lão hóa EDLC sử dụng rộng rãi, đặc biệt đã có sẵn **$R_{ca}$ và $C_{th}$** trong datasheet để ghép thẳng mô hình điện – nhiệt.
* **Maxwell BCAP0025 P270 — *Siêu nhẹ nhưng chỉ đủ lọc nhiễu ngắn (< 0,7 s)*:**
  * Rất nhẹ và nhỏ gọn cho UAV cỡ nhỏ muốn giảm gợn dòng chuyển mạch PWM, triệt nhiễu xung cấp ESC/servo, nhưng năng lượng hữu dụng của cả bank 10S chỉ khoảng **333–683 J** — **không đủ** để gánh xung leo cao hay gió giật kéo dài 5–10 giây.
* **Eaton XL60 (3000 F) & XLR-48 (48,6 V, 166 F) — *Chỉ dùng cho bệ thử HIL / UAV hạng cực nặng*:**
  * Chịu rung `IEC 61373` cực tốt và đạt hiệu suất >98%, 1 triệu chu kỳ; tuy nhiên 10 cell XL60 đã nặng **5,25 kg** — phá vỡ ngân sách khối lượng của UAV cánh bằng 10–25 kg. Tuyệt vời để dựng bàn thử kiểm nghiệm EMS mặt đất hoặc mô hình hóa dòng $I_{\text{RMS}}$ lớn.
* **Eaton TV Series (3,0 V, tới 100 F) — *Đáng cân nhắc nếu muốn giảm số cell nối tiếp*:**
  * Vì $V_R = 3,0\text{ V}$ nên có thể giảm số cell xuống 9S cho bus 24–25,2 V (đạt 27 V max), nhưng cần chú ý giới hạn **$\Delta C \le 30\%$** ở EOL (nới lỏng hơn tiêu chuẩn 20% của Maxwell) khi nhập tham số vào mô hình.

> **Cảnh báo hàng OEM không rõ thương hiệu:** Trên thị trường có nhiều cell 2,7 V 350 F/470 F hoặc module bank 8×3000 F không kèm datasheet chuẩn của hãng. Khi cần khớp tham số suy giảm Eyring & ESR thực nghiệm trong repo, bắt buộc sử dụng cell chính hãng (Maxwell / Eaton / Skeleton) có truy xuất lô sản xuất và thông số $\theta_0, V_0$ minh bạch.

---

## 3. Tính toán ghép bank nối tiếp ($N_s$) & so sánh Thụ động vs Chủ động

Công thức năng lượng hữu dụng khi siêu tụ phóng từ $V_{\max}$ xuống $V_{\min}$:

$$\Delta E = \frac{1}{2} C_{\text{eq}} \left( V_{\max}^2 - V_{\min}^2 \right), \qquad C_{\text{eq}} = \frac{C_0}{N_s}, \qquad R_{\text{eq}} = N_s \cdot \text{ESR}_0$$

| Cấu hình bank EDLC | $C_{\text{eq}}$ | $V_{\text{bank,max}}$ | Khối lượng cell | Tổng năng lượng ($E_{\text{tot}}$) | Ghép **thụ động** (6S: 25,2→19,2 V / 12S: 48→38,4 V) | Ghép **chủ động** (DC-DC: $V_{\max} \to 0,5\,V_{\max}$, 75% $E_{\text{tot}}$) | Thời gian đỡ xung 1 kW (chủ động) |
|---|---|---|---|---|---|---|---|
| **10S × BCAP0025** *(bus 6S/24 V)* | 2,50 F | 27,0 V | Rất nhẹ *(cần cân)* | 911 J (0,25 Wh) | **333 J** (0,33 s @ 1 kW) | **683 J** | **0,68 s** |
| **10S × BCAP0310** *(bus 6S/24 V)* | **31,00 F** | **27,0 V** | **0,60 kg** | **11 300 J** (3,14 Wh) | **4 129 J** (4,13 s @ 1 kW) | **8 475 J** | **8,47 s** |
| **10S × BCAP0350** *(bus 6S/24 V)* | **35,00 F** | **27,0 V** | *~0,6–0,7 kg (cần cân)* | **12 758 J** (3,54 Wh) | **4 662 J** (4,66 s @ 1 kW) | **9 568 J** | **9,57 s** |
| **12S × BCAP0310** *(bus 8S/28,8–33,6 V)* | 25,83 F | 32,4 V | **0,72 kg** | 13 559 J (3,77 Wh) | — *(tối ưu qua DC-DC)* | **10 170 J** | **10,17 s** |
| **18S × BCAP0310** *(bus 12S/48 V)* | **17,22 F** | **48,6 V** | **1,08 kg** | **20 339 J** (5,65 Wh) | **7 142 J** (7,14 s @ 1 kW) | **15 254 J** | **15,25 s** |
| **10S × Eaton XL60** *(chỉ HIL)* | 300,00 F | 27,0 V | **5,25 kg** | 109 350 J (30,38 Wh) | 39 960 J (39,96 s @ 1 kW) | 82 012 J | 82,01 s |

> **Hai quy tắc sống còn về điện áp:**
> 1. **Tuyệt đối không dùng 8S (21,6 V max) nối thẳng vào bus 6S (đầy 25,2 V):** Mỗi cell sẽ bị ép lên **3,15 V** (+0,45 V quá áp so với định mức 2,7 V) → phá hủy cực nhanh, sinh khí gây phồng/nổ. Với bus 6S thụ động, **bắt buộc tối thiểu 10S** (25,2 / 10 = **2,52 V/cell**, giảm áp 0,18 V so với $V_R$).
> 2. **Nên chọn ghép chủ động (DC-DC buck-boost hai chiều)** trên UAV bay thật: khai thác được **75% năng lượng** (hơn **gấp đôi** so với ~36,5% của ghép thụ động trên 6S!), đồng thời kiểm soát được đúng dòng cắt đỉnh thay vì để ESR thụ động tự chia dòng.

---

## 4. Cơ chế lão hóa EDLC & mô hình toán học đưa vào `mo_hinh.md`

### 4.1. Bản chất vật lý
Dù không xảy ra phản ứng xen kẽ ion sâu như pin Li-ion, EDLC vẫn lão hóa do **phản ứng điện hóa ký sinh** giữa các nhóm chức bề mặt điện cực carbon hoạt tính và dung môi điện phân dưới tác động đồng thời của **điện áp ($V$)** và **nhiệt độ ($\theta_c$)**:
* Sinh **sản phẩm rắn** lấp đầy vi lỗ xốp (giảm diện tích bề mặt riêng → giảm $C$).
* Sinh **khí** tích tụ trong vùng rỗng/màng ngăn (separator), gây nứt vi mô điện cực và suy giảm tiếp xúc bộ góp dòng (tăng $\text{ESR}$).
* **Tiêu chuẩn hỏng (EOL) chuẩn công nghiệp:** $C \le 0,80\,C_0$ (**giảm 20% điện dung**) hoặc $\text{ESR} \ge 2,0\,\text{ESR}_0$ (**tăng 100% nội trở**).

### 4.2. Định luật Eyring cổ điển (lão hóa thả nổi / calendar)

$$T_{\text{life}}(V, \theta_c) = T_{\text{life}}^{\text{ref}} \cdot \exp\!\left(\ln(2)\,\frac{\theta_c^{\text{ref}} - \theta_c}{\theta_0}\right) \cdot \exp\!\left(\ln(2)\,\frac{V^{\text{ref}} - V}{V_0}\right)$$

Các bộ tham số thực nghiệm chuẩn (tổng hợp bởi **Kreczanik / Venet et al., IEEE TIA 2015**):

| Nguồn tham số | $\theta_0$ | $V_0$ | $T_{\text{life}}(2,7\text{ V}, 65\,^\circ\text{C})$ | Ngoại suy $T_{\text{life}}(2,7\text{ V}, 25\,^\circ\text{C})$ |
|---|---|---|---|---|
| **Maxwell Datasheet** | **10 K** | **100 mV** | **1 500 h** | **2,7 năm** |
| **PSI** | **10 K** | **95 mV** | **1 450 h** | **2,6 năm** |
| **Ampère Lab** | **8,6 K** | **87 mV** | **1 500 h** | **4,4 năm** |

> **Quy tắc ngón tay cái chuẩn xác:** Với bộ tham số Maxwell, cứ **+10 °C** làm tuổi thọ giảm đi **một nửa (2×)**; cứ **+0,1 V (100 mV)** cũng làm tuổi thọ giảm đi **một nửa (2×)**!

**Bảng tuổi thọ ngoại suy theo định luật Eyring ($T_{\text{ref}} = 1\,500\text{ h}$ @ 2,70 V, 65 °C; $\theta_0 = 10\text{ K}$, $V_0 = 0,10\text{ V}$):**

| Điện áp cell ($V$) | 25 °C | 35 °C | 45 °C | 55 °C | 65 °C |
|---|---|---|---|---|---|
| **2,70 V** *(100% $V_R$)* | 24 000 h (2,7 năm) | 12 000 h (1,4 năm) | 6 000 h | 3 000 h | 1 500 h |
| **2,52 V** *(10S trên bus 6S = 25,2 V)* | **83 573 h (9,5 năm)** | 41 786 h (4,8 năm) | 20 893 h (2,4 năm) | 10 447 h (1,2 năm) | 5 223 h |
| **2,40 V** *(derate 0,30 V)* | **192 000 h (21,9 năm)** | 96 000 h (11,0 năm) | 48 000 h (5,5 năm) | 24 000 h (2,7 năm) | 12 000 h |
| **2,25 V** *(derate 0,45 V)* | **543 058 h (62,0 năm)** | 271 529 h (31,0 năm) | 135 765 h (15,5 năm) | 67 882 h (7,7 năm) | 33 941 h |

→ Chỉ riêng việc chọn **10S** thay vì chạy sát 2,70 V trên bus 6S đã kéo điện áp mỗi cell xuống **2,52 V**, nhân tuổi thọ lên **$2^{(2,70 - 2,52)/0,10} = \mathbf{3,48\times}$**!

### 4.3. Mô hình biến trạng thái lão hóa động ($\text{SoA}$) có xét $I_{\text{RMS}}$ (cho Simulink)

Định nghĩa biến **State-of-Aging** $\text{SoA}(t) \in [0, 1]$ ($0$ = mới, $1$ = chạm EOL):

$$\frac{d\,\text{SoA}}{dt}(V, \theta_c) = \frac{1}{T_{\text{life}}(V, \theta_c)}$$

Nếu xét thêm gia tốc do **dòng xung hiệu dụng $I_{\text{RMS}}$** (theo mô hình chu kỳ động `HAL-02987233`, trích từ Kreczanik et al.):

$$\tau_d(t) = \tau_0 \cdot \exp\!\left(-\frac{\theta(t)}{\theta_0'} - \frac{v(t)}{v_0'} - \frac{i_{\text{rms}}(t)}{i_{\text{rms0}}'}\right)$$

*(Trong tài liệu chu kỳ động đó: $\theta_0' = 10/\ln 2$, $v_0' = 0.2/\ln 2$, $i_{\text{rms0}}' = 30/\ln 2$, tương ứng mỗi mức giảm 10 °C, 0,2 V hoặc 30 A làm gấp đôi $\tau_d$. Chú ý sự khác biệt giữa $V_0 = 87\text{–}100\text{ mV}$ ở thử nghiệm lịch/float so với $200\text{ mV}$ ở một số thí nghiệm chu kỳ — nên dùng bộ thận trọng 100 mV cho thiết kế an toàn!)*

Cập nhật **$C$** và **$\text{ESR}$** theo $\text{SoA}$ (Venet et al., 2015, eq. 4–5):

$$C(\text{SoA}) = C_0 \cdot \left(0.95 - 0.15 \cdot \text{SoA}\right)$$

$$\text{ESR}^{-1}(\text{SoA}) = \text{ESR}_0^{-1} \cdot \left(1 - 0.30 \cdot \text{SoA}\right)$$

*(Ghi chú: hệ số `0.95` đại diện cho pha sụt nhanh ~5% ban đầu — "burn-in" — trước khi suy giảm tuyến tính xuống `0.80` tại $\text{SoA} = 1$; nội trở tương ứng tăng lên gấp $\sim 1/0.70 \approx 1,43\times$ ở phần tuyến tính hoặc chạm ngưỡng $2\times$ trong tiêu chuẩn EOL thực nghiệm.)*

### 4.4. Mô hình nhiệt điện 1 nút ghép thẳng với datasheet Maxwell

$$C_{th}\,\frac{d\theta_c}{dt} = I_{\text{SC}}^2 \cdot \text{ESR}(\text{SoA}) - \frac{\theta_c - \theta_{\text{amb}}}{R_{ca}}$$

Với `BCAP0310` / `BCAP0350`, điền trực tiếp **$R_{ca} = 10.9\,^\circ\text{C/W}$** và **$C_{th} = 60\text{ J/}^\circ\text{C}$** (trường hợp không có luồng gió cưỡng bức; nếu đặt trong khe gió thân UAV, $R_{ca}$ thực tế còn nhỏ hơn giúp cell mát hơn!).

---

## 5. Yêu cầu mạch cân bằng & phân tầng EMS

1. **Mạch cân bằng điện áp cell (Cell Balancing — BẮT BUỘC):** Dung sai điện dung ban đầu của EDLC rất lớn (**−0% đến +20% hoặc ±20%**). Nếu ghép nối tiếp 10S–18S **không có mạch cân bằng**, các cell có $C$ nhỏ hơn sẽ bị nạp vượt 2,70 V trong khi tổng điện áp bank vẫn bình thường — gây lão hóa dây chuyền cục bộ (cascading failure). Dùng **cân bằng chủ động** (ưu tiên vì ít tổn hao rò) hoặc điện trở cân bằng giá trị tối ưu + cảnh báo quá áp từng cell.
2. **Phân tần công suất (EMS 3 lớp) chuẩn cho `mo_hinh.md`:**

```text
P_load(t)  ──┬──► Lọc thông thấp (f < ~0,05 Hz) + giới hạn dP/dt ──► PEMFC (nền hành trình)
             ├──► Băng trung tần (~0,05 – 0,5 Hz)                 ──► Pin Li-ion 21700 (leo dốc, gió ngược, dự phòng)
             └──► Lọc thông cao (f > ~0,5 Hz) / xung ngắn 1–10 s  ──► Siêu tụ EDLC (cất cánh, gió giật, PWM)
```

3. **Lưu ý khởi động (Pre-charge):** Siêu tụ ở trạng thái rỗng (0 V) có nội trở gần bằng 0 → bắt buộc có **mạch nạp mồi (pre-charge resistor / soft-start DC-DC)** trước khi đóng contactor vào bus pin hoặc Fuel Cell để tránh dòng khởi động hàng trăm ampe gây hỏng relay/đầu nối XT90.

---

## 6. Đoạn mã mẫu tích hợp vào mô phỏng (Python / tương đương MATLAB)

```python
import math

def edlc_eyring_soa_step(V_cell, T_celsius, dt_hours,
                         T_ref_h=1500.0, T_ref_C=65.0, V_ref=2.70,
                         theta0=10.0, V0=0.10):
    """Cập nhật gia số State-of-Aging (dSoA) cho siêu tụ theo định luật Eyring."""
    t_life = (T_ref_h
              * math.exp(math.log(2.0) * (T_ref_C - T_celsius) / theta0)
              * math.exp(math.log(2.0) * (V_ref - V_cell) / V0))
    return dt_hours / t_life

def edlc_params_from_soa(C0, ESR0, soa):
    """Cập nhật C và ESR theo Venet et al. (2015), giới hạn soa trong [0, 1]."""
    soa_c = min(max(soa, 0.0), 1.0)
    C_now = C0 * (0.95 - 0.15 * soa_c)
    ESR_now = ESR0 / (1.0 - 0.30 * soa_c)
    return C_now, ESR_now
```

---

## 7. Chốt đề xuất lựa chọn Siêu tụ

* **Ưu tiên 1 (UAV cánh bằng bay thật cần đệm xung thực sự 5–15 giây + mô hình lão hóa chuẩn):** **Maxwell BCAP0310 P270 T10** (nếu ưu tiên ESR cực thấp 2,2 mΩ & dòng đỉnh 250 A, **10S = 0,60 kg** cho bus 24 V/6S hoặc **12S = 0,72 kg** cho bus 8S `AEROSTAK 1000-LV` hoặc **18S = 1,08 kg** cho bus 48 V/12S) — ghép **qua DC-DC buck-boost hai chiều** kèm mạch cân bằng cell.
* **Ưu tiên 2 (Khi ưu tiên thêm dung lượng & dòng rò thấp hơn chút):** **Maxwell BCAP0350 E270 T11** (cùng vỏ Ø33,3 × 61,5 mm, 350 F, ESR max 3,2 mΩ).
* **Ưu tiên 3 (UAV rất nhỏ chỉ cần lọc gợn PWM / xung < 0,7 giây):** **Maxwell BCAP0025 P270** (10S cho bus 6S).
* **Ưu tiên 4 (Chỉ dùng bệ thử HIL mặt đất kiểm định EMS):** **Eaton XL60 (3 000 F)** (chuỗi 10S, 5,25 kg) hoặc **Eaton XLR-48 (48,6 V, 166 F)**.

---

## 8. Tài liệu tham khảo & datasheet

1. Maxwell Technologies — *BC Series Ultracapacitors Datasheet (BCAP0310 & BCAP0350)*: https://www.mouser.com/datasheet/2/257/Maxwell_BCSeries_DS_1017105-4-1179684.pdf
2. Maxwell Technologies — *Product Matrix (Ultracapacitor Cells, mass & ESR)*: https://www.mouser.com/datasheet/2/257/ProductMatrix_3000489_3-1863549.pdf
3. Maxwell Technologies — *2.7V 25F Ultracapacitor Cell Datasheet (BCAP0025)*: https://maxwell.com/wp-content/uploads/2021/08/2_7_25F_ds_3001978_datasheet.pdf
4. Eaton — *XL60 Supercapacitors Cylindrical Cells Datasheet*: https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-xl60-supercapacitors-cylindrical-cells-data-sheet.pdf
5. Eaton — *XLR-48 Supercapacitor Module Datasheet (48 V, 166 F)*: https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-xlr-48-supercapacitor-module-data-sheet.pdf
6. Eaton — *TV Supercapacitors Cylindrical Cells Datasheet (3.0 V)*: https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-tv-supercapacitors-cylindrical-cells-data-sheet.pdf
7. Kreczanik, P., Venet, P., Hijazi, A., & Clerc, G. — *Study of Supercapacitor Aging and Lifetime Estimation According to Voltage, Temperature, and RMS Current* / *Enhanced Aging Model (IEEE TIA, 2015)*: https://hal.science/hal-01160366/document
8. HAL-02987233 — *Assessment of Aging and Performance Degradation of Supercapacitors (Dynamic $I_{\text{RMS}}$ Eyring formulation)*: https://hal.science/hal-02987233v1/document
