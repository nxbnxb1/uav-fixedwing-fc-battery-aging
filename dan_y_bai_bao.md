# Dàn ý bài báo (bản nháp 2, 23/12/2026, theo mô hình v1.0)

**Tên tạm:** Vận hành và thay thế nguồn của UAV cánh bằng dùng fuel cell và pin khi các nguồn đã lão hoá

**Câu hỏi:** khi fuel cell và pin đã già tới một mức nào đó, nên bay thế nào, và nên thay linh kiện nào, lúc nào? Lắp thêm siêu tụ có giúp không?

## Trả lời ngắn

1. **Bay thế nào khi đã già:** cho fuel cell giữ một mức công suất không đổi, chỉnh lại mỗi 10 phút; để pin gánh gió và cạn đều tới 35% lúc bắt đầu hạ cánh. Bay chậm lại có lợi ở mọi mức già và càng già càng lợi: nguồn già bay ở 19 m/s đi được 2,94 giờ, bằng nguồn mới bay ở 21 m/s.
2. **Trước mỗi chuyến đo gì:** dung lượng pin và công suất lớn nhất của fuel cell. Với chuyến 2 giờ, biết dung lượng pin là đủ (300/300 chuyến đạt). Với chuyến 2,5 giờ, không đo fuel cell thì 12% số chuyến hết H₂ khi đang bay. Không đo mà chừa dư pin thì chuyến 2 giờ cũng an toàn, chỉ tốn hơn 3–5%, nhưng phải bỏ các chuyến dài.
3. **Khi nào thay:** fuel cell khi mất khoảng 30% công suất lớn nhất, pin khi mất khoảng 20% dung lượng; cả hai là giới hạn của vùng có số đo lão hoá, chưa phải giới hạn của máy bay. Thay fuel cell theo ngưỡng thông dụng "sụt 10% điện áp" tốn gấp 1,7–3,5 lần (tuỳ tần suất bay, ở giá 6.000 USD). Muốn chịu được hỏng một stack giữa chuyến thì không để fuel cell và pin cùng già một lúc.
4. **Siêu tụ:** giúp rất ít. Pin được phép già thêm 0–4 điểm %, rõ nhất khi trời rất lạnh, đổi lại tốn thêm 5–11% H₂ vì khối lượng của chính nó.

## Đóng góp dự kiến

