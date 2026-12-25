# Dàn ý bài báo (bản nháp 4, 24/12/2026, theo mô hình v1.1)

**Tên tạm:** Vận hành và thay thế nguồn của UAV cánh bằng dùng fuel cell và pin khi các nguồn đã lão hoá

**Câu hỏi:** khi fuel cell và pin đã già tới một mức nào đó, nên bay thế nào, và nên thay linh kiện nào, lúc nào? Lắp thêm siêu tụ có giúp không?

## Trả lời ngắn

1. **Bay thế nào khi đã già:** cho fuel cell giữ một mức công suất không đổi suốt chuyến, chỉnh lại mỗi 30 phút; pin gánh phần còn lại và cạn đều. Khi điện áp dự kiến lúc cất hoặc hạ cánh sát ngưỡng thì cho fuel cell phát hết sức ở các pha đó. Gần hết H₂ thì tắt fuel cell có kiểm soát, bay nốt bằng pin. Bay chậm lại có lợi ở mọi mức già: nguồn già bay ở 19 m/s đi được khoảng 2,9 giờ, ngang nguồn mới bay ở 21 m/s.
2. **Chừa bao nhiêu pin là do điện trở pin và nhiệt độ quyết định,** không phải một con số cố định: 35% khi pin khoẻ và trời ấm, lên tới khoảng 70% khi pin già và trời lạnh, đổi lại tốn thêm tới khoảng 20% H₂. Cách này an toàn như luôn chừa 35% với cùng ngưỡng cho bay, mà số chuyến bay được tăng từ 231 lên 262 (15 °C), 129 lên 203 (5 °C) và 22 lên 93 (−5 °C) trong 300 chuyến thử.
3. **Trước mỗi chuyến đo gì:** mỗi phép đo chặn một kiểu hỏng. Thiếu dung lượng pin thì hết phần dự trữ; thiếu điện trở pin thì điện áp sập lúc cất hoặc hạ cánh; thiếu công suất fuel cell thì ở chuyến dài phải tắt fuel cell sớm và hụt pin (ở chuyến 2 giờ thì bỏ được phép đo này).
4. **Pin già tới đâu thì không bay được là do điện trở và nhiệt độ:** quy tắc cho bay cho phép 33–35 mΩ ở 15 °C, 22–26 mΩ ở 5 °C, 14–18 mΩ ở −5 °C (fuel cell đã già – còn mới; lặng gió khi cất và hạ cánh, một lần hạ cánh; muốn chắc hạ được cả lần hai thì chỉ còn 23–28, 15–20 và 10–14 mΩ). Quy ra dung lượng thì không dùng được, vì cùng mất 1% dung lượng, điện trở cell tăng từ 3 tới 23% tuỳ bộ số đo. Dưới 0 °C chỉ nên bay khi đã đo đúng pack; sấy pin trước chỉ giúp nhiều khi fuel cell còn mới.
5. **Khi nào thay:** fuel cell khi mất khoảng 30% công suất lớn nhất (đo sau khi chạy phục hồi) hoặc sau khoảng 5.000 giờ chạy (giới hạn của số đo hiện có, chưa phải mức tối ưu đã chứng minh); pin muộn nhất là khi điện trở chạm ngưỡng cho bay của ngày lạnh nhất sẽ bay. Ở 15 °C thay sớm hơn giới hạn đó một chút là rẻ nhất: khoảng 28–31 mΩ, tức mất 16–19% dung lượng theo luật danh nghĩa, 9–20% theo các luật khác đã đo. Thay fuel cell theo ngưỡng thông dụng "sụt 10% điện áp" tốn gấp 1,5–3,6 lần (tuỳ tần suất bay, ở giá 6.000 USD).
6. **Siêu tụ chỉ có ích khi fuel cell còn khoẻ mà pin đã già:** hai nhánh đỡ đỉnh tải 10 s lúc cất cánh, nâng điện trở pin cho phép thêm 3–14 mΩ, đổi lại nặng thêm 1,7 kg và tốn thêm 8–12% H₂; từ 10 °C trở xuống thì sấy pin trước khi bay được ngang hoặc hơn. Fuel cell đã già thì chỗ yếu chuyển sang lúc hạ cánh và khối lượng của siêu tụ ăn hết phần lợi. Tính cả vòng đời, lắp siêu tụ đắt hơn 2–12% mỗi năm ở 15 tới −5 °C (chưa kể tiền siêu tụ), còn sấy pin trước khi bay rẻ hơn 7% ở 0 °C và 24% ở −5 °C.

