# Phân tích thông số DC/DC hai chiều (1–2 kW) cho siêu tụ Maxwell BCAP0350 10S nối bus UAV 6S

> **Mục đích:** Bổ sung nguồn datasheet chính hãng cho bộ DC/DC hai chiều nối tổ hợp siêu tụ 10S với bus pin LiHV 6S (~22 V), phục vụ `eta_dcdc` và `m_dcdc` trong `uavsim/params.py` (thay thế tham khảo tạm `[Vic]` vốn là bộ một chiều 1400 W). Tuân thủ `HUONG_DAN.md`: mọi con số dưới đây đều trích từ PDF gốc đã đọc toàn văn; hạng mục chưa có số liệu đo được đánh dấu ⚪.

---

## 1. So sánh các ứng viên từ PDF gốc

| Hạng mục | **CHỌN: BrightLoop ABB BB SP (`V21.01`)** `[BL-BB]` | **LOẠI: BrightLoop DCDC SP (`V22.02`)** `[BL-DC]` | **THAM KHẢO LAB: TI PMP15035 (`TIDT004`)** `[TI-PMP]` | **LOẠI: Sterling Power BB1224120** `[SP-BB]` |
| :--- | :--- | :--- | :--- | :--- |
| Loại / kiến trúc | Buck-Boost hai chiều **không cách ly** (overlapping V, chuyển buck↔boost mượt) | DC/DC hai chiều **cách ly** (tỉ số cố định 22:1) | 2× `LM5170-Q1` (boost → `V_mid = 18 V` → buck), 100 kHz | Battery-to-battery charger hai chiều (12 V ↔ 24 V) |
| Công suất liên tục | **1,7 kW** | 1,9 kW (105 A Single) / Dual 70 A + 35 A (650 W/kênh) | 1,0 kW | ~860 W–1,5 kW (tên 120 A@12 V / 60 A@24 V; bảng p. 3 ghi 60 A@14,4 V, xem ghi chú dưới) |
| Dải điện áp | **Hai phía đều 10–62 VDC** (đặt qua CAN) | HV 250–950 VDC ↔ LV 0–56 VDC | DC **9–18 V** (quá độ 3–40 V), `V_out = 12 V` (đo thực 12,336–12,352 V) | **9–16 VDC** vào (OVP > 16 V); sạc 24 V (26,2–29,4 V) |
| Dòng tối đa | Low side **±60 A**; High side **±90 A** (hoặc 1700 W) | LV 0–105 A (Dual: 35 A/kênh) | Thử đến ~85 A (`I_OUT`) | Vào định mức 130 A; ra ~60 A (>13,6 V) |
| Hiệu suất công bố | **Global > 97%** *(không có đường cong theo tải/áp)* | Global > 94% | Đo thực: **96,81% (9 V)** / **97,29% (12 V)** / **98,09% (18 V)** đỉnh | 95%–97% (không có đường cong) |
| Khối lượng | **325 g** *(KEY FEATURES ghi `<325g`)* | 590 g (LC) / 625 g (FA) | Không ghi trong tài liệu | **1,8 kg** |
| Kích thước | 137,40×104×26,2 mm (FA); 137,42×103×26,3 mm (LC) | 122,4×122×37,8 mm (LC); 122×121,9×43,8 mm (FA) | PCB 4,6×5,6 in (~116,8×142,2 mm), **board trần** | 270×130×73 mm |
| Bảo vệ môi trường / làm mát | **IP67**; quạt 80×80 mm (FA) hoặc LC; −20…40 °C (FA) / −20…80 °C (LC); OTP 105 °C | IP67; LC (≤65 °C) hoặc FA; −40…80 °C; trần 3000 m | Không vỏ IP (phòng lab) | Không đạt IP67; 2 quạt hút; −20…60 °C |
| Điều khiển / phụ kiện | CAN 125 Kbps–1 Mbps (đặt áp 10–62 V, bước 0,015 V, ±0,3% FS; đặt dòng −60…90 A, bước 1 A, <3% FS); IDLE `<300 mW`; không tụ nhôm; đầu nối Souriau 8STA (`01235PN`, `01035PN`, `00205PN`); kèm mating connectors | CAN 125 Kbps–1 Mbps; HV X-cap 100 nF (`no built-in precharge`); IDLE 280 mW | Jumper / tín hiệu `DIR` (>2 V: B→A; <1 V: A→B) | Nút chọn loại ắc quy, không CAN; tự đảo chiều theo áp |
| Hạn dòng khởi động | **`Not included`** | Không tích hợp precharge | — | — |
| Lý do chọn / loại | **CHỌN**: đúng dải áp chồng lấn 10–62 V cho 6S↔10S, nhẹ nhất trong các bộ đóng gói IP67 (325 g), hiệu suất cao (>97%), điều khiển CAN. Mã ví dụ: `BBSPSFA` | **LOẠI**: tối ưu cho bus HV 800 V, nặng gần gấp đôi BB SP, hiệu suất thấp hơn, chế độ LV↔LV 2 cổng bị giới hạn 650 W/kênh | **THAM KHẢO**: dải DC 9–18 V không phủ bus 6S/10S, board trần không vỏ/khối lượng; dùng để tham khảo hình dạng đường cong hiệu suất | **LOẠI**: quá nặng (1,8 kg, gấp 5,5× BB SP), kích thước lớn, đầu vào chỉ 9–16 V, không IP67, không CAN |

