# Ý tưởng chờ thử

Ai có ý tưởng thì thêm một mục: ý tưởng là gì, vì sao đáng thử (kèm nguồn), thử bằng cách nào. Thử xong thì ghi kết quả vào cột trạng thái; ý sai chuyển vào `_rac/` (xem [HUONG_DAN.md](HUONG_DAN.md) mục 6–7).

| # | Ý tưởng | Vì sao đáng thử | Cách thử | Trạng thái |
|---|---|---|---|---|
| 1 | EMS đổi cách chia tải theo sức khoẻ của từng nguồn (bạn Quốc Anh, PR #2) | Đúng câu hỏi chính của đề tài | So với bám tải ở các mức lão hoá của `bay_thu_lao_hoa.py` | Test hiện tại chưa đạt: dòng đỉnh pin 5,16C, cao hơn EMS đối chứng 4,75C |
| 2 | Ước lượng sức khoẻ nguồn khi đang bay từ điện áp và dòng (bạn Quốc Anh, PR #2) | Máy bay thật không biết trước mức lão hoá | So giá trị ước lượng với giá trị đặt trong mô phỏng | Chưa thử |
| 3 | Tắt bớt một trong ba stack khi tải thấp | Becker 2024: giữ các stack còn lại trên dòng tối thiểu để tránh OCV. Ngược lại, thêm lần bật/tắt thì hại cathode (Knights 2011) | Quét số lần tắt. Lưu ý hành trình cần khoảng 246 W mỗi stack (§8.8), nên chỉ có thể tắt ở pha tải thấp | Chưa thử |
| 4 | Hạ điện áp giữ siêu tụ khi hành trình và khi cất kho | [Kv15]: giảm 89 mV thì tuổi thọ lưu kho khoảng gấp đôi | Quét điện áp giữ, tính tuổi thọ và năng lượng còn để cắt đỉnh khi hạ cánh | Chưa thử (siêu tụ đã cài) |
| 5 | Dùng siêu tụ cắt đỉnh khi pin đã già | §8.8: pin có điện trở gấp đôi sụt còn 2,60 V/cell lúc cất cánh ở 15 °C | So điện áp pin thấp nhất khi có và không có siêu tụ, 1P/2P/3P, tính cả khối lượng thêm | Đã thử (mo_hinh §8.11): 2P giữ 4C nâng 2,59 lên 3,17 V/cell. Còn phụ thuộc khối lượng DC/DC |
| 6 | Mỗi linh kiện một ngưỡng thay riêng | Ba linh kiện già với tốc độ khác nhau; [Kv15] đã làm chi phí vòng đời có số lần thay cho siêu tụ | Quét ngưỡng thay, tính chi phí mỗi giờ bay với điều kiện vẫn hoàn thành nhiệm vụ | Chờ mô hình lão hoá pin và FC đúng loại (§8.9) |
| 7 | Đổi giới hạn dòng pin của siêu tụ theo mức lão hoá, và để dành siêu tụ cho pha cất cánh | §8.11: giới hạn 3C cố định làm siêu tụ cạn trước đỉnh tải, dòng đỉnh pin còn cao hơn khi không có siêu tụ | Với mỗi mức lão hoá, tìm giới hạn thấp nhất mà siêu tụ không cạn; thử luật không dùng siêu tụ ở pha khởi động | Chưa thử |
| 8 | Cất pin ở khoảng nửa dung lượng, chỗ mát; sạc đầy ngay trước khi bay | §8.12: với chuyến 2 h pin già gần như hoàn toàn do cất giữ | Đưa lịch bay và cách cất vào bài toán chi phí thay linh kiện | Đã có số ước lượng, chưa ghép chi phí |
| 9 | Khi FC già, chuyển từ bám tải sang để pin gánh đỉnh ("lai một phần") | [HNEI09]: trên stack UAV đã suy giảm, cách này vẫn hoàn thành nhiệm vụ trong khi bám tải thì không | EMS có trần công suất FC theo mức lão hoá, so với bám tải ở các mức FC của §8.8 | Chưa thử |
| 10 | Thay pin theo điện áp lúc cất cánh thay vì theo 20% dung lượng | §8.12: điện trở tăng 60–70% trước khi mất đủ 20% dung lượng | Với mỗi mức lão hoá, tính điện áp thấp nhất lúc cất cánh, tìm mức pin không còn cất cánh được | Chưa thử |
| 11 | Quy trình tắt FC có kiểm soát sau mỗi chuyến (dùng pin hoặc siêu tụ hút hết điện áp dư) | §8.13: tắt không kiểm soát làm FC già nhanh gấp khoảng 2–3 lần; [Yo24], [9] §3.3.1 | Tính năng lượng cần hút, xem siêu tụ có làm được không, so tuổi thọ FC | Chưa thử |
| 12 | Hạn chế giờ chạy FC khi trời nóng, hoặc bay cao hơn để có không khí mát | [Vi20]: ở 30 °C già nhanh gấp 1,75 lần ở 20 °C, dưới 15 °C còn hồi lại | Quét độ cao hành trình và nhiệt độ ngày, cân với H₂ tốn thêm khi leo | Chưa thử |