*Đã đối chiếu ở [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D. Trải đều phần pin tới cuối chuyến ([Tu09], [DS20]), tách tần số cho fuel cell chạy êm ([De26]) và đưa hao mòn vào hàm chi phí **không** phải đóng góp mới.*

1. **Mô hình lão hoá đúng loại linh kiện, gồm cả lúc cất kho,** khớp số đo công bố; chỉ ra rằng số đo của hai stack hở catốt khớp nhau khi so ở cùng mức tải, và phần già khi cất gần tuyến tính theo thời gian.
2. **Một quy tắc vận hành rất đơn giản mà gần tối ưu:** đắt hơn mốc biết trước toàn bộ tải 2–6% ở cả ba mức già với hệ số danh nghĩa (tới 9% nếu fuel cell già nhanh hơn khi chạy), chịu được sai số cảm biến trong gió đo thật.
3. **Giá trị của từng phép đo mức già** đối với khả năng hoàn thành chuyến, gồm cả việc quyết định có bay hay không.
4. **Giới hạn tuổi pin theo điện áp lúc hạ cánh thẳng đứng** và nhiệt độ; siêu tụ giúp tới đâu khi tính cả khối lượng của nó.
5. **Lịch thay theo khả năng bay,** giải bằng quy hoạch động, có cả trường hợp phải chịu được hỏng một stack, so với ngưỡng thông dụng.

## Cấu trúc

| Mục | Nội dung chính | Bằng chứng (mo_hinh) |
|---|---|---|
| 1. Mở đầu | UAV nằm kho nhiều hơn bay; phần lớn EMS cho UAV coi lão hoá là chi phí; chỉ [Pa26] cho bộ điều khiển biết mức già, nhưng chưa xét còn bay được không, đo gì trước chuyến và khi nào thay | tong_quan mục D |
| 2. Mô hình | Mugin EV-350, fuel cell, pin LiHV, gió đo thật, hạ cánh thẳng đứng | §1–5, §7 |
| 3. Lão hoá và đối chiếu số đo | Fuel cell, pin, siêu tụ | §5.3, §5.4, §6 |
| 4. Cách vận hành | Các cách chia tải; công thức mức gánh; đo trước bay | §5.5 |
| 5. Kết quả: bay thế nào | So với mốc tối ưu; tốc độ bay; đo gì trước chuyến; hỏng một stack | §8.4, §8.5, §8.8, §8.9 |
| 6. Kết quả: pin già và lúc hạ cánh | Nhiệt độ, sấy, bọc cách nhiệt, siêu tụ, pin nhỏ hơn | §8.6 |
| 7. Kết quả: khi nào thay | Lịch tối ưu, thay cùng lúc, ngưỡng thông dụng, độ nhạy | §8.7 |
| 8. Bàn luận | Điều gì đứng vững khi đổi 23 hệ số; vì sao khác [Wa19]; hạn chế | §8.10, §9 |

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

**Hình 5. Biết mức già bằng cách nào thì chuyến đạt?** 300 chuyến ngẫu nhiên, hành trình (a) 2 giờ và (b) 2,5 giờ; mức già bốc đều, gió đo thật. "Từ chối bay" là khi quy tắc trước chuyến thấy không đủ công suất, pin hoặc H₂.

![Tỉ lệ chuyến đạt theo cách đo mức già](ket_qua/hinh_5_can_do_gi.png)

**Hình 6. Pin mất bao nhiêu dung lượng thì vẫn hạ cánh được,** theo nhiệt độ ngoài trời, để điện áp không xuống dưới (a) 3,0 và (b) 3,2 V/cell. Vạch đứng ở (a): khoảng 10–90% của đường "bay luôn" khi các hệ số điện trở chạy trong khoảng của chúng, vạch ngang đậm là trung vị. Ở (a), cách sấy và bọc cách nhiệt cho từ 40% trở lên ở mọi nhiệt độ nên không vẽ. Siêu tụ gồm cả DC/DC, giới hạn dòng chọn tốt nhất cho từng điểm.

![Mức mất dung lượng lớn nhất còn cho phép theo nhiệt độ](ket_qua/hinh_6_ha_canh_khi_pin_gia.png)

**Hình 7. (a) Chi phí mỗi năm theo cách thay linh kiện** và tần suất bay; fuel cell và pin chỉ dùng trong vùng có số đo lão hoá. **(b) Độ nhạy** của phương án tối ưu, một chuyến mỗi ngày; vạch đứng là trường hợp danh nghĩa.

![Chi phí mỗi năm theo cách thay linh kiện và độ nhạy](ket_qua/hinh_7_thay_linh_kien.png)

**Hình 8. Mô hình so với số đo.** (a) Fuel cell hở catốt khi cất kho: hai stack của hai hãng khớp nhau khi so ở cùng mức tải và cùng trạng thái đã chạy phục hồi ([Zh14], [Pa21]). (b) Sụt áp của cell LCO sau 120 s ở 10–60 °C, 0,7–2C (dữ liệu CALCE). (c) Dung lượng: pack LiPo 22 Ah của [Tor], không dùng để khớp; mô hình cao hơn số đo tới khoảng 3,5 điểm % cho tới chu kỳ khoảng 925, sau đó thấp hơn vì gãy muộn hơn pack thật. (d) Tuổi thọ siêu tụ BCAP0350 [Ko10] so với luật [Kv15]; đường đứt là lệch 2 lần.

![Mô hình so với số đo cho fuel cell, pin và siêu tụ](ket_qua/hinh_8_mo_hinh_so_voi_so_do.png)

## Điều nói được và chưa nói được

| Nói được | Chưa nói được |
|---|---|
| Nguồn mới và già vừa: công suất không đổi rẻ hơn bám tải ở 100% trong 300 bộ hệ số | Nguồn đã già: chỉ hơn trung vị 5%, 8% số bộ cho kết quả ngược. Không được viết là "luôn rẻ hơn" |
| Công suất không đổi ngang với ECMS và cách mốc tối ưu 2–6% (hệ số danh nghĩa) | Công suất không đổi là cách rẻ nhất khi nguồn đã già (pin gánh đều có lọc và ECMS nhỉnh hơn 1%) |
| Với cách công suất không đổi, bay 19 m/s rẻ hơn 21 m/s ở mọi mức già và mọi bộ hệ số đã thử | Bay chậm có lợi cho mọi cách bay (với bám tải khi nguồn đã già thì không); tốc độ tối ưu chính xác |
| Muốn bay xa an toàn thì phải đo cả dung lượng pin lẫn công suất lớn nhất của fuel cell | Phép đo là bắt buộc cho chuyến ngắn (chừa dư pin cũng an toàn, tốn hơn 3–5%) |
| Ngưỡng 10% điện áp thay fuel cell quá sớm về khả năng bay, kể cả khi đòi chịu được hỏng một stack | Dùng fuel cell tới mất 30% công suất là an toàn tuyệt đối (chưa có số liệu hỏng đột ngột theo tuổi) |
| Thay lệch nhau rẻ hơn thay cùng lúc 0–7% | Thay lệch nhau là lợi ích lớn |
| Siêu tụ giúp rất ít trên máy bay này, kể cả khi chọn ngưỡng tốt nhất và mang pin nhỏ hơn | Siêu tụ vô ích cho mọi UAV (đỉnh tải ngắn hơn nhiều thì có thể khác) |
| Fuel cell già đáng kể khi cất kho | Tốc độ già khi vừa bay vừa cất |

## Việc phải xong trước khi viết

1. Đọc trọn Tian et al. 2024 (*Aerospace Science and Technology*, doi:10.1016/j.ast.2024.108938): theo tóm tắt có đường SOC định trước cho UAV fuel cell + pin, có thể đụng đóng góp 2.
2. Nếu có thiết bị: đo điện trở pack LiHV ở vài nhiệt độ (chốt Hình 6), hoặc đường phân cực của một stack hở catốt đã cất lâu.
3. Xin báo giá stack rời và H₂ (hai số ảnh hưởng nhiều nhất tới Hình 7).