*Lưu ý kiểm tra tài liệu gốc `[SP-BB]`*: trang 3 của `BB1224120_manual.pdf` có lỗi in ấn (`60A at 14.4V` mang sang từ bản 12 V, trong khi p. 1 và p. 9 là sạc 24 V) và lớp OCR ẩn của manual cũ khác; các số trong bảng trên chỉ lấy từ hộp thông số BB1224120 hiển thị rõ trên p. 2–3.

---

## 2. Dữ liệu trích xuất đầy đủ từ TI PMP15035 (`TIDT004`, May 2018)

Dùng để tham khảo **hình dạng đường cong hiệu suất theo tải và điện áp** (không áp thẳng giá trị tuyệt đối vì dải áp 9–18 V ≠ 18–27 V).

### Bảng đo hiệu suất (trang 5)

| Table 2 (`V_IN = 9 V`): `I_OUT` (A) | `η` (%) | Table 3 (`V_IN = 12 V`): `I_OUT` (A) | `η` (%) | Table 4 (`V_IN = 18 V`): `I_OUT` (A) | `V_IN` (V) | `I_IN` (A) | `V_OUT` (V) | `η` (%) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0,876 | 79,48 | 0,907 | 79,66 | 0,890 | 18,016 | 0,772 | 12,350 | 79,01 |
| 9,881 | 95,28 | 9,911 | 95,68 | 9,895 | 18,019 | 7,011 | 12,351 | 96,75 |
| 20,792 | 96,46 | 20,331 | 96,59 | 20,108 | 18,030 | 14,095 | 12,350 | 97,72 |
| **30,696** | **96,81** | **29,934** | **97,29** | **30,411** | 18,020 | 21,246 | 12,348 | **98,09** |
| 40,699 | 96,52 | 39,939 | 97,20 | 40,514 | 18,031 | 28,292 | 12,346 | 98,05 |
| 50,293 | 96,08 | 49,938 | 96,96 | 50,308 | 18,024 | 35,190 | 12,345 | 97,92 |
| 60,723 | 95,72 | 60,427 | 96,65 | 60,097 | 18,017 | 42,137 | 12,344 | 97,71 |
| 69,868 | 94,86 | 70,020 | 96,22 | 70,477 | 18,012 | 49,542 | 12,340 | 97,46 |
| 77,792 | 94,34 | 79,914 | 95,72 | 80,760 | 18,009 | 56,931 | 12,338 | 97,19 |
| — | — | 84,915 | 95,50 | 85,058 | 18,025 | 59,991 | 12,337 | 97,04 |

- **Ảnh nhiệt (trang 6, tải liên tục `I_OUT = 84 A`):**
  - `V_IN = 9 V`: mặt trước **92,6 °C**, mặt sau **86 °C**.
  - `V_IN = 12 V`: mặt trước **77,8 °C**, mặt sau **73,2 °C**.
  - `V_IN = 18 V`: mặt trước **71,4 °C**, mặt sau **61,6 °C**.
- **Kích thước PCB (trang 7):** `4,6 × 5,6 in` (~116,8 × 142,2 mm).
- **Đáp ứng đảo chiều `DIR` (trang 11, Fig. 20–21):** `DIR > 2 V` → chiều `B → A`; `DIR < 1 V` → chiều `A → B`.
- **Bảo vệ ngắn mạch (trang 11, Fig. 22–23):** kiểm chứng chiều `A → B`.
- **Bode plot (`V_IN = 12 V, I_OUT = 84 A`, trang 12):** Boost stage crossover `2,06 kHz`, phase margin `54,917°`; Buck stage crossover `11,40 kHz`, phase margin `55,836°`.

