# Dàn ý bài báo (bản nháp 3, 23/12/2026, theo mô hình v1.1)

**Tên tạm:** Vận hành và thay thế nguồn của UAV cánh bằng dùng fuel cell và pin khi các nguồn đã lão hoá

**Câu hỏi:** khi fuel cell và pin đã già tới một mức nào đó, nên bay thế nào, và nên thay linh kiện nào, lúc nào? Lắp thêm siêu tụ có giúp không?

## Trả lời ngắn

1. **Bay thế nào khi đã già:** cho fuel cell giữ một mức công suất không đổi suốt chuyến, kể cả lúc cất và hạ cánh, chỉnh lại mỗi 30 phút (lần cuối khi còn 10 phút); để pin gánh phần còn lại và cạn đều tới 35% lúc bắt đầu hạ cánh. Khi điện áp dự kiến lúc cất hoặc hạ cánh sát ngưỡng thì cho fuel cell phát hết sức ở các pha đó. Bay chậm lại có lợi ở mọi mức già và càng già càng lợi: nguồn già bay ở 19 m/s đi được khoảng 2,9 giờ, ngang nguồn mới bay ở 21 m/s.
2. **Trước mỗi chuyến đo ba thứ:** dung lượng pin, **điện trở pin** và công suất lớn nhất của fuel cell. Mỗi thứ chặn một kiểu hỏng: thiếu dung lượng thì hết phần dự trữ, điện trở cao thì điện áp sập lúc cất hoặc hạ cánh, fuel cell yếu thì chuyến dài hết H₂. Sau khi cất cánh, suy lại điện trở pin từ chính lần cất cánh đó rồi mới quyết định bay tiếp.
3. **Pin già tới đâu thì không hạ cánh được là do điện trở và nhiệt độ quyết định:** giới hạn vật lý (3,0 V/cell, chuyến 2 giờ, fuel cell phát hết sức lúc hạ) khoảng 35 mΩ ở 15 °C, 25 mΩ ở 5 °C, 17 mΩ ở −5 °C; ngưỡng nên cho bay (3,10 V/cell, gần trùng phân vị 10% khi mọi hệ số của pin chạy trong khoảng của chúng) là 30, 20, 13 mΩ. Quy ra dung lượng thì không dùng được, vì cùng mất 1% dung lượng, điện trở cell tăng từ 3 tới 23% tuỳ bộ số đo. Dưới 0 °C không nên bay nếu không giữ ấm hoặc bọc cách nhiệt cho pin, kể cả pin mới.
4. **Khi nào thay:** fuel cell khi mất khoảng 30% công suất lớn nhất (giới hạn của số đo hiện có, chưa phải mức tối ưu đã chứng minh); pin khi điện trở chạm ngưỡng cho bay của ngày lạnh nhất sẽ bay, ở 15 °C là khoảng 29 mΩ tức mất khoảng 17% dung lượng. Với cách bay ở mục 1, thay fuel cell theo ngưỡng thông dụng "sụt 10% điện áp" tốn gấp 1,7–3,5 lần (tuỳ tần suất bay, ở giá 6.000 USD).
5. **Siêu tụ:** giúp rất ít. Với 1–2 nhánh, điện trở pin cho phép chỉ thêm 0–2 mΩ, đổi lại tốn thêm 6–12% H₂ vì khối lượng của chính nó. Giữ ấm pin bằng khí thải của fuel cell (không khí quanh pin ấm hơn ngoài trời 10 °C) thêm được khoảng 5 mΩ theo tính toán; khối lượng và lực cản của ống dẫn chưa tính.

## Đóng góp dự kiến

