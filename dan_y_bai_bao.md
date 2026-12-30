# Dàn ý bài báo (bản 6, 30/12/2026, theo mô hình v1.3)

**Tên tạm:** Vận hành và thay thế nguồn của UAV cánh bằng dùng fuel cell và pin khi các nguồn đã lão hoá

**Câu hỏi:** khi fuel cell và pin đã già tới một mức nào đó, nên bay thế nào, đo gì trước chuyến, và nên thay linh kiện nào, lúc nào? Lắp thêm siêu tụ có giúp không? Nên cất kho ở nhiệt độ nào?

Trả lời ngắn: xem mục "Kết quả chính" ở [README.md](README.md). Số liệu và phép thử: [mo_hinh.md](mo_hinh.md) §8.

## Đóng góp dự kiến

*Không phải đóng góp mới:* cho fuel cell chạy đều [3, 2021; 54, 2016]; trải phần pin tới cuối chuyến [30, 2024]; tối ưu tốc độ khi nguồn còn mới [36, 2024]; cho bộ điều khiển biết mức già [29, 2026; 56, 2021]; đo lại pin trước khi bay [55, 2018]; đánh giá pin theo điện trở [59, 2026]; thời gian dùng theo chi phí nhỏ nhất với xe buýt [7, 2015].

1. **Quy tắc cho bay và chừa pin** từ ba số đo trước chuyến và nhiệt độ, thử với pin và máy bay "thật" khác mô hình của quy tắc.
2. **Điện trở pin lớn nhất** còn cất, hạ cánh thẳng đứng được theo nhiệt độ; khi nào sấy pin hay siêu tụ có ích.
3. **Giới hạn 24 V của fuel cell biến tốc độ bay thành điều kiện của nhiệm vụ** khi nguồn đã già.
4. **Lịch thay fuel cell và pin** theo sức bay còn lại, có phần già khi cất kho, và **nhiệt độ nên cất cả cụm**.

## Cấu trúc

| Mục | Nội dung | Bằng chứng (mo_hinh) |
|---|---|---|
| 1. Mở đầu | Phần lớn bài về UAV coi nguồn còn mới; bảng so năm tiêu chí và bảng nội dung, chỉ các bài về UAV | [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) |
| 2. Mô hình | Máy bay, linh kiện, công suất, fuel cell, pin, siêu tụ | §1–5, §7 |
| 3. Lão hoá | Fuel cell, pin, siêu tụ, đối chiếu số đo | §6, §5.4 |
| 4. Cách vận hành | Ba phép đo, quy tắc cho bay, chia tải, lịch thay | §5.5 |
| 5. Già theo thời gian | Bảng theo tháng | §8.7 |
| 6. Bay thế nào | Tốc độ, chia tải, giá trị của phép đo, chừa thêm | §8.4, §8.5, §8.8, §8.9 |
| 7. Pin già khi cất, hạ cánh | Điện trở cho phép, sấy, siêu tụ | §8.6 |
| 8. Khi nào thay, cất kho | Lịch thay, ngưỡng thông dụng, nhiệt độ cất | §8.7, §8.12 |
| 9. Bàn luận | Độ chắc, so với bài trước, hạn chế, gợi ý vận hành | §8.10, §9 |

## Hình

Vẽ bằng `scripts/ve_hinh.py` từ kết quả đã lưu; điện trở trong hình ghi theo pack 6S 32 Ah.

![Sơ đồ hệ nguồn và quy trình mỗi chuyến bay](ket_qua/hinh_1_so_do.png)

![Công suất fuel cell và mức pin theo thời gian của ba cách bay, nguồn đã già](ket_qua/hinh_2_chuyen_bay_nguon_gia.png)

![Chi phí mỗi chuyến của các cách bay so với mốc tối ưu](ket_qua/hinh_3_so_voi_toi_uu.png)

![Chi phí và hành trình dài nhất theo tốc độ bay](ket_qua/hinh_4_toc_do_bay.png)

![Tỉ lệ chuyến đạt theo cách đo mức già](ket_qua/hinh_5_can_do_gi.png)

![Điện trở pack lớn nhất còn được cho bay theo nhiệt độ](ket_qua/hinh_6_ha_canh_khi_pin_gia.png)

![Chi phí mỗi năm theo cách thay linh kiện và độ nhạy](ket_qua/hinh_7_thay_linh_kien.png)

![Mô hình so với số đo cho fuel cell, pin và siêu tụ](ket_qua/hinh_8_mo_hinh_so_voi_so_do.png)

## Điều nói được và chưa nói được

| Nói được | Chưa nói được |
|---|---|
| Với fuel cell chạy đều, 19 m/s rẻ hơn 21 m/s ở 94–100% số bộ hệ số | Đúng với bám tải (nguồn già vừa thì ngược lại); nhiệm vụ tính theo quãng đường khi ngược gió |
| Chạy đều rẻ hơn bám tải ở trên 98% số bộ khi nguồn mới và già vừa | Khi đã già thì chỉ ở 24/34 bộ; không được viết "luôn rẻ hơn" |
| Nguồn già không bay nổi 2 giờ ở 21 m/s nếu giữ từ 24 V | Cụm đã già tuyệt đối không bay được ở 21 m/s: xuống 22 V thì được 2,37 giờ |
| Phải đo điện trở pin; không suy được từ dung lượng | Pin dùng được mấy năm: tuỳ điện trở lúc mới và tốc độ tăng của nó |
| Sấy pin rẻ hơn siêu tụ ở mọi nhiệt độ đã thử | Siêu tụ vô ích: ở 0 °C trở xuống nó vẫn rẻ hơn không làm gì |
| Ngưỡng "sụt 10% điện áp" thay fuel cell quá sớm | Dùng tới 420 W là an toàn tuyệt đối (chưa có số liệu hỏng đột ngột) |
| Cất mát rẻ hơn cất nóng | Rẻ hơn bao nhiêu: tuỳ fuel cell già nhanh thêm bao nhiêu khi nóng, chưa có số đo |
| Nguồn già bay chạy đều, hỏng một cụm từ phút 60 thì không về được | Xác suất hỏng một cụm |

## Việc nên làm nếu có điều kiện

1. Đo điện trở pack lúc mới và khi đã dùng (ưu tiên nhất); xem điện áp và dòng lúc cất, hạ cánh trong log bay.
2. Đo fuel cell cất kho dài ngày ở vài nhiệt độ.
3. Báo giá fuel cell rời và H₂.
