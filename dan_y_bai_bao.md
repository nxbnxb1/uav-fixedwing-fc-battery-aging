# Dàn ý bài báo (bản nháp 3, 23/12/2026, theo mô hình v1.1)

**Tên tạm:** Vận hành và thay thế nguồn của UAV cánh bằng dùng fuel cell và pin khi các nguồn đã lão hoá

**Câu hỏi:** khi fuel cell và pin đã già tới một mức nào đó, nên bay thế nào, và nên thay linh kiện nào, lúc nào? Lắp thêm siêu tụ có giúp không?

## Trả lời ngắn

1. **Bay thế nào khi đã già:** cho fuel cell giữ một mức công suất không đổi suốt chuyến, kể cả lúc cất và hạ cánh, chỉnh lại mỗi 30 phút; để pin gánh phần còn lại và cạn đều tới 35% lúc bắt đầu hạ cánh. Khi điện áp dự kiến lúc hạ cánh sát ngưỡng thì cho fuel cell phát hết sức lúc hạ. Bay chậm lại có lợi ở mọi mức già và càng già càng lợi: nguồn già bay ở 19 m/s đi được khoảng 2,9 giờ, ngang nguồn mới bay ở 21 m/s.
2. **Trước mỗi chuyến đo ba thứ:** dung lượng pin, **điện trở pin** và công suất lớn nhất của fuel cell. Mỗi thứ chặn một kiểu hỏng khác nhau: thiếu dung lượng thì hết phần dự trữ, điện trở cao thì điện áp sập lúc hạ cánh, fuel cell yếu thì chuyến dài hết H₂.
3. **Pin già tới đâu thì không hạ cánh được là do điện trở và nhiệt độ quyết định:** pack phải dưới khoảng 35 mΩ ở 15 °C, 26 mΩ ở 5 °C, 18 mΩ ở −5 °C (danh nghĩa; phân vị 10% khi mọi hệ số của pin chạy trong khoảng của chúng: 29, 20, 13). Quy ra dung lượng thì không dùng được, vì cùng mất 1% dung lượng, điện trở của các loại cell tăng từ 3 tới 23%.
4. **Khi nào thay:** fuel cell khi mất khoảng 30% công suất lớn nhất; pin khi điện trở chạm mức trên cho ngày lạnh nhất sẽ bay, hoặc mất khoảng 20% dung lượng, cái nào tới trước (30% và 20% là giới hạn của số đo hiện có, chưa phải mức tối ưu đã chứng minh); thay pin sớm hơn gần như không tốn thêm (khoảng 1%). Thay fuel cell theo ngưỡng thông dụng "sụt 10% điện áp" tốn gấp 1,7–3,5 lần (tuỳ tần suất bay, ở giá 6.000 USD). Muốn chịu được hỏng một stack giữa chuyến thì không để fuel cell và pin cùng già một lúc.
5. **Siêu tụ:** giúp rất ít. Với 1–2 nhánh, điện trở pin cho phép chỉ thêm 0–3 mΩ, đổi lại tốn thêm 6–11% H₂ vì khối lượng của chính nó. Giữ ấm pin bằng khí thải của fuel cell (không khí quanh pin ấm hơn ngoài trời 10 °C) thêm được 6–9 mΩ theo tính toán; khối lượng và lực cản của ống dẫn chưa tính.

## Đóng góp dự kiến

