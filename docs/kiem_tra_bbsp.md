# Siêu tụ có giúp EV-350 khi các nguồn già khác nhau?

[Kiểm kê](ke_hoach_phan_quoc_anh.md) • [Mô hình §5, §8, §9](../mo_hinh.md) • [Danh mục nguồn](../tai_lieu_tham_khao.md)

**Giới hạn diễn giải.** Đây là kiểm tra năng lượng trên tải tham chiếu. MTOW 22 kg [38, §2.3] là giới hạn cất cánh. Mô hình dùng đúng 22 kg để hiệu chỉnh lực và công suất trước khi lắp thêm. Khi cộng siêu tụ, các ca nặng hơn 22 kg chỉ trả lời câu hỏi về tổn thất do tải. Muốn lắp thật cần cân tàu, gá, dây và bảo vệ, kiểm tra trọng tâm và bớt tải khác tương ứng. Không lấy khối lượng của kiến trúc bốn bộ 48 V cộng vào đây.

## 1. Thiết bị và nguồn số liệu

| Nhãn | Đại lượng | Căn cứ và cách dùng |
|---|---|---|
| 🟢 Có nguồn | BrightLoop Converters BB SP V26.02, một bộ ở nhánh tụ | [42, tr. 1–3](https://brightloop.fr/wp-content/uploads/2026/02/BrightLoop_ABB_BB-SP_datasheet_V26.02.pdf). Hai chiều, tăng và hạ áp, 1.700 W, 325 g, CAN, IP67. Hai cổng 10–62 V. A phía tụ ±90 A, B phía bus ±60 A. Không tích hợp hạn dòng xung lúc nối. |
| 🟢 Có nguồn | Nhiệt và cơ khí | [42, tr. 1–2] bản gió cưỡng bức 137,40 × 104 × 26,2 mm, −20 đến 40 °C. Bản chất lỏng 137,42 × 103 × 26,3 mm, −20 đến 80 °C. Bảo vệ trong máy ở 105 °C. |
| 🟡 Suy ra | η = 0,97 hai chiều | [42, tr. 1] ghi trên 97%, [trang hãng](https://brightloop.fr/products/lv-lv-dc-dc-converters/bb-sp/) ghi 97%, không cách ly. Lấy 0,97 cố định. Chưa có bản đồ theo tải và nhiệt. Hãng còn niêm yết và có mã đặt hàng, chưa xác nhận tồn kho hay lịch sản xuất. |
| 🟢 Có nguồn | Cell và pin | BCAP0350 350 F, 2,7 V, 60 g, ESR 3,2 mΩ theo [DS] của §5.4. Giữ mã mô hình của main. [43] P270 S18 và E270 T11 trong tài liệu cũ là hai hậu tố khác nhau. Tattu 6S 32 Ah [47] là cấu hình tính. |
| 🟡 Suy ra | Bus 12S tương đương | NC14, [39, Bảng 6.5], [46–48]. Điện áp bus bằng hai lần điện áp 6S khi cùng cell, năng lượng và điện trở quy đổi. Kiểm tra cổng ở điện áp này. Không kết luận 6S nối thẳng được vào động cơ 10–12S. Không đổi pin trong mã gốc. |
| 🟡 Suy ra | Phần tăng tối thiểu trong phép thử | 10S2P có 20 cell. 20 × 0,060 + 0,325 = 1,525 kg, chưa gồm gá. Muốn không vượt 22 kg thì trước khi lắp, khối lượng còn lại không quá 20,475 kg. |
| 🔵 Siêu tham số | Phần ngoài cell 0–1 kg | Miền §5.4 và sc.m_dcdc của main. Thử 0 (bỏ qua khối lượng phụ), 0,325 [42], 0,52 [Vic] và 1 kg (mốc khảo sát cũ). Mọi mức dùng cùng đặc tính điện BB SP. Hai đầu là đối chứng độ nhạy, không phải cân thực tế. |
| 🟡 Suy ra | Mức tải bổ sung theo cụm công nghiệp | [Maxwell 3003212.2](https://maxwell.com/wp-content/uploads/2021/08/3003212.2_Datasheet_BMOD0058-E016-C02.pdf), tr. 3–5. Vỏ, bảng và cân bằng quy đổi bằng 20 × (0,63/6 − 0,060) = 0,900 kg. Tổng tăng 2,425 kg. Chỉ dùng cho độ nhạy. |

**Ghi chú đọc bổ sung cho danh mục của nhóm.** Số tiếp theo ở f074c75 là 53. Đề xuất [53] Maxwell Technologies (2019), *16V 58F Module*, BMOD0058 E016 C02, 3003212.2, 7 trang. Trang 1 và 3 ghi mã và khối lượng điển hình, trang 4–5 mô tả sáu cell 350 F nối tiếp trên mạch, cân bằng thụ động, vỏ nhựa. Mạch hướng tới ứng dụng ít chu kỳ. Không dùng đặc tính điện của module này cho tụ 10S2P. Tỉ lệ theo số cell có thể sai vì vỏ và đầu nối dùng chung. Giữ ghi chú ở tệp riêng để tránh đổi số nguồn của nhóm.

**Điện.** Với U là điện áp trên điện dung và R là ESR cả cụm, công suất cực khi xả bằng (U − IR)I. Mỗi bước 0,1 s chặn dòng theo điện áp cực tối thiểu 12,6 V, 90 A và trần công suất ở cả hai phía. Khi nạp, điện áp cực tăng theo trị tuyệt đối của dòng. Sau mô phỏng kiểm tra điện áp và dòng phía bus ở bước 1 s. Ca vượt cổng bị loại. Trần năng lượng lý tưởng tại bus là ηC(U² − Umin²)/7200 Wh. Mô hình tính tổn hao ESR riêng. Không coi 1.700 W là công suất luôn có khi tụ gần cạn.

## 2. Thiết kế so sánh

- **HS** là công suất FC giữ đều từng đoạn, tự chọn dự trữ theo Q, R và công suất FC, chỉnh lại như scripts/chung.py. Không tụ. **Cu** giữ HS và siêu tụ mặc định của main, 4C, 0,52 kg, 95%. Trong mã SupercapBank không có chặn 1.400 W riêng dù §9 nhắc 1.400 W của thiết bị tham khảo.
- **BB** giữ luật 4C và thay mô hình bộ đổi điện nhánh tụ. **Pha** dùng BB SP, lệnh FC tối đa ở pha thẳng đứng, chọn hai dòng trước chuyến. Tìm ngưỡng nhỏ nhất trong 1,5–7C (🔵 miền NC4, sai số tới 0,0625C) để phần tải vượt ngưỡng nằm trong trần công suất và năng lượng tụ. Dùng điện trở theo tuổi pin, nhiệt độ ngoài trời, mức chừa HS và điện dung theo tuổi tụ. Đây là thay đổi cả lệnh FC lẫn giới hạn dòng. Không gán toàn bộ chênh lệch cho một biến.
- **Tai** chỉ thêm 1,525 kg vào HS. **Bu** giữ BB và bù hết khối lượng lắp. **Tumo/Tugia** thay tuổi tụ ở cùng tuổi FC và pin. Tách năng lượng khỏi tải trọng ở 15 và −5 °C.
- 🔵 Lưới NC1, NC5 và §7. Hành trình 2 giờ ở 100 m, 19 m/s, khí trời 15, 5, 0, −5 °C. Hạt 3, 4, 8, 11, 17, 23 cho từng thư viện RAAVEN, BLUECAT5 và Dryden 15, 30, 45 kt. Đoạn đo ghép lại theo thuật toán của main. Hạt là đơn vị lặp, không phải số chuyến đo độc lập. Gió tác dụng ở hành trình. Không giả lập gió khi treo vì thiếu dữ liệu công suất treo theo gió.
- 🟡 Ba bộ tuổi theo chung.TT và trường hợp FC mới, pin mất 15%. SoA tụ bằng 0, 0,5, 1, 1 tương ứng, nội suy giữa hai mốc của [Kv15]. Ở −5 °C xét riêng hạ lại, mất một stack phút 60 (NC6), Hall chưa chỉnh 0 và shunt (NC3), R ban đầu 20 mΩ quy đổi (NC14), lọc bước sóng 17,4 và 150 m (NC9, 150 m chỉ là kịch bản). Mỗi phép thay một điều kiện.
- **Đạt** theo dat_nhiem_vu, thêm điều kiện không xả pin đã cạn và không vi phạm cổng. **Cho** là cờ trả về của dieu_khien, chưa đủ cấp phép bay. So thêm ngưỡng 3,35 V/cell [48]. Hỏng stack báo riêng tiêu chí khẩn cấp NC6. Không dùng chuyến hỏng để kết luận tiết kiệm.
- USD/chuyến theo chi_phi_chuyen + quy_soc của NC1, gồm H₂, hao mòn FC và pin, điện sạc và bù thiếu dự trữ 35%. Pin là phần trăm mất dung lượng thô do chu kỳ theo pin_gia, FC là µV/cell do vận hành. Chưa tính giá BB SP, tụ, công lắp hoặc thay. Các giá tham chiếu theo §8.3, không phải báo giá.

## 3. Vận hành dài hạn

**Theo dõi FC (ý 2).** Dùng Q ước lượng từ chuyến trước như NC3. Chỉ cập nhật mức chừa một lần khi lệnh đã giới hạn tốc độ vẫn vượt công suất thực hiện hai bước liên tiếp cùng pha. Dùng phản hồi công suất, không cấp giá trị cực đại thật cho luật. So cùng sai số tương đối với trước chuyến và sai số đo lại độc lập. Đây là hai biên tương quan, giả thiết đọc được cờ giới hạn chính xác. Không nhận dạng Q tức thời từ điện áp có tải. Tắt khi gần cạn H₂ đã có trong sim.py, năng lượng xả dư khi tắt chưa có số đo.

**Lắp khi cần (ý 40).** Một chuyến/ngày, 60 tháng, theo NC12. So HS với luật thử mang tụ khi HS không đạt, pin mất từ 10% đến dưới 18% và SoA dưới 1. Tính cả tuổi tụ khi để kho. Cùng một chuỗi gió đại diện được lặp lại ở từng tháng của một cặp. Kiểm tra điều kiện trong cả chuyến dự kiến và chuyến gió đã biết, nên chỉ dùng sàng lọc ngoại tuyến. Khi cần thay, thử pin mới, rồi FC hoặc cả hai theo NC12. So tổng chi H₂, điện sạc và phần thay FC, pin trên cùng 60 tháng. Chưa chiết khấu, chưa tính tiền tụ, DC/DC, nhân công và giá trị còn lại. Đây là mức lợi tối đa trước các khoản đó, chưa phải lịch tối ưu.

## 4. Tái lập

Chạy trên GitHub Actions theo thứ tự [ma trận](../.github/workflows/qa_bbsp.yml), [theo dõi và lịch](../.github/workflows/qa_bo_sung.yml), [vỏ](../.github/workflows/qa_vo.yml), sau đó [tổng hợp](../.github/workflows/qa_tong_hop.yml) với ba ID tương ứng. Các workflow có workflow_dispatch khi đã có trên nhánh mặc định. Trên nhánh nháp, push theo đường dẫn kích hoạt công việc tương ứng. Kiểm thử chuẩn tự chạy khi đẩy. Không đổi uavsim.

Mỗi hàng ghép bằng tuổi, nhiệt độ, môi trường, hạt và phép thử. Lấy phương án trừ mốc. Báo các phân vị 5/25/50/75/95% của hiệu. Khoảng tin cậy 95% của **trung bình hiệu** bằng bootstrap 10.000 lần nguyên cụm hạt, hạt tổng hợp 30122026. Kiểm định dấu hai phía trên tổng hiệu từng cụm, bỏ cụm bằng 0. Chỉ sáu cụm, nhiều phép so thăm dò chưa hiệu chỉnh đa kiểm định. Không suy rộng thành xác suất an toàn bay. Bảng chính dùng giao các chuyến cùng đạt của bốn phương án. Các dòng xác suất đạt dùng tất cả ca.
