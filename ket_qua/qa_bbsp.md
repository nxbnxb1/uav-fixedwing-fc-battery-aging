# EV-350 • Khi nào nên thử siêu tụ?

[Thiết kế và nguồn](../docs/kiem_tra_bbsp.md) · [Bảng kiểm kê](../docs/ke_hoach_phan_quoc_anh.md) · [CSV, PNG 300 dpi và SVG](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/52767853975/artifacts/18247578077)

**Kết luận cho mô hình v1.2.** Ưu tiên kiểm chứng thêm luật theo pha khi vừa thay FC và pin còn già. Không đề nghị lắp thường trực. Các trường hợp mang thêm khối lượng vượt mốc tải 22 kg của mô hình. Phải cân lại máy bay trước khi xét lắp.

## Kết quả chung theo chuyến
Trung vị trên 339 ca cả bốn phương án cùng đạt. Cột đạt tính trên mọi ca.
|Phương án|Đạt|H₂ (g)|USD|SOC min (%)|V/cell|Đỉnh (C)|FC (µV/cell)|Pin thô (%)|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|HS|371/480|56,94|2,982|32,50|3,241|5,147|11,50|0,0022741|
|HS + tụ cũ|352/480|63,90|3,208|32,16|3,253|4,000|11,83|0,0023906|
|BB SP 4C|355/480|63,05|3,171|32,17|3,251|4,000|11,71|0,0023747|
|BB SP theo pha|381/480|63,05|3,167|32,84|3,348|3,777|11,81|0,0022712|

HS dùng dự trữ thích nghi của main. Tụ cũ là cùng cell nhưng dùng thông số DC/DC tham khảo. Pha đổi cả lệnh FC khi cất, hạ cánh và dòng pin cho từng pha. USD tính mỗi chuyến như NC1. Pin thô là phần suy giảm dung lượng do chu kỳ trước điểm gãy. Ngưỡng đạt là SOC bắt đầu hạ ≥ 30%, điện áp ≥ 3 V/cell, đủ công suất và không vi phạm cổng. SOC nhỏ nhất có thể thấp hơn SOC bắt đầu hạ.

## Điều kiện làm đổi kết luận

- Khi FC mới, pin mất 15%, tụ cuối đời, luật theo pha đạt 99/120, HS đạt 84/120. Khi cả ba già, kết quả đảo chiều, 42/120 so với 51/120. Khi mới, cả bốn đạt 120/120. Ở mức già vừa, theo pha đạt 120/120, HS đạt 116/120.
- So theo pha với HS trên 480 cặp, tỉ lệ đạt tăng 2,08 điểm phần trăm. Khoảng bootstrap 95% của hiệu trung bình từ 0,63 tới 3,54 điểm. Kiểm định dấu trên sáu cụm cho p = 0,21875. Hai phép dùng đại lượng khác nhau. Chưa đủ bằng chứng để kết luận hơn HS nói chung.
- Trên 358 cặp hai bên cùng đạt, chênh lệch dòng đỉnh có trung vị −1,325 C, khoảng 25–75% từ −1,500 tới −1,213 C, khoảng 5–95% từ −1,760 tới −1,134 C. Trung bình −1,384 C, khoảng tin cậy 95% từ −1,385 tới −1,383 C. Trung vị thay đổi điện áp đáy +0,073 V/cell, H₂ +5,39 g, chi phí +0,213 USD. Các kiểm định dấu cho bốn biến có p = 0,03125 trước chỉnh đa kiểm định.
- So với BB SP cố định ngay trên cùng phần cứng, theo pha tăng 5,42 điểm phần trăm số chuyến đạt, khoảng 95% từ 4,58 tới 6,46 điểm, p = 0,03125. So BB SP cố định với bộ tham khảo, trung vị chi phí giảm 0,0295 USD nhưng trung vị điện áp đáy giảm 0,00077 V/cell. Đổi bộ không đảm bảo nâng điện áp.
- Tại 15 và −5 °C, HS đạt 176/240. Chỉ mang thêm 1,525 kg đạt 163/240. Cũng khối lượng đó, cho tụ hoạt động ở 4C đạt 179/240. Bù hết tải lắp đạt 195/240. Thêm 0,9 kg theo vỏ quy đổi còn 164/240. Giữ nguyên khối lượng và đổi riêng tụ mới sang cuối đời làm số đạt giảm từ 180 còn 179/240. Không suy rằng lão hoá tụ là nguyên nhân duy nhất.
- Cấu hình BB SP cố định và theo pha có cùng trung vị trần năng lượng lý tưởng 3,762 Wh. Năng lượng xả lúc hạ lần lượt 0,220 và 2,673 Wh, tính trên tất cả ca chính. Không ghi nhận vi phạm cổng trong ma trận này. Chưa kiểm tra dòng khởi động, nhiệt của bộ đổi điện và bảo vệ trên bàn thử.
- Ở −5 °C, khi hạ lại, theo pha đạt 44/120, BB SP 4C đạt 55/120, HS đạt 42/120. Hỏng một stack ở phút 60, cả ba chỉ đạt 18/120 theo chuẩn thường. Theo chuẩn khẩn cấp NC6, lần lượt 25, 28 và 30/120. Điện trở ban đầu 20 mΩ quy đổi làm theo pha và HS cùng còn 30/120. Lọc 17,4 hoặc 150 m cho theo pha 73 hoặc 72/120, HS 56/120 ở cả hai. Không suy kết quả này sang treo trong gió.
- Cờ cho bay của dieu_khien riêng lẻ không phải toàn bộ phép sàng lọc NC3. Trong lưới chính cờ này bật cả 480 ca mỗi phương án. Riêng theo pha vẫn trượt 99 ca. Nếu nâng ngưỡng lên 3,35 V/cell, theo pha còn 168/480, HS còn 96/480.

[Giả thuyết thất bại và log](../_rac/2026-12-30_quoc_anh/GHI_CHU.md). Các ca trên là so sánh nhiệm vụ, không đánh giá khả năng bám quỹ đạo khi thiếu công suất. Không khẳng định an toàn bay.

## Truy vết

GitHub Actions [ma trận 20 nhóm](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/52762235405), [theo dõi và lịch thay](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/52763997966), [vỏ](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/52764260632), [tổng hợp](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/52767853975). Trong gói kết quả, xem bao_cao/cung_dat.csv, theo_nhom.csv, phan_vi_ghep_cap.csv, doi_chieu_bo_sung.csv và ti_le_dat.svg. Hạt lặp lại theo cụm, không diễn giải 480 ca là 480 quan sát thực địa độc lập.