*Đã đối chiếu ở [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D. Trải đều phần pin tới cuối chuyến ([Ti24] trên UAV cánh bằng fuel cell + pin; [Tu09], [DS20]), tách tần số cho fuel cell chạy êm ([De26]) và đưa hao mòn vào hàm chi phí **không** phải đóng góp mới.*

1. **Mô hình đúng loại linh kiện, đối chiếu với số đo:** lão hoá gồm cả lúc cất kho; dạng sụt áp pin theo dòng và nhiệt độ khớp cả cell mới lẫn cell đã già với sai số trung bình 3–5% (khớp lại điện trở và năng lượng kích hoạt của phần chuyển điện tích cho từng cell). Khi chỉ biết điện trở ở dòng nhỏ rồi đoán ở dòng lớn lúc lạnh thì còn thiếu tới 8% (cell mới) và 17% (cell già).
2. **Một quy tắc vận hành rất đơn giản mà gần tối ưu ở mọi mức già:** đắt hơn mốc biết trước toàn bộ tải 1–6%, và **vẫn trong khoảng 5% khi hại do đổi tải gấp 7 lần số danh nghĩa** (stack hở catốt, tải kiểu drone); với cận trên thô gấp 110 lần thì đắt hơn mốc 26% khi mới, 4% khi già, vẫn rẻ hơn bám tải hơn 10 lần. Chịu được sai số cảm biến trong gió đo thật.
3. **Giá trị của từng phép đo mức già** đối với khả năng hoàn thành chuyến: ba phép đo chặn ba kiểu hỏng khác nhau, và điện trở pin không suy ra được từ dung lượng.
4. **Giới hạn hạ cánh thẳng đứng theo điện trở đo được và nhiệt độ,** thay cho ngưỡng "mất 20% dung lượng"; siêu tụ giúp tới đâu khi tính cả khối lượng của nó, và một cách khác (giữ ấm bằng khí thải fuel cell) giúp nhiều hơn.
5. **Lịch thay theo khả năng bay,** giải bằng quy hoạch động, có cả trường hợp phải chịu được hỏng một stack, so với ngưỡng thông dụng.

## Cấu trúc

| Mục | Nội dung chính | Bằng chứng (mo_hinh) |
|---|---|---|
| 1. Mở đầu | UAV nằm kho nhiều hơn bay; phần lớn EMS cho UAV coi lão hoá là chi phí; chỉ [Pa26] cho bộ điều khiển biết mức già, nhưng chưa xét còn bay được không, đo gì trước chuyến và khi nào thay | tong_quan mục D |
| 2. Mô hình | Mugin EV-350, fuel cell, pin LiHV, gió đo thật, hạ cánh thẳng đứng | §1–5, §7 |
| 3. Lão hoá và đối chiếu số đo | Fuel cell, pin, siêu tụ | §5.3, §5.4, §6 |
| 4. Cách vận hành | Các cách chia tải; công thức mức gánh; đo trước bay | §5.5 |
| 5. Kết quả: bay thế nào | So với mốc tối ưu; tốc độ bay; đo gì trước chuyến; hỏng một stack | §8.4, §8.5, §8.8, §8.9 |
| 6. Kết quả: pin già và lúc hạ cánh | Điện trở cho phép theo nhiệt độ; sấy, bọc cách nhiệt, giữ ấm bằng khí thải, siêu tụ, pin nhỏ hơn | §8.6 |
| 7. Kết quả: khi nào thay | Lịch tối ưu, thay cùng lúc, ngưỡng thông dụng, độ nhạy | §8.7 |
| 8. Bàn luận | Điều gì đứng vững khi đổi 26 hệ số; vì sao khác [Wa19]; hạn chế | §8.10, §9 |

## Hình chính

Vẽ bằng `scripts/ve_hinh.py` từ kết quả đã lưu.

**Hình 1. (a) Hệ nguồn; siêu tụ (nét đứt) là phương án so sánh. (b) Quy trình mỗi chuyến bay.**

![Sơ đồ hệ nguồn và quy trình mỗi chuyến bay](ket_qua/hinh_1_so_do.png)

**Hình 2. Ba cách bay khi nguồn đã già:** (a)–(c) công suất fuel cell, (d) SOC của pin. Fuel cell đã mất 24% công suất lớn nhất, pin mất 15% dung lượng, gió đo thật, 21 m/s. Fuel cell chỉ còn phát tối đa khoảng 616 W trong khi hành trình cần khoảng 713 W, nên khi bám tải nó chạy gần hết sức suốt chuyến.

![Công suất fuel cell và mức pin theo thời gian của ba cách bay](ket_qua/hinh_2_chuyen_bay_nguon_gia.png)

**Hình 3. Chi phí mỗi chuyến vượt mốc tối ưu bao nhiêu phần trăm,** theo cách bay và mức già. Mốc tối ưu là quy hoạch động biết trước toàn bộ tải. Trung bình 6 chuyến gió đo thật, 2 giờ, 21 m/s. Dấu rỗng: có chuyến hết H₂.

![Chi phí mỗi chuyến của bảy cách bay so với mốc tối ưu](ket_qua/hinh_3_so_voi_toi_uu.png)

**Hình 4. Ảnh hưởng của tốc độ bay:** (a) chi phí chuyến 2 giờ, (b) hành trình dài nhất còn bay được. Đặc: công suất không đổi (HS); rỗng: bám tải.

![Chi phí và hành trình dài nhất theo tốc độ bay](ket_qua/hinh_4_toc_do_bay.png)

**Hình 5. Biết mức già bằng cách nào thì chuyến đạt?** 300 chuyến ngẫu nhiên, mức già bốc đều, gió đo thật. (a), (b): hành trình 2 và 2,5 giờ ở 15 °C, mọi pin cùng luật tăng điện trở danh nghĩa; "đo cả hai" là đo pin và fuel cell. (c), (d): hành trình 2 giờ ở 5 và −5 °C, mỗi pin một luật tăng điện trở bốc trong khoảng đã đo (3,3–23% cho mỗi 1% dung lượng mất); mọi cách đều đo dung lượng và fuel cell, chỉ khác cách biết điện trở. "Từ chối bay" là khi quy tắc trước chuyến thấy không đủ công suất, pin, H₂ hoặc điện áp lúc hạ cánh.

![Tỉ lệ chuyến đạt theo cách đo mức già](ket_qua/hinh_5_can_do_gi.png)

**Hình 6. (a) Điện trở lớn nhất của cả pack (đo ở 25 °C) mà điện áp vẫn từ 3,0 V/cell ở mọi pha,** theo nhiệt độ ngoài trời và biện pháp. Vạch đứng: khoảng 10–90% của đường "bay luôn" khi 9 hệ số của pin chạy trong khoảng của chúng, vạch ngang đậm là trung vị. Siêu tụ gồm cả DC/DC, giới hạn dòng chọn tốt nhất cho từng điểm. **(b) Pin đã mất bao nhiêu dung lượng khi chạm giới hạn đó** nếu bay luôn, theo bốn luật tăng điện trở đã đo ([DOE], [Tor], [Wg13]); vùng xám: trên 20%.

![Điện trở pack lớn nhất còn hạ cánh được theo nhiệt độ](ket_qua/hinh_6_ha_canh_khi_pin_gia.png)

**Hình 7. (a) Chi phí mỗi năm theo cách thay linh kiện** và tần suất bay; fuel cell và pin chỉ dùng trong vùng có số đo lão hoá. **(b) Độ nhạy** của phương án tối ưu, một chuyến mỗi ngày; vạch đứng là trường hợp danh nghĩa.

![Chi phí mỗi năm theo cách thay linh kiện và độ nhạy](ket_qua/hinh_7_thay_linh_kien.png)

**Hình 8. Mô hình so với số đo.** (a) Fuel cell hở catốt khi cất kho: hai stack của hai hãng khớp nhau khi so ở cùng mức tải và cùng trạng thái đã chạy phục hồi ([Zh14], [Pa21]). (b) Điện trở xung 10 s, đã loại phần khuếch tán, của cell 40 Ah theo dòng xả, ở 0, 10 và 25 °C ([Wg13], số đo lấy từ hình trong bài): cell mới và cell đã mất 10% dung lượng; mô hình dùng n = 4, chỉ khớp R_ct và năng lượng kích hoạt cho từng cell. (c) Dung lượng: cell LiPo 22 Ah của [Tor], không dùng để khớp; mô hình cao hơn số đo tới khoảng 3,5 điểm % cho tới chu kỳ khoảng 925, sau đó thấp hơn vì gãy muộn hơn cell thật. (d) Tuổi thọ siêu tụ BCAP0350 [Ko10] so với luật [Kv15]; đường đứt là lệch 2 lần.

![Mô hình so với số đo cho fuel cell, pin và siêu tụ](ket_qua/hinh_8_mo_hinh_so_voi_so_do.png)

## Điều nói được và chưa nói được

| Nói được | Chưa nói được |
|---|---|
| Nguồn mới và già vừa: công suất không đổi rẻ hơn bám tải ở 100% trong 300 bộ hệ số | Nguồn đã già: chỉ hơn trung vị 6%, 10% số bộ cho kết quả ngược. Không được viết là "luôn rẻ hơn" |
| Công suất không đổi ngang với ECMS và cách mốc tối ưu 1–6%; vẫn vậy khi hại do đổi tải gấp 7 lần | Công suất không đổi là cách rẻ nhất khi nguồn đã già (pin gánh đều có lọc và ECMS nhỉnh hơn 1%) |
| Với cách công suất không đổi, bay 19 m/s rẻ hơn 21 m/s ở mọi mức già và mọi bộ hệ số đã thử | Bay chậm có lợi cho mọi cách bay (với bám tải khi nguồn đã già thì không); tốc độ tối ưu chính xác |
| Muốn bay xa an toàn thì phải đo cả dung lượng pin lẫn công suất lớn nhất của fuel cell | Đo dung lượng pin là bắt buộc cho chuyến ngắn (chừa dư pin cũng an toàn, tốn hơn 3–5%); nhưng điện trở pin thì phải đo kể cả chuyến ngắn, nhất là khi trời mát |
| Ngưỡng 10% điện áp thay fuel cell quá sớm về khả năng bay, kể cả khi đòi chịu được hỏng một stack | Dùng fuel cell tới mất 30% công suất là an toàn tuyệt đối (chưa có số liệu hỏng đột ngột theo tuổi) |
| Giới hạn hạ cánh tính theo điện trở: ±20% dù đổi mọi hệ số của pin | "Pin mất X% dung lượng thì phải thay": con số này chênh nhau tới 10 lần tuỳ loại cell |
| Đo điện trở pin trước chuyến thì không chuyến nào được cho bay hỏng vì điện áp, trong 300 chuyến ngẫu nhiên ở mỗi nhiệt độ (đổi lại phải từ chối 7–52% số chuyến, một phần trong đó thật ra bay được) | Đúng bao nhiêu phần trăm chuyến sẽ hỏng nếu không đo (tuỳ pin thật già theo luật nào) |
| Giữ ấm pin bằng khí thải fuel cell có lợi lớn khi lạnh, theo tính toán | Nó hoạt động tốt trên máy bay thật (chưa thử, chưa tra tài liệu) |
| Thay lệch nhau rẻ hơn thay cùng lúc 0–7% | Thay lệch nhau là lợi ích lớn |
| Siêu tụ giúp rất ít trên máy bay này, kể cả khi chọn ngưỡng tốt nhất và mang pin nhỏ hơn | Siêu tụ vô ích cho mọi UAV (đỉnh tải ngắn hơn nhiều thì có thể khác) |
| Fuel cell già đáng kể khi cất kho | Tốc độ già khi vừa bay vừa cất |

## Việc phải xong trước khi viết

1. ~~Đọc trọn Tian et al. 2024~~: đã đọc 23/12/2026 ([Ti24]), đóng góp 2 đã viết lại cho hẹp hơn.
2. Nếu có thiết bị: đo điện trở pack LiHV lúc mới và khi đã dùng (chốt mức 26 / 35 mΩ ứng với bao lâu), hoặc đường phân cực của một stack hở catốt đã cất lâu.
3. Xin báo giá stack rời và H₂ (hai số ảnh hưởng nhiều nhất tới Hình 7).
4. Tra tài liệu về giữ ấm pin bằng nhiệt thải fuel cell trên UAV trước khi nhận đó là ý mới.
