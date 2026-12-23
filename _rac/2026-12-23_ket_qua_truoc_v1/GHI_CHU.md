# Kết quả trước v1.0: đã thay thế

- **Ngày:** 23/12/2026
- **Đã làm gì:** mười bảy script và mọi kết quả của v0.4–v0.18 (mục 8.6–8.23 cũ của `mo_hinh.md`), giữ nguyên ở đây.
- **Vì sao bỏ:** đợt rà soát ngày 22–23/12 tìm ra các lỗi sau trong lõi mô phỏng. Mỗi lỗi được một người kiểm khác thử bác bỏ và tôi tự kiểm lại với code, với bài gốc.

| Lỗi | Hậu quả |
|---|---|
| Bộ lọc của "FC êm" cắt đầu vào ở 873 W | Trong gió, FC phát thiếu 30–160 W, pin cạn nhanh hơn kế hoạch. Mức chừa pin 45–65% chủ yếu do lỗi này, không phải do gió |
| Số 96 µV/ngày của [Pa21] đo ở gần tải tối đa nhưng dùng cho tải trung bình | Fuel cell bị tính già quá nhanh. So cùng mức tải, hai stack cho 61–66 µV/ngày |
| "Ngưỡng 10% điện áp" đo ở tải trung bình, không phải ở dòng định mức như định nghĩa | Tuổi thọ fuel cell ở mục 8.13 cũ gọi sai tên |
| Chuyển điện tích của pin tính tỉ lệ thuận với dòng, dùng điện trở đo ở dòng gần 0 | Sụt áp khi lạnh bị phóng đại nhiều lần. Kết luận "pin mới cũng không cất cánh được ở 5 °C" sai |
| Đường OCV của LiPo thường (4,10 V) dùng cho pin LiHV (4,35 V) | Điện áp cất cánh thấp hơn thật khoảng 0,2 V/cell |
| Lần sạc lại dưới đất không được tính vào số chu kỳ | Hao mòn do sạc xả thiếu gần một nửa |
| Hạ cánh ở 0,6 trọng lượng trong 20 s (chép từ Q25) | Không phải động tác bay được. Pha hạ cánh, lúc pin gần cạn, mới là chỗ điện áp thấp nhất |
| Stack già chạy hết sức bị tính là "tải trung bình" | Bám tải với nguồn già trông rẻ hơn thật |
| Luật thay "pin trước", không nhìn xa; ngưỡng tìm được là mép lưới quét | Lịch thay không phải lịch tối ưu |
| 48 chuyến "ngẫu nhiên" chỉ dùng 4 chuỗi gió | Tỉ lệ đạt không nói được gì về gió |
| Thiếu cách so sánh chuẩn (FC công suất không đổi, ECMS) | Cách tốt nhất và đơn giản nhất đã không được thử |

- **Chạy lại bản cũ:** dùng thẻ `v0.18` của repo. Các script ở đây không chạy được với `uavsim` hiện tại.
- **Bài học:** đổi lõi thì phải chạy lại mọi kết quả; luôn so với cách đơn giản nhất trước khi khen cách của mình.