## Đóng góp dự kiến

*Đã đối chiếu ở [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D. **Không** phải đóng góp mới: cho fuel cell chạy một mức công suất không đổi (bài 3, [HNEI09], [HNEI10]); trải đều phần pin tới cuối chuyến ([Ti24] trên UAV cánh bằng fuel cell + pin; [Tu09], [DS20]); tối ưu tốc độ bay khi nguồn còn mới ([Ti24], [Ti23]); tách tần số ([De26]); đưa hao mòn vào hàm chi phí (G23, [Yu26], [Pa26]); điện trở giới hạn pin UAV trước dung lượng (R26); suy mức già của pin từ đầu chuyến (M24b); tìm thời điểm thay fuel cell theo chi phí nhỏ nhất ([7] §4).*

1. **Mô hình lão hoá đúng loại linh kiện, có cả phần già khi cất kho,** đối chiếu với số đo. Dạng sụt áp pin theo dòng và nhiệt độ thì đối chiếu trên cell khác loại (NMC 40 Ah), mới và đã già: lệch trung bình 3% và 5% khi khớp lại điện trở và năng lượng kích hoạt của phần chuyển điện tích cho từng cell, hệ số n chọn một phần theo chính bộ số đo này; chỉ biết điện trở ở dòng nhỏ rồi đoán ở dòng lớn lúc 0 °C thì còn thiếu 8% và 17%.
2. **Quy tắc cho bay và chừa pin theo điện trở pin, nhiệt độ và mức già của fuel cell** cho UAV lai fuel cell + pin hạ cánh thẳng đứng, thử với pin và máy bay "thật" khác mô hình của quy tắc. Đây là đóng góp chính.
3. **Quy tắc công suất không đổi, với mức công suất tính từ mức già đo trước chuyến, là gần tối ưu ở cả ba mức già đã thử** (tính khi biết đúng mức già, 15 °C): đắt hơn mốc biết trước toàn bộ tải 0–7% với hệ số danh nghĩa (tới 10% nếu fuel cell già nhanh hơn khi chạy), 2–7% khi đổi tải hại gấp 14 lần (stack hở catốt, tải kiểu drone); với số đo xấu nhất, gấp 750 lần, thì đắt hơn 65% khi mới, 29% khi già, vẫn rẻ hơn bám tải hơn 30 lần.
4. **Tốc độ bay khi nguồn đã già:** với cách chạy đều, bay chậm lại có lợi ở mọi mức già (21 xuống 19 m/s, chuyến 2 giờ: rẻ hơn 14% khi mới, 25% khi già với hệ số danh nghĩa; trung vị 14 và 19% khi các hệ số cùng đổi, nên không viết "càng già càng lợi"), và nguồn già bay ở 19 m/s đi được lâu ngang nguồn mới bay ở 21 m/s. Với bám tải thì không có lợi ích này khi nguồn đã già. Đã đối chiếu với bài 30, 34, 35, 36: không bài nào xét nguồn đã già.
5. **Giá trị của từng phép đo mức già** đối với khả năng hoàn thành chuyến, thử trong cùng một điều kiện (5 °C, 2,5 giờ): bỏ phép đo nào thì xuất hiện đúng kiểu hỏng tương ứng.
6. **Điện trở pack lớn nhất cho phép theo nhiệt độ khi cất và hạ cánh thẳng đứng,** kèm khoảng bất định, thay cho ngưỡng "mất 20% dung lượng"; và **khi nào siêu tụ có ích**: chỉ khi fuel cell còn khoẻ, vì mức già của fuel cell quyết định chỗ yếu nằm ở lúc cất hay lúc hạ cánh.
7. **Lịch thay theo khả năng bay:** mở rộng bài toán tuổi thọ kinh tế của [7] cho hai linh kiện, có ràng buộc còn bay được nhiệm vụ, phần già khi cất kho, và cả trường hợp phải chịu được hỏng một stack; so với ngưỡng thông dụng.

## Cấu trúc

| Mục | Nội dung chính | Bằng chứng (mo_hinh) |
|---|---|---|
| 1. Mở đầu | UAV nằm kho nhiều hơn bay; phần lớn EMS cho UAV không xét lão hoá, vài bài gần đây coi lão hoá là chi phí trong một chuyến (G23, [Yu26], [Pa26]); trong các bài EMS cho UAV fuel cell + pin đã đọc chỉ [Pa26] cho bộ điều khiển biết mức già; [HNEI09] đã thấy bằng thực nghiệm lai một phần giúp stack già vẫn bay được. Chưa bài nào xét chừa bao nhiêu pin, đo gì trước chuyến và khi nào thay. **Phần mở đầu và Bảng 1 chỉ xét các nghiên cứu về UAV** (quyết định 25/12/2026): không đưa xe, tàu hoả hay máy bay chở người vào | tong_quan mục D |
| 2. Mô hình | Mugin EV-350, fuel cell, pin LiHV, gió đo thật, hạ cánh thẳng đứng | §1–5, §7 |
| 3. Lão hoá và đối chiếu số đo | Fuel cell, pin, siêu tụ | §5.3, §5.4, §6 |
| 4. Cách vận hành | Các cách chia tải; công thức mức gánh; đo trước bay; quy tắc cho bay và chừa pin. Ghi nguồn các ý lấy từ lĩnh vực khác: trải đều phần pin ([Tu09], [DS20]), thời gian dùng theo chi phí nhỏ nhất ([7]) | §5.5 |
| 5. Kết quả: bay thế nào | So với mốc tối ưu; tốc độ bay; đo gì trước chuyến; hỏng một stack | §8.4, §8.5, §8.8, §8.9 |
| 6. Kết quả: pin già và lúc hạ cánh | Điện trở cho phép theo nhiệt độ; chừa thêm pin, sấy, bọc cách nhiệt, giữ ấm bằng khí thải, siêu tụ, pin nhỏ hơn; hạ lần hai | §8.6 |
| 7. Kết quả: khi nào thay | Lịch tối ưu, thay cùng lúc, ngưỡng thông dụng, độ nhạy; sấy pin và siêu tụ có làm rẻ hơn không | §8.7 |
| 8. Bàn luận | Điều gì đứng vững khi đổi 29 hệ số; vì sao khác [Wa19] và [HNEI09]; các nghiên cứu ngoài UAV chỉ so ở đây ([Wa19], [Yu18], M24b, [7], [Ag25]); hạn chế | §8.10, §9 |

## Hình chính

Vẽ bằng `scripts/ve_hinh.py` từ kết quả đã lưu.

**Hình 1. (a) Hệ nguồn;** siêu tụ và DC/DC hai chiều (hàng dưới, nét đứt) là phương án so sánh, nét đứt phía trên là bộ điều khiển và tín hiệu. **(b) Quy trình mỗi chuyến bay.** Có thể thêm một bước tuỳ chọn: suy lại điện trở pin từ chính lần cất cánh, không đủ thì quay xuống ngay.

![Sơ đồ hệ nguồn và quy trình mỗi chuyến bay](ket_qua/hinh_1_so_do.png)

**Hình 2. Ba cách bay khi nguồn đã già:** (a)–(c) công suất fuel cell, (d) SOC của pin. Fuel cell đã mất 24% công suất lớn nhất, pin mất 15% dung lượng, gió đo thật, 21 m/s. Fuel cell chỉ còn phát tối đa khoảng 616 W trong khi hành trình cần khoảng 713 W, nên khi bám tải nó chạy gần hết sức suốt chuyến. "Công suất không đổi" ở Hình 2–5 và 7 là bản đề xuất: chỉnh lại mỗi 30 phút, giữ đều cả khi cất và hạ cánh nếu điện áp dự kiến cho phép.

![Công suất fuel cell và mức pin theo thời gian của ba cách bay](ket_qua/hinh_2_chuyen_bay_nguon_gia.png)

**Hình 3. Chi phí mỗi chuyến vượt mốc tối ưu bao nhiêu phần trăm,** theo cách bay và mức già. Mốc tối ưu là quy hoạch động biết trước toàn bộ tải. Trung bình 6 chuyến gió đo thật, 2 giờ, 21 m/s. Dấu rỗng: có chuyến gần hết H₂, phải tắt fuel cell sớm rồi bay nốt bằng pin.

![Chi phí mỗi chuyến của bảy cách bay so với mốc tối ưu](ket_qua/hinh_3_so_voi_toi_uu.png)

**Hình 4. Ảnh hưởng của tốc độ bay:** (a) chi phí chuyến 2 giờ, (b) hành trình dài nhất còn bay được. Đặc: công suất không đổi (HS); rỗng: bám tải. Dấu chéo (nếu có): có chuyến không đạt.

![Chi phí và hành trình dài nhất theo tốc độ bay](ket_qua/hinh_4_toc_do_bay.png)

**Hình 5. Biết mức già bằng cách nào thì chuyến đạt?** 300 chuyến ngẫu nhiên, mức già bốc đều, gió đo thật. (a), (b): hành trình 2 và 2,5 giờ ở 15 °C, mọi pin cùng luật tăng điện trở danh nghĩa; "đo cả hai" là đo pin và fuel cell. (c), (d): hành trình 2 giờ ở 5 và −5 °C, mỗi pin một luật tăng điện trở (3,3–23% cho mỗi 1% dung lượng mất) và một dạng sụt áp riêng, bốc trong khoảng đã đo, còn quy tắc cho bay chỉ biết giá trị danh nghĩa; mọi cách đều đo dung lượng và fuel cell, chỉ khác cách biết điện trở và cách chừa pin. "Suy từ dung lượng" dùng luật danh nghĩa 9,2%. "Tính lại sau khi cất cánh": suy điện trở từ điện áp thấp nhất vừa đo được khi cất cánh, không đủ thì quay xuống ngay.

![Tỉ lệ chuyến đạt theo cách đo mức già](ket_qua/hinh_5_can_do_gi.png)

**Hình 6. Điện trở lớn nhất của cả pack (ở 25 °C) mà quy tắc cho bay còn cho phép,** theo nhiệt độ ngoài trời, khi fuel cell **(a)** còn mới và **(b)** đã già (mất 24% công suất). Điện áp dự kiến ≥ 3,15 V/cell lúc hạ và ≥ 3,20 lúc cất, mức chừa pin chọn tốt nhất cho từng điểm, chuyến 2 giờ, lặng gió, một lần hạ cánh trừ đường "hạ được cả lần hai". Siêu tụ gồm cả khối lượng cell và DC/DC (nặng thêm 1,7 kg), giới hạn dòng pin chọn tốt nhất riêng cho lúc cất và lúc hạ. **(c) Pin đã mất bao nhiêu dung lượng khi chạm giới hạn** (bay luôn, fuel cell đã già, chừa 35%, từ 3,0 V/cell), theo bốn luật tăng điện trở đã đo ([DOE] 3,3%, [Tor] 9,2%, [Wg13] 13% và 23% cho mỗi 1% dung lượng mất); vùng xám: trên 20%.

![Điện trở pack lớn nhất còn hạ cánh được theo nhiệt độ](ket_qua/hinh_6_ha_canh_khi_pin_gia.png)

**Hình 7. (a) Chi phí mỗi năm theo cách thay linh kiện** và tần suất bay; fuel cell và pin chỉ dùng trong vùng có số đo lão hoá. **(b) Độ nhạy** của phương án tối ưu, một chuyến mỗi ngày, xếp theo mức ảnh hưởng; vạch đứng là trường hợp danh nghĩa. Mọi trường hợp đều chừa pin theo điện trở.

![Chi phí mỗi năm theo cách thay linh kiện và độ nhạy](ket_qua/hinh_7_thay_linh_kien.png)

**Hình 8. Mô hình so với số đo.** (a) Fuel cell hở catốt khi cất kho: hai stack của hai hãng khớp nhau khi so ở cùng mức tải và cùng trạng thái đã chạy phục hồi ([Zh14], [Pa21]). (b) Điện trở xung 10 s, đã loại phần khuếch tán, của cell 40 Ah theo dòng xả, ở 0, 10 và 25 °C ([Wg13], số đo lấy từ hình trong bài): cell mới và cell đã mất 10% dung lượng; mô hình dùng n = 4, chỉ khớp R_ct và năng lượng kích hoạt cho từng cell. (c) Dung lượng: cell LiPo 22 Ah của [Tor], phần trước điểm gãy không dùng để khớp; mô hình cao hơn số đo tới khoảng 3,5 điểm % cho tới chu kỳ khoảng 925, sau đó thấp hơn vì gãy muộn hơn cell thật. (d) Tuổi thọ siêu tụ BCAP0350 [Ko10] so với luật [Kv15]; đường đứt là lệch 2 lần.

![Mô hình so với số đo cho fuel cell, pin và siêu tụ](ket_qua/hinh_8_mo_hinh_so_voi_so_do.png)

## Điều nói được và chưa nói được

| Nói được | Chưa nói được |
|---|---|
| Nguồn mới và già vừa: công suất không đổi rẻ hơn bám tải ở 300/300 và 299/300 bộ hệ số (trung vị 30% và 20%) | Nguồn đã già: chỉ hơn trung vị 5%, 15% số bộ cho kết quả ngược. Không được viết là "luôn rẻ hơn", cũng không được viết là "bay được nhiều hơn bám tải" (20% so với 22% số bộ) |
| Công suất không đổi ngang với ECMS và cách mốc tối ưu 0–7%; 2–7% khi hại do đổi tải gấp 14 lần | Công suất không đổi là cách rẻ nhất khi nguồn đã già (pin gánh đều có lọc và ECMS nhỉnh hơn khoảng 2%) |
| Với cách công suất không đổi, chuyến 2 giờ bay 19 m/s rẻ hơn 21 m/s ở mọi mức già, 99–100% số bộ hệ số | Bay chậm có lợi cho mọi cách bay (với bám tải khi nguồn đã già thì không) và cho nhiệm vụ tính theo quãng đường khi ngược gió; tốc độ tối ưu chính xác |
| Chừa pin theo điện trở và nhiệt độ cho bay được nhiều chuyến hơn luôn chừa 35% với cùng ngưỡng an toàn, càng lạnh càng rõ | Quy tắc này đủ khi phải bỏ lần hạ đầu: không, nếu chỉ tính một lần hạ thì 17–28% số chuyến phải hạ lại bị hỏng, tính sẵn lần hạ thứ hai thì còn 2/385 (§8.8e). Chưa tính cất, hạ cánh trong gió mạnh |
| Bỏ phép đo nào thì xuất hiện kiểu hỏng đó: bỏ dung lượng pin thì hết dự trữ, bỏ điện trở pin thì sụt điện áp, bỏ công suất fuel cell thì tắt fuel cell sớm và hụt pin (thử chung một điều kiện) | Đúng bao nhiêu phần trăm chuyến sẽ hỏng nếu không đo (tuỳ pin thật già theo luật nào) |
| Đo điện trở ở 25 °C, dùng ngưỡng 3,15 / 3,20 V: 1 trong 558 chuyến bị sụt áp quá mức (15, 5, −5 °C), dù dạng sụt áp và công suất treo thật khác mô hình. Ngưỡng chọn trên bộ chuyến khác | "Đo rồi thì không bao giờ hỏng"; các khoảng hệ số bao được mọi pack thật |
| Ngưỡng 10% điện áp thay fuel cell quá sớm về khả năng bay, kể cả khi đòi chịu được hỏng một stack | Dùng fuel cell tới mất 30% công suất là an toàn tuyệt đối (chưa có số liệu hỏng đột ngột theo tuổi) |
| Giới hạn hạ cánh tính theo điện trở: khi 11 hệ số cùng đổi, 80% số bộ nằm trong khoảng −25% tới +38% quanh trung vị | "Pin mất X% dung lượng thì phải thay": con số này chênh nhau 5–7 lần tuỳ bộ số đo; "ngưỡng 3,0 V/cell là giới hạn vật lý" (đây là ngưỡng do đề tài đặt) |
| Giữ ấm pin bằng khí thải fuel cell có lợi khi lạnh, theo tính toán | Nó hoạt động tốt trên máy bay thật (chưa thử, chưa tra kỹ tài liệu) |
| Thay lệch nhau rẻ hơn thay cùng lúc 1 / 6 / 0% khi bay mỗi tuần một / mỗi ngày một / mỗi ngày bốn chuyến, nếu fuel cell dừng ở vùng có số đo | Thay lệch nhau luôn là lợi ích lớn, hay luôn không đáng kể (ngoại suy bỏ trần số đo thì là 6 / 16 / 18%) |
| Siêu tụ nâng điện trở pin cho phép rõ rệt khi fuel cell còn mới, không giúp gì khi fuel cell đã già; lắp suốt thì không lợi về tiền ở 15 tới −5 °C, một chuyến mỗi ngày | Siêu tụ vô ích cho mọi UAV; chỉ lắp khi fuel cell vừa thay rồi tháo ra thì có lợi hay không (chưa thử) |
| Sấy pin trước khi bay có lợi rõ khi trời từ 0 °C trở xuống | Sấy pin là đủ khi fuel cell đã già (chỉ thêm 2–4 mΩ, phải giữ ấm suốt chuyến) |
| Fuel cell già đáng kể khi cất kho | Tốc độ già khi vừa bay vừa cất |
| Ngưỡng thay pin tính theo điện trở (28–31 mΩ ở 15 °C) và chi phí mỗi năm gần như không đổi dù pin có hay không có điểm gãy, sạc tới C/5 hay C/40 (mo_hinh §8.7) | Pin dùng được mấy năm: 3,3 hay 7,3 năm tuỳ pack có điểm gãy hay không, mà chưa biết pack Tattu thuộc loại nào |
| Bỏ gió giật ngắn hơn 17 m hoặc 150 m thì kết luận về cách chia tải không đổi (mo_hinh §8.4) | Kết luận đúng cho gió mạnh hơn 19 chuyến đo đã dùng |

## Việc phải xong trước khi viết

1. ~~Đọc trọn Tian et al. 2024~~: đã đọc 23/12/2026 ([Ti24]), đóng góp 3 đã viết lại cho hẹp hơn.
2. Nếu có thiết bị: đo điện trở pack LiHV lúc mới và khi đã dùng (chốt mức 26 / 35 mΩ ứng với bao lâu), đọc điện áp và dòng lúc cất, hạ cánh trong log bay, hoặc đo đường phân cực của một stack hở catốt đã cất lâu.
3. Xin báo giá stack rời và H₂ (hai số ảnh hưởng nhiều nhất tới Hình 7).
4. Tra tài liệu về giữ ấm pin bằng nhiệt thải fuel cell trên UAV trước khi nhận đó là ý mới.
5. ~~Đọc trọn ba bài 34, 35, 36~~: đã đọc 24/12/2026 ([Ti22], [Ya23], [Ti23]). Không bài nào xét nguồn đã già, nên đóng góp 4 vẫn đứng, trong phạm vi các bài đã đọc.