*Đã đối chiếu ở [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D. **Không** phải đóng góp mới: cho fuel cell chạy một mức công suất không đổi (bài 3, [HNEI09], [HNEI10]); trải đều phần pin tới cuối chuyến ([Ti24] trên UAV cánh bằng fuel cell + pin; [Tu09], [DS20]); tách tần số ([De26]); đưa hao mòn vào hàm chi phí (G23, [Yu26], [Pa26]); điện trở giới hạn pin UAV trước dung lượng (R26); tìm thời điểm thay fuel cell theo chi phí nhỏ nhất ([7] §4).*

1. **Mô hình lão hoá đúng loại linh kiện, có cả phần già khi cất kho,** đối chiếu với số đo. Dạng sụt áp pin theo dòng và nhiệt độ thì đối chiếu trên cell khác loại (NMC 40 Ah), mới và đã già: lệch trung bình 3% và 5% khi khớp lại điện trở và năng lượng kích hoạt của phần chuyển điện tích cho từng cell, hệ số n chọn một phần theo chính bộ số đo này; chỉ biết điện trở ở dòng nhỏ rồi đoán ở dòng lớn lúc 0 °C thì còn thiếu 8% và 17%.
2. **Quy tắc công suất không đổi, với mức công suất tính từ mức già đo trước chuyến, là gần tối ưu ở cả ba mức già đã thử:** đắt hơn mốc biết trước toàn bộ tải 0–6% với hệ số danh nghĩa (tới 9% nếu fuel cell già nhanh hơn khi chạy), 2–5% khi đổi tải hại gấp 14 lần (stack hở catốt, tải kiểu drone); với cận trên thô gấp 210 lần thì đắt hơn 31% khi mới, 4% khi già, vẫn rẻ hơn bám tải hơn 16 lần. Chịu được sai số cảm biến trong gió đo thật.
3. **Giá trị của từng phép đo mức già** đối với khả năng hoàn thành chuyến, thử trong cùng một điều kiện (5 °C, 2,5 giờ): bỏ phép đo nào thì xuất hiện đúng kiểu hỏng tương ứng. Và **dùng chính lần cất cánh để kiểm lại điện trở pin** trước khi quyết định bay tiếp.
4. **Điện trở pack lớn nhất cho phép theo nhiệt độ khi hạ cánh thẳng đứng** của máy bay lai fuel cell + pin, kèm khoảng bất định, thay cho ngưỡng "mất 20% dung lượng"; siêu tụ giúp tới đâu khi tính cả khối lượng của nó. Kịch bản giữ ấm pin bằng khí thải fuel cell có thể giúp nhiều hơn siêu tụ 1–2 nhánh (chưa tính ống dẫn, chưa thử).
5. **Lịch thay theo khả năng bay:** mở rộng bài toán tuổi thọ kinh tế của [7] cho hai linh kiện, có ràng buộc còn bay được nhiệm vụ, phần già khi cất kho, và cả trường hợp phải chịu được hỏng một stack; so với ngưỡng thông dụng.

## Cấu trúc

| Mục | Nội dung chính | Bằng chứng (mo_hinh) |
|---|---|---|
| 1. Mở đầu | UAV nằm kho nhiều hơn bay; phần lớn EMS cho UAV không xét lão hoá, vài bài gần đây coi lão hoá là chi phí trong một chuyến (G23, [Yu26], [Pa26]); trong các bài EMS cho UAV fuel cell + pin đã đọc chỉ [Pa26] cho bộ điều khiển biết mức già; [HNEI09] đã thấy bằng thực nghiệm lai một phần giúp stack già vẫn bay được. Chưa bài nào xét chừa bao nhiêu pin, đo gì trước chuyến và khi nào thay | tong_quan mục D |
| 2. Mô hình | Mugin EV-350, fuel cell, pin LiHV, gió đo thật, hạ cánh thẳng đứng | §1–5, §7 |
| 3. Lão hoá và đối chiếu số đo | Fuel cell, pin, siêu tụ | §5.3, §5.4, §6 |
| 4. Cách vận hành | Các cách chia tải; công thức mức gánh; đo trước bay | §5.5 |
| 5. Kết quả: bay thế nào | So với mốc tối ưu; tốc độ bay; đo gì trước chuyến; hỏng một stack | §8.4, §8.5, §8.8, §8.9 |
| 6. Kết quả: pin già và lúc hạ cánh | Điện trở cho phép theo nhiệt độ; sấy, bọc cách nhiệt, giữ ấm bằng khí thải, siêu tụ, pin nhỏ hơn | §8.6 |
| 7. Kết quả: khi nào thay | Lịch tối ưu, thay cùng lúc, ngưỡng thông dụng, độ nhạy | §8.7 |
| 8. Bàn luận | Điều gì đứng vững khi đổi 28 hệ số; vì sao khác [Wa19] và [HNEI09]; hạn chế | §8.10, §9 |

## Hình chính

Vẽ bằng `scripts/ve_hinh.py` từ kết quả đã lưu.

**Hình 1. (a) Hệ nguồn;** siêu tụ và DC/DC hai chiều (hàng dưới, nét đứt) là phương án so sánh, nét đứt phía trên là bộ điều khiển và tín hiệu. **(b) Quy trình mỗi chuyến bay.**

![Sơ đồ hệ nguồn và quy trình mỗi chuyến bay](ket_qua/hinh_1_so_do.png)

**Hình 2. Ba cách bay khi nguồn đã già:** (a)–(c) công suất fuel cell, (d) SOC của pin. Fuel cell đã mất 24% công suất lớn nhất, pin mất 15% dung lượng, gió đo thật, 21 m/s. Fuel cell chỉ còn phát tối đa khoảng 616 W trong khi hành trình cần khoảng 713 W, nên khi bám tải nó chạy gần hết sức suốt chuyến. "Công suất không đổi" ở Hình 2–7 là bản đề xuất: chỉnh lại mỗi 30 phút, giữ đều cả khi cất và hạ cánh nếu điện áp dự kiến cho phép.

![Công suất fuel cell và mức pin theo thời gian của ba cách bay](ket_qua/hinh_2_chuyen_bay_nguon_gia.png)

**Hình 3. Chi phí mỗi chuyến vượt mốc tối ưu bao nhiêu phần trăm,** theo cách bay và mức già. Mốc tối ưu là quy hoạch động biết trước toàn bộ tải. Trung bình 6 chuyến gió đo thật, 2 giờ, 21 m/s. Dấu rỗng: có chuyến hết H₂.

![Chi phí mỗi chuyến của bảy cách bay so với mốc tối ưu](ket_qua/hinh_3_so_voi_toi_uu.png)

**Hình 4. Ảnh hưởng của tốc độ bay:** (a) chi phí chuyến 2 giờ, (b) hành trình dài nhất còn bay được. Đặc: công suất không đổi (HS); rỗng: bám tải; dấu chéo: có chuyến hết H₂.

![Chi phí và hành trình dài nhất theo tốc độ bay](ket_qua/hinh_4_toc_do_bay.png)

**Hình 5. Biết mức già bằng cách nào thì chuyến đạt?** 300 chuyến ngẫu nhiên, mức già bốc đều, gió đo thật. (a), (b): hành trình 2 và 2,5 giờ ở 15 °C, mọi pin cùng luật tăng điện trở danh nghĩa; "đo cả hai" là đo pin và fuel cell. (c), (d): hành trình 2 giờ ở 5 và −5 °C, mỗi pin một luật tăng điện trở (3,3–23% cho mỗi 1% dung lượng mất) và một dạng sụt áp riêng, bốc trong khoảng đã đo, còn quy tắc cho bay chỉ biết giá trị danh nghĩa; mọi cách đều đo dung lượng và fuel cell, chỉ khác cách biết điện trở. "Kiểm lại lúc cất cánh": suy điện trở từ điện áp thấp nhất vừa đo được khi cất cánh, không đủ thì quay xuống ngay.

![Tỉ lệ chuyến đạt theo cách đo mức già](ket_qua/hinh_5_can_do_gi.png)

**Hình 6. (a) Điện trở lớn nhất của cả pack (ở 25 °C) mà điện áp vẫn từ 3,0 V/cell ở mọi pha,** theo nhiệt độ ngoài trời và biện pháp; fuel cell đã già và phát hết sức lúc cất, hạ cánh. Giữ ấm: không khí quanh pin ấm hơn ngoài trời 10 °C, h = 8 W/(m²·K), lúc cất cánh pin vẫn lạnh; bọc cách nhiệt: h = 2. Vạch đứng: khoảng 10–90% của đường "bay luôn" khi các hệ số của pin chạy trong khoảng của chúng, vạch ngang đậm là trung vị. Siêu tụ gồm cả DC/DC, giới hạn dòng chọn tốt nhất cho từng điểm. **(b) Pin đã mất bao nhiêu dung lượng khi chạm giới hạn đó** nếu bay luôn, theo bốn luật tăng điện trở đã đo ([DOE], [Tor], [Wg13]); vùng xám: trên 20%.

![Điện trở pack lớn nhất còn hạ cánh được theo nhiệt độ](ket_qua/hinh_6_ha_canh_khi_pin_gia.png)

**Hình 7. (a) Chi phí mỗi năm theo cách thay linh kiện** và tần suất bay; fuel cell và pin chỉ dùng trong vùng có số đo lão hoá. **(b) Độ nhạy** của phương án tối ưu, một chuyến mỗi ngày; vạch đứng là trường hợp danh nghĩa.

![Chi phí mỗi năm theo cách thay linh kiện và độ nhạy](ket_qua/hinh_7_thay_linh_kien.png)

**Hình 8. Mô hình so với số đo.** (a) Fuel cell hở catốt khi cất kho: hai stack của hai hãng khớp nhau khi so ở cùng mức tải và cùng trạng thái đã chạy phục hồi ([Zh14], [Pa21]). (b) Điện trở xung 10 s, đã loại phần khuếch tán, của cell 40 Ah theo dòng xả, ở 0, 10 và 25 °C ([Wg13], số đo lấy từ hình trong bài): cell mới và cell đã mất 10% dung lượng; mô hình dùng n = 4, chỉ khớp R_ct và năng lượng kích hoạt cho từng cell. (c) Dung lượng: cell LiPo 22 Ah của [Tor], phần trước điểm gãy không dùng để khớp; mô hình cao hơn số đo tới khoảng 3,5 điểm % cho tới chu kỳ khoảng 925, sau đó thấp hơn vì gãy muộn hơn cell thật. (d) Tuổi thọ siêu tụ BCAP0350 [Ko10] so với luật [Kv15]; đường đứt là lệch 2 lần.

![Mô hình so với số đo cho fuel cell, pin và siêu tụ](ket_qua/hinh_8_mo_hinh_so_voi_so_do.png)

## Điều nói được và chưa nói được

| Nói được | Chưa nói được |
|---|---|
| Nguồn mới và già vừa: công suất không đổi rẻ hơn bám tải ở 100% trong 300 bộ hệ số, cả khi chỉ tính các bộ mà hai cách cùng bay xong (87% số bộ khi mới, 21% khi già vừa) | Nguồn đã già: chỉ hơn trung vị 6%, 10% số bộ cho kết quả ngược. Không được viết là "luôn rẻ hơn" |
| Công suất không đổi ngang với ECMS và cách mốc tối ưu 0–6%; 2–5% khi hại do đổi tải gấp 14 lần | Công suất không đổi là cách rẻ nhất khi nguồn đã già (pin gánh đều có lọc và ECMS nhỉnh hơn dưới 1%) |
| Với cách công suất không đổi, bay 19 m/s rẻ hơn 21 m/s ở mọi mức già và mọi bộ hệ số đã thử | Bay chậm có lợi cho mọi cách bay (với bám tải khi nguồn đã già thì không); tốc độ tối ưu chính xác |
| Bỏ phép đo nào thì xuất hiện kiểu hỏng đó: bỏ dung lượng pin thì hết dự trữ, bỏ điện trở pin thì sụt điện áp, bỏ công suất fuel cell thì hết H₂ (thử chung một điều kiện) | Đúng bao nhiêu phần trăm chuyến sẽ hỏng nếu không đo (tuỳ pin thật già theo luật nào) |
| Đo điện trở ở 25 °C rồi kiểm lại bằng lần cất cánh, ngưỡng 3,10 V: không chuyến bay hết nào bị sụt áp quá mức trong 257, 191 và 72 chuyến ở 15, 5 và −5 °C, dù dạng sụt áp của pin thật khác mô hình | "Đo điện trở rồi thì không bao giờ hỏng": chỉ đo ở 25 °C thì ở 5 và −5 °C vẫn còn khoảng 2% số chuyến được cho bay bị hỏng, và có pack sụt áp ngay lúc cất cánh |
| Với cách công suất không đổi, ngưỡng 10% điện áp thay fuel cell quá sớm về khả năng bay, kể cả khi đòi chịu được hỏng một stack | Điều đó đúng cho mọi cách bay (bám tải ở 21 m/s thì hết H₂ đúng quanh ngưỡng này); dùng fuel cell tới mất 30% công suất là an toàn tuyệt đối (chưa có số liệu hỏng đột ngột theo tuổi) |
| Giới hạn hạ cánh tính theo điện trở: khi 10 hệ số của pin cùng đổi, 80% số bộ nằm trong khoảng −29% tới +41% quanh trung vị | "Pin mất X% dung lượng thì phải thay": con số này chênh nhau tới 7 lần tuỳ bộ số đo, hơn 10 lần nếu tính cả điện trở lúc mới chưa biết |
| Giữ ấm pin bằng khí thải fuel cell có lợi khi lạnh, theo tính toán | Nó hoạt động tốt trên máy bay thật (chưa thử, chưa tra kỹ tài liệu) |
| Thay lệch nhau rẻ hơn thay cùng lúc 1 / 5 / 12% khi bay mỗi tuần một / mỗi ngày một / mỗi ngày bốn chuyến | Thay lệch nhau luôn là lợi ích lớn |
| Siêu tụ giúp rất ít trên máy bay này, kể cả khi chọn ngưỡng tốt nhất và mang pin nhỏ hơn | Siêu tụ vô ích cho mọi UAV (đỉnh tải ngắn hơn nhiều thì có thể khác) |
| Fuel cell già đáng kể khi cất kho | Tốc độ già khi vừa bay vừa cất |

## Việc phải xong trước khi viết

1. ~~Đọc trọn Tian et al. 2024~~: đã đọc 23/12/2026 ([Ti24]), đóng góp 2 đã viết lại cho hẹp hơn.
2. Nếu có thiết bị: đo điện trở pack LiHV lúc mới và khi đã dùng (chốt mức 20 / 30 mΩ ứng với bao lâu), hoặc đường phân cực của một stack hở catốt đã cất lâu.
3. Xin báo giá stack rời và H₂ (hai số ảnh hưởng nhiều nhất tới Hình 7).
4. Tra tài liệu về giữ ấm pin bằng nhiệt thải fuel cell trên UAV trước khi nhận đó là ý mới.
5. Đọc trọn ba bài tối ưu đồng thời đường bay và năng lượng trước khi nhận ý "dùng tốc độ bay để bù cho nguồn đã già" là mới (chưa đọc nên chưa được trích): số 34, doi 10.1016/j.ijhydene.2022.09.083; số 35, doi 10.1016/j.energy.2022.125405; số 36, doi 10.1016/j.ijhydene.2023.11.030.