*Nhận xét quan trọng cho mô hình:* ngay cả mạch phòng lab đỉnh 98,09% (ở ~30% tải), hiệu suất vẫn rơi xuống **~79% ở tải rất nhẹ (~1% tải)** và giảm **~1,0–2,5 điểm % ở tải đầy (85 A)**. Vì vậy giả thiết `eta_dcdc` hằng số trong `uavsim/supercap.py` cần hiểu là giá trị trung bình vùng tải vừa–cao.

---

## 3. Quy đổi điện–công suất trên cấu hình repo

Cấu hình hiện tại (`uavsim/params.py`, `mo_hinh.md` §1, §4, §5.4): UAV MTOW `22 kg`, bus LiHV 6S (~18,0–25,2 V; danh định ~22 V), siêu tụ Maxwell BCAP0350 10S (`V_hold = 2,52 V/cell` → 25,2 V; tối đa 2,70 V/cell → 27,0 V; `V_min = 1,26 V/cell` → 12,6 V), công suất treo `P_hover = 2850 W`, hành trình `P_cruise_ref = 690 W`, cất cánh T/W = 1,25 (~3983 W, `tests/test_mo_hinh.py`).

Với BrightLoop **BB SP**, công suất giới hạn theo điện áp tuân theo:

$$P_{\max}(V) = \min(1700\text{ W},\; I_{\max} \cdot V)$$

| Điện áp nút `V` | Phía **High current (±90 A)** | Phía **Low current (±60 A)** | Ghi chú |
| ---: | ---: | ---: | :--- |
| **27,0 V** (10S tối đa) | **1700 W** (~63,0 A) | 1620 W (chạm trần 60 A) | — |
| **25,2 V** (10S giữ `V_hold`) | **1700 W** (~67,5 A) | 1512 W (chạm trần 60 A) | — |
| **22,0 V** (bus 6S danh định) | **1700 W** (~77,3 A) | 1320 W (chạm trần 60 A) | — |
| **13,5 V** (50% áp từ 27 V, đã xả 75% E) | 1215 W (chạm trần 90 A) | 810 W (chạm trần 60 A) | Giảm đáng kể khi siêu tụ vơi |
| **10,0 V** (cận dưới BB SP = 1,0 V/cell) | 900 W (chạm trần 90 A) | 600 W (chạm trần 60 A) | Xả 27 → 10 V lấy được `(1 − 10²/27²) = 86,3%` năng lượng danh định |

**Khuyến nghị đấu nối:** nối **phía siêu tụ 10S vào High current side (±90 A)** để tối đa công suất khi siêu tụ sụt áp lúc cuối pha cắt đỉnh (vẫn đạt 1215 W ở 13,5 V thay vì 810 W); bus pin 6S nối vào Low current side (±60 A, trần 1320 W ở 22 V) hoặc hoán đổi nếu ưu tiên trần dòng bus khi pin xả sâu.

*Lưu ý mô hình hiện tại:* `uavsim/supercap.py` chưa cài giới hạn `min(1700 W, I_max · V)` của DC/DC (chỉ giới hạn theo `I_max_cell` của siêu tụ và `V_min`). Đây là hạng mục cần cân nhắc nếu muốn mô phỏng sát phần cứng hơn ở PR riêng.

---

## 4. Ngân sách khối lượng sơ bộ & khoảng trống datasheet

- **Khối lượng thân nguồn + cell (chưa phụ kiện):**
  - **10S1P:** `0,600 kg` (10 × 60 g) + `0,325 kg` (BB SP) = **`0,925 kg`** *(nhẹ hơn 0,195 kg so với mức cũ 1,120 kg dùng `[Vic]` 0,52 kg)*.
  - **10S2P:** `1,200 kg` (20 × 60 g) + `0,325 kg` (BB SP) = **`1,525 kg`** *(nhẹ hơn 0,195 kg so với mức cũ 1,720 kg dùng `[Vic]` 0,52 kg)*.
- **Phần chưa có trong datasheet (⚪ chưa có số đo, cần cộng khi cân thực tế):**
  - Quạt `80×80 mm` (nếu dùng bản FA ở nhiệt độ gần 40 °C).
  - Đầu nối đối tiếp (`mating connectors`) Souriau 8STA và dây dẫn dòng cao 60–90 A.
  - Cầu chì, mạch hạn dòng khởi động / precharge (`Inrush current limitation: Not included`).
  - Khung gá và mạch cân bằng cell siêu tụ.
