# Tổng hợp thông số DC/DC hai chiều (1–2 kW) cho Bus UAV 6S & Siêu tụ BCAP0350 10S

> **Mục đích:** Cung cấp cơ sở định lượng cho `eta_dcdc` và `m_dcdc` trong `uavsim/params.py` (thay thế tạm nguồn `[Vic]` bộ một chiều 1400 W).

## 1. Yêu cầu điện áp & công suất trên UAV

* **Phía Bus UAV (LiPo/Li-ion 6S):** \~18,0 V (xả sâu) – 22,2 V (danh định) – 25,2 V (đầy).
* **Phía Siêu tụ (Maxwell BCAP0350 10S):** \~13,5 V (xả 50% năng lượng hữu ích) – 27,0 V (đầy).
* **Dải công suất đỉnh yêu cầu:** \~1,0 – 2,0 kW (cắt đỉnh khi cất cánh \~4,2 kW, treo 2,85 kW).
* **Kiến trúc bắt buộc:** **Bidirectional Buck-Boost** (non-isolated) vì dải áp bus (18–25,2 V) và siêu tụ (13,5–27 V) chồng lấn nhau.

## 2. Phương án tham khảo thực tế (Thị trường UAV / Công nghiệp nhẹ)

Hiện tại rất ít module thương mại đóng gói sẵn (COTS) non-isolated bidirectional đúng cặp áp 24 V ↔ 27 V công suất 1–2 kW ở khối lượng bay (< 500 g). Ba hướng tham khảo thực tế để chốt biên trên/dưới cho `params.py`:

| Phương án | Cấu trúc / Điện áp | Công suất | Hiệu suất đỉnh (`eta_dcdc`) | Khối lượng (`m_dcdc`) | Ghi chú áp dụng |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A. Thiết kế PCB riêng (TI LM5170-Q1 4-pha tham khảo)** | Non-isolated Bidirectional Buck-Boost (12–48 V) | 1,2 – 2,0 kW | **0,95 – 0,98** (thường 0,96 ở tải danh định) | **0,25 – 0,45 kg** (PCB + cuộn cảm + tản nhiệt nhôm nhẹ) | Tối ưu nhất cho UAV; phù hợp biên thực tế nếu tự làm mạch. |
| **B. Module công nghiệp nhẹ (kiểu Vicor / TDK-Lambda / Mean Well)** | Isolated / Non-isolated Bidirectional 24–28 V | 1,0 – 1,5 kW | **0,92 – 0,96** | **0,60 – 1,20 kg** (vỏ kín, chưa kể lọc ngoài) | Quá nặng cho MTOW 22 kg nếu gắn thêm cùng pack siêu tụ. |
| **C. Ghép song song 2 module Buck-Boost 600–1000 W (off-the-shelf)** | Bidirectional 12–30 V | 1,2 – 2,0 kW | **0,90 – 0,94** | **0,40 – 0,75 kg** | Dễ mua thử nghiệm nhưng hiệu suất trung bình thấp hơn thiết kế đồng bộ. |

## 3. Đề xuất biên tham số cập nhật vào `uavsim/params.py`

* **`eta_dcdc`:** `0.94` (mặc định thực tế khi tính cả tổn hao dẫn/chuyển mạch ở tải thay đổi; biên nhạy `0.90 – 0.97`).
* **`m_dcdc`:** `0.40 kg` (mặc định đại diện cho bản mạch tối ưu UAV \~1,5 kW; biên nhạy `0.25 – 0.80 kg`).
* **Lưu ý:** Cần ghi rõ trong comment `params.py` rằng đây là **giá trị ước lượng kỹ thuật từ kiến trúc tham khảo (chưa có datasheet module thương mại hai chiều bay đúng dải 22 V ↔ 27 V)**. Khi có datasheet hãng cụ thể (hoặc cân mạch thực tế), chỉ cần thay đúng 2 số này.
