# Dàn ý bài báo (bản nháp 1, 22/12/2026)

**Tên tạm:** Vận hành và thay thế nguồn của UAV cánh bằng dùng fuel cell, pin và siêu tụ khi các nguồn đã lão hoá

**Câu hỏi:** khi fuel cell, pin và siêu tụ đã già tới một mức nào đó, nên bay thế nào, và nên thay linh kiện nào, lúc nào?

## Đóng góp dự kiến

*Đã đối chiếu với bài 27, 28, 29 ([tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D). Chia tần số để fuel cell chạy êm và đưa hao mòn vào hàm chi phí **không** phải đóng góp mới; đã có người làm.*

1. **Mô hình lão hoá của đúng loại linh kiện, gồm cả lúc cất kho,** khớp với số đo công bố: pin LCO dạng túi (dữ liệu CALCE), fuel cell hở catốt (ba nguồn đo), siêu tụ cùng mã.
2. **Quy tắc vận hành theo mức già đo được:** mức pin chừa lại và mức gánh tính bằng công thức từ hai phép đo trước chuyến bay (công suất tối đa của fuel cell, dung lượng pin), có xét sai số cảm biến; chỉ đắt hơn mức tối ưu biết trước tải 4–8%.
3. **Bản đồ quyết định** cho pin già: bay luôn, sấy, dùng siêu tụ, hay thay, theo nhiệt độ.
4. **Lịch thay** theo tiêu chí còn hoàn thành nhiệm vụ, thay cho ngưỡng cố định 10%/20%.

## Cấu trúc

| Mục | Nội dung chính | Bằng chứng |
|---|---|---|
| 1. Mở đầu | UAV nằm kho nhiều hơn bay; các EMS coi lão hoá là chi phí, chưa coi là điều kiện đầu vào | tong_quan mục D |
| 2. Mô hình | Mugin EV-350, fuel cell, pin có nhiệt độ, siêu tụ, gió, TECS | mo_hinh §1–7 |
| 3. Lão hoá và đối chiếu số đo | Pin §6.3; fuel cell §6.1; siêu tụ §5.4 | §8.9, §8.12 |
| 4. Cách vận hành | Bám tải, gánh cố định, FC êm; công thức mức chừa và mức gánh; đo trước bay | §8.16, §8.18–8.20 |
| 5. Kết quả vận hành | Nguồn mới và già, trong gió đo thật và Dryden; độ nhạy; so với quy hoạch động | §8.16–8.20, §8.23 |
| 6. Cất cánh khi pin già | Bản đồ nhiệt độ × mức già; vai trò siêu tụ và sấy pin | §8.17, §8.21 |
| 7. Khi nào thay | Lịch rẻ nhất, độ nhạy theo giá và tốc độ già khi cất | §8.13, §8.15 |
| 8. Bàn luận | Vì sao khác [Wa19]; siêu tụ có đáng không; hạn chế | tong_quan mục D |

## Hình và bảng chính

Vẽ bằng `scripts/ve_hinh.py` từ kết quả đã lưu.

**Hình 1. Ba cách bay khi nguồn đã già:** (a)–(c) công suất fuel cell, (d) SOC của pin. Fuel cell tới 100% ngưỡng, 80% do cất kho; pin mất 15%; gió RAAVEN mạnh. Fuel cell chỉ còn phát tối đa 607 W trong khi hành trình cần khoảng 700 W. Chừa cố định 35% thì cuối chuyến SOC còn 27%, dưới mức cho phép 30%.

![Công suất fuel cell và mức pin theo thời gian của ba cách bay](ket_qua/hinh_1_chuyen_bay_nguon_gia.png)

**Hình 2. Chi phí mỗi chuyến vượt mức tối ưu bao nhiêu phần trăm.** Mức tối ưu là quy hoạch động biết trước toàn bộ tải; gió RAAVEN mạnh.

![Chi phí mỗi chuyến của ba cách bay so với quy hoạch động](ket_qua/hinh_2_so_voi_toi_uu.png)

**Hình 3. Điện áp thấp nhất của pin khi cất cánh** theo nhiệt độ và mức mất dung lượng: (a) không siêu tụ, (b) có siêu tụ. Đường đậm là giới hạn 3,0 V/cell; bên trái đường này phải sấy pin. Mức mất trên 20% ít số đo hơn.

![Mức mất dung lượng tối đa theo nhiệt độ ngoài trời](ket_qua/hinh_3_cat_canh_khi_pin_gia.png)

**Hình 4. Chi phí mỗi năm theo tần suất bay,** gồm thay linh kiện và H₂; 3 stack giá 6.000 USD, lịch thay tốt nhất trong vùng có số đo. Tốc độ già khi cất kho tính theo µV mỗi cell mỗi ngày.

![Chi phí mỗi năm theo tần suất bay và cách bay](ket_qua/hinh_4_chi_phi_moi_nam.png)

**Hình 5. Mô hình lão hoá so với số đo.** (a) Fuel cell, sụt điện áp mỗi cell: 1 = [Vi20], hệ hở catốt chạy 5165 h; 2 = [Pa21], cất kho 2 năm; 3 = [Zh14], cất kho 4,5 năm, vừa lấy ra; 4 = [Zh14] sau phục hồi (so với bộ hệ số 61 µV/ngày); 5–7 = [Yo24], bật/tắt không purge; 8 = [Lu20], quá tải và thiếu khí. Điểm 1, 2, 4 dùng để khớp hệ số nên nằm trên đường chéo là do cách dựng; chỉ điểm 3 là kiểm tra độc lập. Điểm 5–8 cho thấy mô hình đếm giờ không dùng được khi tắt máy không kiểm soát hoặc vận hành sai. (b) Siêu tụ, thời gian tới khi mất 20% điện dung: [Ko10] đo trên BCAP0350 so với luật [Kv15]; hai đường đứt là lệch 2 lần. (c) Pin: pack LiPo 22 Ah của [Tor], không dùng để khớp; đường liền là đúng mô hình dùng trong mô phỏng (điểm gãy đặt ở 10%). Mô hình cao hơn số đo tới khoảng 2,5 điểm % trước chu kỳ 1000 và gãy muộn hơn pack thật khoảng 150 chu kỳ.

![Mô hình lão hoá so với số đo cho fuel cell, siêu tụ và pin](ket_qua/hinh_5_lao_hoa_so_voi_so_do.png)

**Hình 6. (a) Hệ nguồn. (b) Quy trình mỗi chuyến bay.**

![Sơ đồ hệ nguồn và quy trình mỗi chuyến bay](ket_qua/hinh_6_so_do.png)

**Còn cần:** bảng tỉ lệ chuyến đạt theo loại gió (số ở mo_hinh §8.18, §8.20).

## Điều nói được và chưa nói được

| Nói được | Chưa nói được |
|---|---|
| FC êm rẻ hơn bám tải trong mọi trường hợp cả hai đạt nhiệm vụ mà đề tài đã thử | FC êm là tối ưu (còn đắt hơn quy hoạch động 4–8%) |
| Kết luận trên không đổi khi fuel cell già chậm dần | |
| Fuel cell già đáng kể khi cất kho (hai stack độc lập khớp nhau) | Tốc độ già khi vừa bay vừa cất |
| Siêu tụ mở rộng điều kiện cất cánh | Siêu tụ giảm chi phí (kết quả cho thấy không) |
| Thay cùng lúc đắt hơn 1–6% | Thay lệch nhau là lợi ích lớn |

## Việc phải xong trước khi viết

1. ~~Đọc bài 27, 28, 29 rồi chốt tính mới~~: đã xong.
2. ~~Thử FC già chậm dần, vì [Wa19] kết luận ngược~~: đã xong, FC êm vẫn rẻ nhất (mo_hinh §8.22).
3. ~~So với quy hoạch động biết trước tải~~: đã xong (mo_hinh §8.23).
4. ~~Vẽ các hình chính~~: đã có sáu hình.
5. Nếu có thiết bị: đo điện trở và dung lượng một pack LiPo đã dùng, hoặc đường phân cực của một stack hở catốt đã cất lâu.