- **Khoảng trống của datasheet `[BL-BB]`:**
  1. Không có bảng/đường cong hiệu suất theo tải và điện áp (chỉ nêu `Global efficiency > 97%`).
  2. Không tích hợp hạn dòng khởi động (`Not included`).
  3. Bản Forced-Air chỉ định mức nhiệt độ môi trường tối đa **40 °C** (ngưỡng OTP nội bộ 105 °C).
  4. Chưa nêu rõ `325 g` đã bao gồm quạt hay đầu nối đối tiếp kèm theo chưa.
  5. Chưa có báo giá và thời gian giao hàng (lead time).

---

## 5. Đánh giá tác động khối lượng lên hiệu quả siêu tụ (từ kết quả CI có sẵn)

> Máy cục bộ không có Python nên chưa chạy lại `scripts/nc4_cat_ha_canh.py 3` trực tiếp. Bảng dưới trích từ kết quả **đã kiểm chứng CI** trong `ket_qua/nc4_cat_ha_canh_3.txt` (FC già, chừa 35%, ≥ 3,0 V/cell) kèm **nội suy tuyến tính** theo khối lượng DC/DC (nhãn 🟡 tham khảo nhanh, cần chạy lại `Actions → Chạy thí nghiệm` để xác nhận chính xác).

| Cấu hình siêu tụ 10S (`m_dcdc`) | −10 °C | −5 °C | 0 °C | 5 °C | 10 °C | 15 °C |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Không siêu tụ (đối chứng) | 14,1 | 17,2 | 20,9 | 24,9 | 29,7 | 35,1 |
| **10S1P**, DC/DC 0,00 kg (mới) | 16,1 | 19,3 | 23,4 | 27,6 | 32,6 | 38,4 |
| **10S1P**, DC/DC 0,52 kg (mới, `[Vic]`) | 15,3 | 18,4 | 22,0 | 26,1 | 31,1 | 37,0 |
| *10S1P, 0,325 kg (nội suy từ 2 dòng trên)* | *~15,6* | *~18,7* | *~22,5* | *~26,7* | *~31,7* | *~37,5* |
| **10S2P**, DC/DC 0,00 kg (mới) | 17,4 | 21,1 | 25,3 | 30,3 | 35,5 | 41,5 |
| **10S2P**, DC/DC 0,52 kg (mới, `[Vic]`) | 16,1 | 19,9 | 23,8 | 28,4 | 33,4 | 39,5 |
| **10S2P**, DC/DC 0,52 kg (già hết mức) | 15,5 | 18,6 | 22,6 | 27,2 | 32,2 | 37,8 |
| *10S2P, 0,325 kg (mới, nội suy)* | *~16,6* | *~20,4* | *~24,4* | *~29,1* | *~34,2* | *~40,3* |

*(Đơn vị: điện trở pack lớn nhất cho phép `mΩ` ở 25 °C.)*

**Kết luận trung thực cho câu hỏi ở Issue #1:**
- Giảm `m_dcdc` từ `0,52 kg` (`[Vic]`) xuống **`0,325 kg`** (`[BL-BB]`) chỉ cải thiện biên điện trở cho phép khoảng **`+0,3 đến +0,75 mΩ`** (xét chính xác theo tỉ lệ `0,325/0,52 = 0,625`, riêng 10S2P ở 10 °C là `+0,79 mΩ`, tức tối đa `+0,8 mΩ` khi làm tròn 1 chữ số thập phân). *(Lưu ý: phép tính này chỉ nội suy tuyến tính theo `m_dcdc` từ `ket_qua/nc4_cat_ha_canh_3.txt`, chưa chạy lại mô phỏng với `eta_dcdc = 0,97` hay giới hạn công suất `min(1700 W, I_max · V)` vì máy cục bộ chưa có Python.)*
- Khi cộng thêm phụ kiện thực tế (⚪ quạt, dây dòng cao, mạch precharge, khung gá, mạch cân bằng), tổng khối lượng hệ sẽ tiệm cận lại hoặc vượt `0,52 kg`.
- Vì vậy **kết luận chính của `mo_hinh.md` §8.6c và §8.7 KHÔNG đổi**: siêu tụ chỉ giúp được một phần nhỏ khi fuel cell còn khoẻ; ở bài toán vòng đời khi fuel cell đã già, **lắp siêu tụ vẫn bất lợi hơn sấy pin trước bay** do tốn thêm H₂ vì khối lượng và không giúp được pha fuel cell đã già.
