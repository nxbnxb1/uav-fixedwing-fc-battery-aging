# Kết quả v1.2, thay bằng v1.3 ngày 30/12/2026

Vì sao bỏ: công suất cất, hạ cánh trong v1.2 thấp hơn tài liệu gốc và thiếu đỉnh khi chuyển sang bay bằng; giới hạn đổi công suất fuel cell lấy từ hệ trên xe thay vì từ hãng; khối lượng và giới hạn của siêu tụ, DC/DC theo linh kiện cũ. Xem mo_hinh.md, phần đầu.

Dưới đây là nguyên văn mục 8.4–8.10 của mo_hinh.md bản 1.2. Các tệp `ket_qua/` tương ứng nằm ở commit f074c75.

### 8.4 Nguồn đã già thì chia tải thế nào (`scripts/nc1_chia_tai.py`)

*Tính lại ở v1.2 với giới hạn 24 V của hãng (§5.1). Từ mục này trở đi, khi không ghi tốc độ thì máy bay bay **19 m/s** (1,27 lần tốc độ thất tốc): ở 21 m/s của Q25, nguồn đã già không bay nổi 2 giờ dù chia tải kiểu nào. Bảng đầy đủ của mỗi phép thử nằm trong `ket_qua/nc*.txt`.*

**Ba mức già** dùng xuyên suốt: *mới*; *già vừa* (fuel cell x = 0,6, mất 19% công suất dùng được; pin mất 8% dung lượng); *già* (x = 1,2, mất 37%; pin mất 15%). "Công suất dùng được" là mức lớn nhất mà điện áp mỗi stack còn từ 24 V: 794 / 642 / 500 W trên bus cho cả ba stack. 80% phần già của fuel cell là do cất kho.

**Chi phí mỗi chuyến** = H₂ + phần fuel cell già thêm khi chạy + phần pin già thêm do sạc xả + điện. Cách nào (trừ A, A60) hạ cánh với pin dưới 35% thì cộng thêm lượng H₂ tương ứng phần pin dùng lố. Phần già khi cất kho không tính ở đây. Tiền hao mòn fuel cell chia theo mức già x = 1,7, gần với mức lúc thay ở §8.7 (1,63). Chuyến 2 giờ, 19 m/s, ngày 15 °C, trung bình 6 chuyến gió đo thật.

| Cách bay | Mới | Già vừa | Già |
|---|---|---|---|
| A, bám tải | 4,74 (+79%) | 4,64 (+64%) | 3,90 (+20%) |
| A60, bám tải có lọc | 3,77 (+42%) | 4,21 (+49%) | 3,71 (+14%) |
| B, pin gánh 220 W | 3,79 (+43%) | 3,99 (+41%) | 3,93 (+21%) |
| E, gánh 220 W + lọc | 2,79 (+5%) | 3,02 (+7%) | **3,39 (+4%)** |
| NT, hai mức có trễ | 2,87 (+8%) | 3,24 (+15%) | 3,44 (+6%) |
| ECMS thích nghi | 2,68 (+1%) | 2,85 (+1%) | 3,46 (+6%) |
| **HS, công suất không đổi** | **2,65 (dưới +1%)** | **2,83 (dưới +1%)** | 3,59 (+10%) |
| DP, mốc tối ưu | 2,65 | 2,83 | 3,25 |

Đơn vị USD; trong ngoặc là % đắt hơn mốc tối ưu. Mọi ô đều đạt 6/6 chuyến và không chuyến nào gần hết H₂. Hình: [ket_qua/hinh_3_so_voi_toi_uu.png](ket_qua/hinh_3_so_voi_toi_uu.png).

- **Ở 21 m/s, nguồn đã già thì không cách nào hoàn thành, kể cả mốc tối ưu biết trước tải** (phần 6): cả mười cách đều 0/6, SOC lúc hạ cánh thấp nhất 0,16–0,23. Ba stack chỉ cấp được 500 W trong khi tải khoảng 713 W, pin không đủ bù suốt 2 giờ. Nguồn mới và già vừa thì mọi cách vẫn đạt 6/6.
- **Giữ fuel cell ở một mức công suất không đổi là đủ tốt khi nguồn mới và già vừa:** ngang mốc tối ưu, ngang ECMS mà không cần mô hình trong bộ điều khiển. So với bám tải thì rẻ hơn 44% (mới), 39% (già vừa), 8% (già) với hệ số danh nghĩa; khi mọi hệ số cùng đổi, trung vị là 32%, 28% và 11% (§8.10).
- **Khi nguồn già, HS không phải cách rẻ nhất:** E rẻ hơn HS 6%, ECMS và hai mức có trễ 4%. HS tốn hơn vì quy tắc cho bay bắt chừa 46–47% pin để điện áp lúc hạ còn từ 3,15 V/cell, còn E và ECMS chỉ chừa 35% và hạ cánh ở 3,13 V/cell. Phần đắt hơn này mua lại khoảng dư điện áp, không phải do chia tải kém. HS được chọn vì đơn giản, rẻ nhất khi nguồn mới hoặc già vừa, và giữ được khoảng dư đó khi nguồn đã già.
- Khoảng cách từ HS tới mốc khi già là 7–12% tuỳ giả thiết hao mòn (phần 2). Mốc tối ưu chỉ chừa 35% và không bị ràng buộc bởi ngưỡng điện áp cho bay.
- **Hại do đổi tải là con số chưa chắc nhất** (§6.1). Mô hình danh nghĩa tính 0,22 µV cho mỗi chu kỳ đầy đủ; các số tự tính từ hai bài khác lớn hơn nhiều: 3 µV (đầu trên của [Yo24]), 46 µV (ba cell tốt của [Ph19]) và 164 µV (cả năm cell). USD mỗi chuyến (phần 2):

| | Mới: 0,22 µV | 3 | 46 | 164 | Già: 0,22 µV | 3 | 46 | 164 |
|---|---|---|---|---|---|---|---|---|
| Bám tải | 4,74 | 20,0 | 256 | 903 | 3,90 | 7,7 | 67 | 230 |
| Pin gánh 220 W + lọc 60 s | 2,79 | 4,37 | 29 | 96 | 3,39 | 4,07 | 15 | 43 |
| **HS** | **2,65** | **2,74** | **4,2** | **8,3** | 3,59 | **3,64** | **4,5** | **6,7** |
| Mốc tối ưu | 2,65 | 2,70 | 3,5 | 6,0 | 3,25 | 3,33 | 4,2 | 6,0 |

  Lấy số lớn hơn thì HS càng hơn bám tải và các cách pin gánh đều, và rẻ hơn E cả khi nguồn già. ECMS ở 3–164 µV thì không hoàn thành một phần hoặc toàn bộ số chuyến khi nguồn mới, và 0/6 chuyến khi nguồn già ở 3 µV. Nếu đổi tải gần như vô hại thì HS vẫn rẻ hơn bám tải 26% khi mới, và ngang bám tải khi già.
- **Gió giật ngắn không quyết định kết luận** (`scripts/nc9_tan_so_gio.py`). Theo [Ma18], mô hình chất điểm chỉ nên nhận gió có bước sóng từ 60 c̄ (17 m với máy bay này) hoặc từ 120 l_T (150 m nếu l_T = 1,25 m; ⚪ giả định, không có bản vẽ máy bay). Lọc bỏ phần ngắn hơn rồi bay lại sáu chuyến thì HS rẻ hơn bám tải 44 / 39 / 8% (giữ hết gió), 44 / 39 / 8% (từ 17 m), 41 / 36 / 6% (từ 150 m) ở ba mức già; mọi ô đạt 6/6.
- **Không cần chỉnh thường xuyên** (phần 5). Với hệ số danh nghĩa, chỉnh mỗi 5 phút hay đặt một lần cho cả chuyến chênh nhau dưới 2%. Chỉnh mỗi 30 phút giữ SOC lúc hạ cánh trong khoảng 1 điểm % quanh mức chừa; đặt một lần thì lệch từ −1 tới +6 điểm %. **Điều bắt buộc là chuyến kéo dài quá dự kiến thì phải chỉnh tiếp** (§8.8d). Giữ fuel cell đều cả trong các pha thẳng đứng làm điện áp pin lúc hạ thấp hơn tối đa 0,04 V/cell, đổi lại bớt đổi tải.
- Vì vậy **bản đề xuất, và là bản dùng ở mọi mục sau, là chỉnh mỗi 30 phút, giữ đều suốt chuyến nếu điện áp dự kiến khi làm vậy vẫn đạt ngưỡng; không thì cho fuel cell phát hết sức lúc cất và hạ cánh, và chừa thêm pin nếu vẫn chưa đủ** (§5.5).
- Đổi giới hạn tốc độ đổi công suất từ 0,1 tới 10 lần hầu như không đổi chi phí của HS (phần 3).
- **Độ dài chuyến khác** (19 m/s, 1; 1,5; 2,5 và 3 giờ, 3 chuyến gió mỗi trường hợp, phần 4): HS cách mốc 0–3%. Tới 2,5 giờ thì mọi cách đạt ở mọi mức già; 3 giờ thì nguồn mới và già vừa đạt, nguồn già thì không cách nào đạt, kể cả mốc.

### 8.5 Nguồn đã già thì bay nhanh hay chậm (`scripts/nc2_toc_do_bay.py`, `scripts/nc11_gioi_han_ap.py`)

Ngày 15 °C, trung bình 4 chuyến gió đo thật (§8.4 dùng 6 chuyến nên số cùng ca lệch nhau chút ít). Hành trình dài nhất là trị nhỏ nhất trong 4 chuyến đó.

| HS, chuyến 2 giờ, USD | 17 m/s | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|
| Mới | 2,35 | 2,48 | 2,64 | 2,84 | 3,07 | 3,35 |
| Già vừa | 2,50 | 2,64 | 2,82 | 3,04 | 3,54 | 4,06 |
| Già | 3,05 | 3,34 | 3,57 | 3,72 | **không đạt** | **không đạt** |

| Hành trình dài nhất, giờ (km) | 18 m/s | 19 m/s | 20 m/s | 21 m/s |
|---|---|---|---|---|
| HS, mới | 3,70 (240) | 3,44 (235) | 3,18 (229) | 2,92 (221) |
| HS, già vừa | 3,44 (223) | 3,18 (218) | 2,96 (213) | 2,70 (204) |
| HS, già | 3,11 (201) | 2,88 (197) | 2,37 (170) | **1,77 (134)** |
| Bám tải, mới | 3,59 (233) | 3,33 (228) | 3,07 (221) | 2,81 (212) |
| Bám tải, già vừa | 3,29 (213) | 3,07 (210) | 2,85 (205) | 2,62 (198) |
| Bám tải, già | 3,14 (204) | 2,74 (187) | 2,18 (157) | 1,74 (131) |

Quãng đường tính trong không khí, gió nền bằng 0. Mọi cách đều được bay nốt bằng pin tới SOC 0,30 sau khi gần hết H₂.

- **Khi nguồn đã già, bay chậm lại là điều kiện để hoàn thành nhiệm vụ, không chỉ là cách tiết kiệm.** Bay 21 m/s thì hành trình dài nhất tụt từ 2,92 giờ (mới) xuống 1,77 giờ (già), mất 39%; bay 19 m/s thì từ 3,44 xuống 2,88 giờ, mất 16%. Vì ở 21 m/s nguồn già thiếu công suất, còn ở 19 m/s thì vẫn đủ. Với chuyến 2 giờ, tốc độ lớn nhất còn đạt là 20 m/s.
- **Kết luận ở 21 m/s phụ thuộc vào mức 24 V** (NC11). Hành trình dài nhất của nguồn già, HS:

| Điện áp thấp nhất cho phép của stack | 17 m/s | 18 | 19 | 20 | 21 |
|---|---|---|---|---|---|
| 24 V (hướng dẫn của hãng) | 3,29 | 3,11 | 2,88 | 2,37 | 1,77 |
| 22 V (mức tự ngắt) | 3,29 | 3,11 | 2,88 | 2,62 | 2,40 |
| Bỏ giới hạn (mô hình trước v1.2) | 3,29 | 3,11 | 2,88 | 2,62 | 2,40 |

  Từ 19 m/s trở xuống thì ba mức cho cùng kết quả. Vậy khuyến nghị "nguồn già thì bay 19 m/s hoặc chậm hơn" không phụ thuộc vào việc hiểu 24 V là giới hạn cứng hay không.
- **Chi phí cho cùng 2 giờ, từ 21 xuống 19 m/s:** rẻ hơn 14% khi mới, 20% khi già vừa. Khi già thì không so được vì 21 m/s không đạt.
- **Tính theo cùng quãng đường 151 km khi gió nền bằng 0:** 19 m/s rẻ hơn 4% khi mới, 12% khi già vừa; khi già thì chỉ 17–20 m/s là đạt, giá gần như nhau (3,91–4,00 USD).
- **Với bám tải thì bay chậm không rẻ hơn khi nguồn đã già vừa** (4,65 so với 4,59 USD cho cùng 2 giờ), chỉ kéo dài được thời gian bay.
- HS bay lâu hơn bám tải tối đa 9%; nguồn già ở 18 m/s thì ngang nhau (−1%). Tổng năng lượng mang theo như nhau nên khoảng cách không lớn.
- Tốc độ 19 m/s bằng 1,27 lần tốc độ thất tốc. Giữ trên mức nào là đủ an toàn phải do người vận hành quyết định; cột 17 m/s (1,13 lần) chỉ để thấy xu hướng, không phải khuyến nghị.
- **Phần không mới và phần mới:** tối ưu tốc độ bay cùng việc chia công suất trên UAV cánh bằng đã có khi nguồn còn mới ([Ti24]; [Ti23] còn cho lời giải bay khoảng 15 m/s, sát giới hạn dưới của bài toán đó). Phần thêm ở đây là nguồn **đã già**: giới hạn điện áp của stack làm công suất dùng được giảm nhanh theo tuổi, nên tốc độ bay thành ràng buộc của nhiệm vụ.
- Kết quả dựa trên đường lực cản suy từ một điểm công suất của Q25. Với hệ số Oswald 0,60–0,77 và hiệu suất đẩy 0,60–0,70, nguồn già vẫn đạt 4/4 ở 19 m/s và 0/4 ở 21 m/s trong mọi trường hợp đã thử (phần 3; công suất ở 21 m/s neo theo Q25 nên không đổi theo hai hệ số này).

### 8.6 Pin đã già thì còn cất, hạ cánh được không; chừa pin, sấy, giữ ấm và siêu tụ (`scripts/nc4_cat_ha_canh.py`, `scripts/nc8_pin_nho_sieu_tu.py`)

Giới hạn tính theo **điện trở cả pack** quy về 25 °C, dòng nhỏ, đo đúng cách ở §5.5; pack mới danh nghĩa 12 mΩ. Chuyến 2 giờ, 19 m/s, lặng gió, một lần hạ cánh trừ khi ghi khác. "Fuel cell đã già" là x = 1,2, mất 37% công suất dùng được (§5.1).

**a) Giới hạn của quy tắc cho bay** (điện áp dự kiến ≥ 3,15 V/cell lúc hạ, ≥ 3,20 lúc cất; mức chừa pin tự chọn, trong ngoặc là mức chừa khi sát giới hạn), mΩ:

| Ngoài trời | −10 °C | −5 | 0 | 5 | 10 | 15 |
|---|---|---|---|---|---|---|
| Fuel cell mới | 15 (70%) | 18 (69%) | 22 (65%) | **26** (64%) | 30 (62%) | **35** (59%) |
| Fuel cell đã già | 10 (52%) | 12 (53%) | 16 (54%) | **20** (54%) | 24 (55%) | **29** (55%) |
| Fuel cell mới, sấy pin tới 25 °C trước khi bay | 25 (85%) | 29 (85%) | 34 (85%) | 39 (85%) | 45 (85%) | 48 (79%) |
| Fuel cell đã già, sấy pin | 13 (52%) | 15 (53%) | 19 (53%) | 22 (54%) | 26 (55%) | 31 (55%) |

- **Fuel cell già đi thì pin phải khoẻ hơn:** cùng ở 15 °C, pin 35 mΩ còn bay được với fuel cell mới, nhưng chỉ tới 29 mΩ khi fuel cell đã già. Giới hạn 24 V làm khoảng cách này rộng thêm: trước v1.2 là 33 mΩ (tính ở 21 m/s, chưa giới hạn).
- Fuel cell mới giữ được pin gần đầy suốt chuyến nên pin già vẫn hạ cánh được; fuel cell đã già thì buộc phải xả pin, mức chừa cao nhất giữ được chỉ khoảng 52–55%. Trời càng lạnh càng không nên để hai linh kiện cùng già.
- Fuel cell mới thì chỗ giới hạn là lúc cất cánh (pin lạnh nhất), nên **sấy pin trước khi bay thêm được 11–16 mΩ** (tính từ số chưa làm tròn ở bảng c). Fuel cell đã già thì chỗ giới hạn là lúc hạ, sấy trước chỉ thêm 2–4 mΩ.
- **Các số trên chỉ đủ cho một lần hạ cánh.** Muốn giữ cùng ngưỡng cả khi phải bỏ lần hạ đầu, vọt lên rồi hạ lại:

| Hạ được cả lần hai, cùng ngưỡng cho bay | −10 °C | −5 | 0 | 5 | 10 | 15 |
|---|---|---|---|---|---|---|
| Fuel cell mới, chừa 75% | 11 | 14 | 17 | 20 | 24 | 28 |
| Fuel cell đã già, chừa hết mức | 7 | 9 | 11 | 14 | 17 | 20 |
| Fuel cell đã già, chừa 35% | 6 | 7 | 9 | 12 | 14 | 17 |

  Từ 0 °C trở xuống với fuel cell đã già thì ngay pack mới (12 mΩ) cũng không đạt. Quy tắc ở §5.5 chỉ tính một lần hạ; đưa sẵn lần hạ thứ hai vào quy tắc, xem §8.8e.

**b) So các biện pháp**, điện trở lớn nhất (mΩ) để điện áp còn từ 3,0 V/cell (ngưỡng do đề tài đặt, §5.2; không có phần dư cho sai số), fuel cell đã già, chừa 35% trừ khi ghi khác:

| Ngoài trời | −10 °C | −5 | 0 | 5 | 10 | 15 | 25 |
|---|---|---|---|---|---|---|---|
| **Bay luôn** | 13 | 16 | 20 | **23** | 28 | **33** | 45 |
| **Chừa hết mức fuel cell giữ được (khoảng 55%)** | 14 | 18 | 21 | **26** | 31 | **37** | |
| Lắp siêu tụ 10S2P (kèm DC/DC, đã già) | 14 | 17 | 21 | 25 | 30 | 35 | 48 |
| Sấy tới 25 °C trước khi bay | 16 | 19 | 23 | 26 | 30 | 35 | 45 |
| Sấy và chừa hết mức | 18 | 21 | 25 | 29 | 34 | 39 | |
| Giữ ấm bằng khí thải fuel cell, +10 °C | 18 | 21 | 25 | 29 | 34 | 39 | |
| Sấy, rồi giữ ấm bằng khí thải, +20 °C | 32 | 37 | 42 | 47 | 52 | 51 | |
| Sấy và bọc cách nhiệt (h = 2, 🔵 giả thiết) | 39 | 41 | 43 | 46 | 48 | 51 | 50 |
| *Bay luôn, công suất treo +10%* | 11 | 14 | 17 | 21 | 25 | 29 | 40 |
| *Bay luôn, pin đặt chỗ thoáng gió (h = 18)* | 11 | 13 | 17 | 20 | 25 | 30 | 41 |
| ***Bay luôn, phải bỏ lần hạ đầu rồi hạ lại*** | 10 | 11 | 14 | 16 | 20 | 23 | 31 |

- **Từ 15 °C trở xuống, lạnh đi 5 °C thì điện trở cho phép giảm khoảng 3–5 mΩ.** Pin đang bay tốt ở 15 °C có thể không hạ cánh được ở 5 °C.
- **Chừa nhiều pin hơn là cách đơn giản nhất nhưng tốn H₂, và khi fuel cell đã già thì chừa quá khoảng 55% không thêm được gì** vì fuel cell không giữ nổi.
- **Quy ra dung lượng thì tuỳ bộ số đo.** Bay luôn, 3,0 V/cell, % dung lượng đã mất khi chạm giới hạn:

| Điện trở cell tăng cho mỗi 1% dung lượng mất | −10 °C | −5 | 0 | 5 | 10 | 15 | 25 |
|---|---|---|---|---|---|---|---|
| 3,3% ([DOE], cận dưới) | 6 | 12 | 20 | 30 | > 40 | > 40 | > 40 |
| **9,2% ([Tor], danh nghĩa)** | 2 | 5 | 8 | **12** | 16 | 21 | 33 |
| 13% ([Wg13] cell B) | 2 | 4 | 6 | 9 | 12 | 15 | 23 |
| 23% ([Wg13] cell C) | 1 | 2 | 3 | 5 | 7 | 9 | 14 |

  Vì vậy ngưỡng "thay pin khi mất 20% dung lượng" **không đủ an toàn khi trời mát hoặc lạnh**.
- **Tính theo điện trở thì giới hạn chắc hơn nhiều so với tính theo dung lượng.** Cho 11 hệ số chạy trong khoảng của chúng (100 bộ ngẫu nhiên), phân vị 10 / 50 / 90% khi bay luôn, fuel cell đã già, chừa 35%, 3,0 V/cell:

| | −5 °C | 5 °C | 15 °C |
|---|---|---|---|
| Điện trở pack cho phép, mΩ | 11 / 15 / 20 | 18 / 22 / 27 | 27 / 32 / 38 |
| Quy ra dung lượng mất, % | không / không / 3 | không / 1 / 12 | 1 / 5 / 24 |
| Pack mới đã không đạt | 76% số bộ | 31% số bộ | 1% số bộ |
| Chạm giới hạn trước khi mất 20% dung lượng | 100% số bộ | 100% số bộ | 84% số bộ |

  "Không" là pack mới đã quá giới hạn. **Dưới 0 °C chỉ nên bay khi đã đo điện trở của đúng pack.** Hệ số quyết định là hệ số n của Butler–Volmer (§5.3) và hai năng lượng kích hoạt khi lạnh, tỉ phần chuyển điện tích và công suất treo ở 15 °C.
- **Giữ ấm pin bằng khí thải của fuel cell** (kịch bản, chưa thử thật; khối lượng ống dẫn chưa tính). Ba stack đã già bỏ đi khoảng 585 W nhiệt khi hành trình; dẫn một phần khí thải để không khí quanh pin ấm hơn ngoài trời 10 °C thì pin chỉ nhận khoảng 8–17 W và điện trở cho phép tăng 5–6 mΩ nếu h = 8, 6–10 mΩ nếu h = 18. Ấm hơn nữa mà không sấy trước thì không thêm được vì chỗ giới hạn chuyển sang lúc cất cánh. Chưa tính ngày nóng, độ ẩm khí thải, lực cản ống dẫn. Dùng nhiệt thải fuel cell trên UAV đã được tính cho việc sấy khí nạp của chính fuel cell ([Ja25]); chưa thấy bài nào dùng cho pin, nhưng chưa tìm kỹ.

**c) Siêu tụ chỉ có ích khi fuel cell còn khoẻ mà pin đã già.** Điện trở pack cho phép (mΩ) theo ngưỡng cho bay, mức chừa pin chọn tốt nhất cho từng ô (hàng "2 nhánh" và sấy pin: dò 35–85%, phần 8; các hàng còn lại: 55–75% khi fuel cell mới, 35–75% khi đã già), giới hạn dòng pin chọn tốt nhất riêng cho lúc cất và lúc hạ; mỗi ô có siêu tụ ghi *siêu tụ mới / siêu tụ đã già hết mức*:

| Ngoài trời | −10 °C | −5 | 0 | 5 | 10 | 15 |
|---|---|---|---|---|---|---|
| **Fuel cell mới**, không siêu tụ | 14,7 | 18,0 | 21,6 | 25,9 | 30,3 | 35,5 |
| 1 nhánh (+1,1 kg) | 17,0 / 16,2 | 20,9 / 19,9 | 24,9 / 23,9 | 29,7 / 28,4 | 34,9 / 33,4 | 40,5 / 39,0 |
| **2 nhánh (+1,7 kg)** | 21,4 / 19,1 | 26,1 / 23,4 | 31,3 / 28,0 | **36,8 / 33,2** | 43,2 / 39,0 | **50,1 / 45,1** |
| 3 nhánh (+2,3 kg) | 20,5 / 18,9 | 25,3 / 23,6 | 30,7 / 28,8 | 38,0 / 34,5 | 45,1 / 42,0 | 53,0 / 49,6 |
| 4 nhánh (+2,9 kg) | 22,4 / 20,1 | 28,0 / 24,9 | 34,2 / 30,5 | 40,7 / 37,4 | 47,8 / 44,4 | 56,1 / 52,1 |
| *so sánh: sấy pin tới 25 °C, không siêu tụ* | *25,7* | *30,1* | *34,9* | *40,3* | *46,1* | *47,8* |
| **Fuel cell đã già**, không siêu tụ | 9,3 | 12,2 | 15,5 | 19,5 | 23,9 | 29,1 |
| 1 nhánh | 9,3 / 9,1 | 11,8 / 11,6 | 15,1 / 14,7 | 18,7 / 18,6 | 23,2 / 22,8 | 28,0 / 27,6 |
| **2 nhánh** | 9,5 / 8,9 | 12,2 / 11,6 | 15,3 / 14,7 | **19,1 / 18,4** | 23,9 / 22,6 | **29,0 / 28,0** |
| 3 nhánh | 9,7 / 9,1 | 12,4 / 11,6 | 16,1 / 14,7 | 19,9 / 18,7 | 24,3 / 23,0 | 29,7 / 27,8 |
| 4 nhánh | 10,1 / 8,9 | 13,0 / 11,4 | 16,4 / 14,9 | 20,3 / 18,6 | 24,9 / 22,8 | 30,7 / 27,6 |
| *so sánh: sấy pin tới 25 °C, không siêu tụ* | *12,8* | *15,7* | *18,9* | *22,6* | *26,6* | *31,3* |

- **Fuel cell còn mới: hai nhánh thêm được 7–15 mΩ (siêu tụ mới) hoặc 4–10 mΩ (cuối tuổi thọ).** Chỗ giới hạn lúc đó là đỉnh tải 10 s khi cất cánh, đúng loại đỉnh mà siêu tụ đỡ được. (Hàng 3 nhánh không dò mức chừa 85% nên ở vài ô thấp hơn hàng 2 nhánh.)
- **Fuel cell đã già: siêu tụ không giúp gì, cuối tuổi thọ thì có hại** (hai nhánh: từ −1,3 tới +0,2 mΩ). Chỗ giới hạn là lúc hạ cánh, kéo dài 25–35 s, và khối lượng thêm làm fuel cell không giữ nổi pin đầy: ở 5 °C, đặt mức chừa 65% thì SOC thật lúc hạ là 0,54 khi không có siêu tụ và 0,39 với hai nhánh.
- **Trời lạnh thì sấy pin trước khi bay hơn hai nhánh siêu tụ còn mới khoảng 3–4 mΩ mà không nặng thêm** (từ 10 °C trở xuống); ở 15 °C, fuel cell còn mới, thì siêu tụ hơn khoảng 2 mΩ.
- **Cái giá:** một / hai / ba / bốn nhánh tốn thêm khoảng 7–8 / 11–13 / 15–18 / 20–22% H₂ cho chuyến 2 giờ khi chừa 35% pin (ít hơn nếu chừa nhiều pin hơn: hai nhánh 9% khi chừa 65%, fuel cell mới, 5 °C). Ở 15 °C, nguồn đã già và pin mất 10%, hỏng một stack ở phút 60 thì không siêu tụ và 1–2 nhánh về được, 3–4 nhánh thì không.
- **Mang pin nhỏ hơn rồi dùng siêu tụ bù cũng không lợi** (pin 12–32 Ah, 0–2 nhánh). Pin 24 Ah tốn H₂ hơn 8–11% dù nhẹ hơn; và khi nguồn già thì hỏng một stack ở giữa chuyến là không về được dù ở 15 °C.
- **Về tiền thì lắp siêu tụ suốt không lợi ở 15, 5 và 0 °C** (đắt hơn 5–15% mỗi năm, chưa kể tiền siêu tụ); ở −5 °C hai nhánh còn mới rẻ hơn không làm gì 4%, nhưng sấy pin rẻ hơn 21% (§8.7).

### 8.7 Khi nào thay linh kiện nào (`scripts/nc5_thay_linh_kien.py`, `scripts/nc11_gioi_han_ap.py`, `scripts/nc12_moc_thang.py`)

**Cách tính:** trạng thái là mức già của fuel cell và pin; cứ 10 ngày chọn giữ, thay pin, thay fuel cell hoặc thay cả hai, sao cho tổng chi phí (linh kiện, H₂, mỗi lần dừng thay 100 USD, chiết khấu 5%/năm) nhỏ nhất **và chuyến 2 giờ luôn được cho bay**: chuyến dự kiến qua quy tắc cho bay ở §5.5, và ba chuyến gió đo thật đều hoàn thành. Bay 19 m/s ở 15 °C, cất ở 25 °C, trừ khi ghi khác. Giải bằng quy hoạch động. Số báo cáo là chi phí quy đều mỗi năm, gồm cả bộ đầu tiên. "Trong vùng có số đo" nghĩa là không cho fuel cell già quá x = 1,7 (mức lớn nhất [Zh14] đã đo) **hoặc chạy quá 5165 giờ** ([Vi20]), và pin không quá 20%. Tìm thời điểm thay fuel cell theo chi phí trung bình nhỏ nhất đã có ở [7] §4; phần thêm ở đây là hai linh kiện cùng lúc, ràng buộc còn bay được, và phần già khi cất kho.

HS, 19 m/s, trong vùng có số đo, USD mỗi năm:

| Tần suất | Thay lệch nhau, tối ưu | Luôn thay cả hai một lượt | Ngưỡng thông dụng (FC sụt 10% điện áp ở dòng định mức, pin mất 20%) |
|---|---|---|---|
| 1 chuyến/tuần | **1.854** | 1.935 (+4%) | 6.409 (gấp 3,5) |
| 1 chuyến/ngày | **2.843** | 3.080 (+8%) | 7.465 (gấp 2,6) |
| 4 chuyến/ngày | **7.114** | 7.114 (0%) | 11.107 (gấp 1,6) |

Lịch thay tối ưu:

| Tần suất | Fuel cell | Pin |
|---|---|---|
| 1 chuyến/tuần | sau 4,3 năm, khi mất 48% công suất dùng được | sau 4,3 năm, khi mất 10% dung lượng (pack 22 mΩ) |
| 1 chuyến/ngày | sau 3,6 năm, khi mất 47% | sau 3,2 năm, khi mất 18% (29 mΩ) |
| 4 chuyến/ngày | sau 1,7 năm, khi mất 33% (chạm trần 5165 giờ) | sau 1,7 năm, khi mất 16% (27 mΩ) |

- **Ngưỡng thay fuel cell nay do sức bay quyết định, không còn do hết số đo** (một chuyến mỗi tuần và mỗi ngày): bỏ trần số đo thì lời giải không đổi. Mốc này ứng với công suất dùng được còn **khoảng 420 W trên bus** (mới: 794 W), tức thấp hơn tải hành trình ở 19 m/s khoảng 200 W, là phần pin gánh nổi suốt 2 giờ. Với bốn chuyến mỗi ngày thì vẫn do trần 5165 giờ; bỏ trần thì dùng tới mất 48% và rẻ thêm 13% (ngoại suy).
- **Tốc độ bay quyết định fuel cell dùng được bao lâu** (HS, một chuyến mỗi ngày, NC11):

| Tốc độ | 24 V: USD/năm | thay fuel cell sau | khi còn (W) | 22 V: USD/năm | Bỏ giới hạn: USD/năm |
|---|---|---|---|---|---|
| 17 m/s | 2.610 | 3,8 năm | 405 (hết vùng số đo) | 2.584 | 2.583 |
| 18 m/s | 2.674 | 3,8 năm | 405 (hết vùng số đo) | 2.637 | 2.636 |
| **19 m/s** | **2.843** | **3,6 năm** | **420** | 2.719 | 2.707 |
| 20 m/s | 3.197 | 3,1 năm | 450 | 2.829 | 2.813 |
| 21 m/s | 3.781 | 2,5 năm | 510 | 3.044 | 2.968 |

  Bay 19 thay cho 21 m/s rẻ hơn 30% (mỗi tuần một chuyến), 25% (mỗi ngày) và 9% (bốn chuyến mỗi ngày). Bỏ giới hạn 24 V thì mức này chỉ là 9% (mỗi ngày).
- **Ngưỡng "sụt 10% điện áp" bắt thay fuel cell quá sớm**: lúc đó stack mới mất khoảng 14% công suất dùng được và máy bay vẫn bay được nhiệm vụ. Thay theo khả năng bay được rẻ hơn 1,6–3,5 lần ở giá 6.000 USD mỗi bộ, 1,2–2,7 lần nếu một bộ chỉ 1.500 USD.
- **Thay lệch nhau hay cùng lúc:** thay cùng lúc đắt hơn 4%, 8%, 0% theo tần suất bay. Thay cùng lúc thành tối ưu khi mỗi lần dừng thay tốn rất nhiều (một chuyến mỗi ngày: từ khoảng 1.000 USD trở lên thì chỉ còn chênh 1%). Vậy **"phải thay lệch nhau" không phải là kết luận chung**.
- **Mức già phải đo sau khi đã chạy phục hồi.** Cùng stack đó, vừa lấy ra khỏi kho đo được mất 42% công suất lớn nhất, sau phục hồi 29% ([Zh14]).
- **Đòi máy bay chịu được hỏng một stack ở giữa chuyến** (phút 60, về được với SOC > 0,10 và ≥ 3,0 V/cell, 15 °C): ở 19 m/s chi phí không đổi (dưới 1%); ở 21 m/s thêm 0–2%.
- **Khi bay HS, fuel cell già chủ yếu vì nằm kho:** 97% nếu bay mỗi tuần một chuyến, 85% mỗi ngày một chuyến, 58% mỗi ngày bốn chuyến (bám tải: 93 / 67 / 33%). Bay ít không giữ được fuel cell.
- **Bám tải** đắt hơn HS 4 / 16 / 15% ở 19 m/s (1.933 / 3.299 / 8.154 USD mỗi năm). Gánh cố định 220 W có lọc thì gần bằng HS (từ −0,2 tới +2%).
- **Giá gần như không làm đổi lịch thay fuel cell** (một chuyến mỗi ngày): fuel cell 1.500–8.745 USD, pin 400–1.000 USD, H₂ 10–200 USD/kg, mỗi lần dừng thay 0–1.000 USD đều thay fuel cell khi mất 47%. Pin thay khi mất 13–20% dung lượng (25–32 mΩ): H₂ đắt hoặc pin rẻ thì thay sớm hơn.
- **Lịch thay pin do tốc độ già và điểm gãy của pin, nhiệt độ ngày bay, luật tăng điện trở và cách chừa pin quyết định.** HS, một chuyến mỗi ngày, mọi chuyến đều bay ở nhiệt độ ghi trong bảng, không giữ ấm pin:

| Trường hợp | USD mỗi năm | Thay pin sau | Khi mất dung lượng | Điện trở pack lúc đó |
|---|---|---|---|---|
| 15 °C, luật danh nghĩa (9,2% mỗi 1%) | 2.843 | 3,2 năm | 18% | 29 mΩ |
| 15 °C, điện trở tăng 3,3% mỗi 1% ([DOE]) | 2.818 | 3,5 năm | 20% (trần số đo) | 19 mΩ |
| 15 °C, 13% mỗi 1% ([Wg13] cell B) | 2.874 | 2,9 năm | 13% | 30 mΩ |
| 15 °C, 23% mỗi 1% ([Wg13] cell C) | 3.019 | 1,8 năm | 7% | 30 mΩ |
| 15 °C, pin già do sạc xả nhanh gấp 2,5 | 3.052 | 1,7 năm | 19% | 31 mΩ |
| 15 °C, sạc tới khi dòng còn C/40 (già do sạc xả nhanh gấp 1,22) | 2.873 | 2,7 năm | 16% | 28 mΩ |
| 15 °C, điểm gãy của pin chỉ tính phần sạc xả, hoặc không có điểm gãy | 2.805 | 3,6 năm | 12% | 23 mΩ |
| 30 °C, cất ở 35 °C | 3.329 | 1,8 năm | 19% | 31 mΩ |
| **5 °C** | 2.943 | 3,4 năm | 10% | 22 mΩ |
| 5 °C, luôn chừa 35% | 3.354 | 1,0 năm | 5% | 17 mΩ |
| **0 °C** | 3.390 | 1,6 năm | 6% | 18 mΩ |
| 0 °C, luôn chừa 35% | 5.198 | 0,3 năm | 3% | 15 mΩ |
| **−5 °C** | 4.338 | 0,8 năm | 5% | 17 mΩ |
| −5 °C, luôn chừa 35% | 21.728 | 0,1 năm | 1% | 13 mΩ |
| −5 °C, điện trở tăng 23% mỗi 1% | 7.613 | 0,2 năm | 2% | 18 mΩ |

  - Ở 15 °C, khi pin hết sức bay trước fuel cell thì điện trở lúc thay là 28–31 mΩ dù dung lượng lúc đó từ 7 tới 19%. Khi pin còn khá mà fuel cell đã tới hạn thì lời giải có thể thay pin sớm hơn (22–23 mΩ) để fuel cell già dùng thêm được. Vì vậy nên theo dõi điện trở pin **cùng với** công suất dùng được của fuel cell, không theo dõi dung lượng hay số năm.
  - **Không có điểm gãy** thì pin dùng được 3,6 thay vì 3,2 năm (mỗi ngày một chuyến), 3,3 thay vì 1,7 năm (bốn chuyến), 8,3 thay vì 4,3 năm (mỗi tuần), chi phí chỉ giảm 1–2%. Tuổi thọ trên 5 năm là ngoại suy xa ngoài 8 tháng số đo.
  - **Trời lạnh thì chừa pin theo điện trở làm pin dùng được lâu hơn hẳn:** gấp khoảng 3 lần ở 5 °C, gấp khoảng 5 lần ở 0 °C so với luôn chừa 35%, và rẻ hơn 12% và 35% mỗi năm.
- **HS rẻ hơn bám tải ở cả 16 trường hợp đã thử**, từ 7 tới 19% (một chuyến mỗi ngày).
- **Con số chi phí phụ thuộc nhiều nhất vào giá H₂ và giá fuel cell** (H₂ 10–100 USD/kg: 2.331–4.132 USD mỗi năm; fuel cell 1.500–8.745 USD mỗi bộ: 1.471–3.674). Hệ số già bi quan của fuel cell (vừa lấy ra khỏi kho) cho 3.380 USD mỗi năm và 2,8 năm phải thay; giả sử không già khi cất (trái số đo) thì còn 2.009 USD và 6,7 năm.
- **Trời lạnh thì sấy pin trước khi bay là cách rẻ nhất** (phần 5; HS, một chuyến mỗi ngày, siêu tụ lắp suốt). USD mỗi năm, trong ngoặc là so với không làm gì; dòng dưới là số năm dùng được của pin:

| Bay ở | Không biện pháp | Sấy pin tới 25 °C | Siêu tụ 1 nhánh, đã già | Siêu tụ 2 nhánh, mới / đã già |
|---|---|---|---|---|
| 15 °C | 2.843 | 2.837 (0%) | 3.122 (+10%) | 3.199 / 3.199 (+13%) |
| | pin 3,2 năm | 3,2 | 3,1 | 3,1 / 3,1 |
| 5 °C | 2.943 | 2.892 (−2%) | 3.201 (+9%) | 3.346 / 3.386 (+14 / +15%) |
| | 3,4 | 3,5 | 3,1 | 2,9 / 2,9 |
| 0 °C | 3.390 | **3.048 (−10%)** | 3.570 (+5%) | 3.564 / 3.647 (+5 / +8%) |
| | 1,6 | **3,3** | 1,5 | 2,7 / 1,5 |
| −5 °C | 4.338 | **3.418 (−21%)** | 4.477 (+3%) | 4.153 / 4.367 (−4 / +1%) |
| | 0,8 | **1,6** | 0,9 | 1,2 / 1,2 |

  - Các số này **chưa cộng** tiền cell siêu tụ (khoảng 10–54 USD mỗi năm cho hai nhánh) và tiền DC/DC. Siêu tụ làm fuel cell phải thay sớm hơn 0,4–0,6 năm ở 15 và 5 °C, vì khối lượng thêm làm tải hành trình cao hơn đúng lúc fuel cell sát giới hạn.
  - Chưa thử: chỉ lắp siêu tụ khi fuel cell vừa thay mà pin đã già, rồi tháo ra khi fuel cell già đi; các tần suất bay khác.
- **Siêu tụ (nếu lắp)** thay theo thời gian cất, không theo số chuyến: 4–22 năm khi giữ 2,52 V ở 25 °C, tuỳ dùng số đo của [Ko10] hay luật [Kv15]; ở 40 °C chỉ còn 1,4–5,8 năm (§5.4).
- **Chưa tính:** hỏng đột ngột (thủng màng, đảo cực một cell), nguy cơ này tăng theo tuổi mà chưa có số liệu; công kiểm tra; giá trị còn lại của linh kiện cũ. Phần dư của từng điều kiện được nội suy trên lưới nên các mốc chỉ đúng tới cỡ bước lưới (0,2 theo x; 1,25–2,5% theo dung lượng).

Hình: [ket_qua/hinh_7_thay_linh_kien.png](ket_qua/hinh_7_thay_linh_kien.png).

**Già theo từng tháng** (`scripts/nc12_moc_thang.py`). Dùng từ lúc mọi thứ còn mới, không thay gì, mỗi bước một tháng; cùng điều kiện cho bay như trên. Mỗi ngày một chuyến:

| Tháng | Fuel cell: công suất dùng được (W) | mất | Pin: mất dung lượng | điện trở (mΩ) | Chừa pin | H₂ mỗi chuyến (g) | 2 giờ ở 19 m/s | 2 giờ ở 21 m/s |
|---|---|---|---|---|---|---|---|---|
| 0 | 794 | 0,0% | 0,0% | 12,0 | 35% | 48,5 | đạt | đạt |
| 6 | 727 | 8,4% | 4,0% | 15,9 | 35% | 50,7 | đạt | đạt |
| 12 | 680 | 14,4% | 5,8% | 17,7 | 35% | 52,3 | đạt | đạt |
| 18 | 625 | 21,3% | 7,2% | 19,1 | 35% | 53,9 | đạt | đạt |
| 24 | 573 | 27,8% | 8,4% | 20,3 | 35% | 55,5 | đạt | đạt |
| 30 | 520 | 34,5% | 9,5% | 21,3 | 35% | 57,3 | đạt | **không** |
| 36 | 467 | 41,2% | 13,4% | 25,2 | 39% | 63,0 | đạt | **không** |
| 37 | 458 | 42,2% | 14,5% | 26,3 | 35% | 61,6 | **không** | **không** |

Tháng đầu tiên không còn bay được 2 giờ, và các lần thay theo luật đơn giản (pin: mất 18% hoặc khi thay pin là đủ để bay lại; fuel cell: khi pin còn tốt mà vẫn không bay được):

| Cách dùng | 21 m/s | 19 m/s | Các lần thay trong 60 tháng |
|---|---|---|---|
| 1 chuyến/ngày | 30 | 37 | tháng 37: pin; tháng 45: fuel cell |
| 1 chuyến/tuần | 35 | 50 | tháng 50: fuel cell |
| 4 chuyến/ngày | 20 | 22 | tháng 22: pin; tháng 29: fuel cell; tháng 44: pin; tháng 57: fuel cell |
| 1 chuyến/ngày, hệ số fuel cell bi quan | 23 | 33 | tháng 33: fuel cell; tháng 40: pin |

- Đây là một lần chạy từ lúc mới với luật đơn giản, không phải lời giải rẻ nhất; tuổi thọ trung bình của lời giải rẻ nhất (pin 3,2 năm, fuel cell 3,6 năm khi bay mỗi ngày một chuyến) nằm gần các mốc này.
- Pin mất dung lượng nhanh trong tháng đầu rồi chậm lại, và nhanh trở lại sau điểm gãy khoảng 10% (tháng 33–34 khi bay mỗi ngày). Điểm gãy là siêu tham số (§6.3); số đo cất kho chỉ dài 8 tháng nên các mốc sau đó là ngoại suy.
- Siêu tụ nếu lắp, giữ 2,52 V ở 25 °C: đã dùng 4–25% tuổi thọ sau 12 tháng, 9–50% sau 24, 13–75% sau 36.

### 8.8 Phải đo mức già nào trước chuyến, chừa bao nhiêu pin (`scripts/nc3_chua_pin.py`)

300 chuyến ngẫu nhiên cho mỗi hàng, 19 m/s. Mức già bốc đều: fuel cell x từ 0,2 tới 1,4, pin mất 0–18% dung lượng; mỗi pin một luật tăng điện trở riêng (3,3–23% cho mỗi 1% dung lượng, đều theo thang log) trừ khi ghi khác; gió lấy ngẫu nhiên trong 19 chuyến đo thật; sai số cảm biến ngẫu nhiên. Cách bay và quy tắc cho bay theo §5.5, biên 5%. **Đạt** = SOC ≥ 0,30 lúc bắt đầu hạ cánh và ≥ 3,0 V/cell ở mọi pha.

**a) Mỗi phép đo chặn một kiểu hỏng** (phần 7). Cùng một điều kiện khó cho mọi hàng: 5 °C, chuyến 2,5 giờ, dạng sụt áp của pin và công suất treo thật khác công thức; phép đo nào bị bỏ thì coi linh kiện đó còn mới:

| Đo gì | Bay hết | Đạt | Hỏng vì | Lúc cất cánh dưới 3,0 V/cell |
|---|---|---|---|---|
| **Cả ba** (dung lượng pin, điện trở pin, công suất dùng được của fuel cell) | 172/300 | **171 (99%)** | SOC 1 | 0/172 |
| Bỏ dung lượng pin | 175/300 | 158 (90%) | **SOC 17**, điện áp 2 | 0/175 |
| Bỏ điện trở pin | 287/300 | 206 (72%) | **điện áp 80**, SOC 3 | **28/287** |
| Bỏ công suất fuel cell | 218/300 | 213 (98%) | điện áp 4, SOC 1 | 1/218 |
| Không đo gì | 300/300 | 120 (40%) | SOC 172, điện áp 109 | 31/300 |

- **Điện trở pin là phép đo quan trọng nhất** trong điều kiện này. Bay chậm lại làm chuyến không còn sát giới hạn H₂ (không chuyến nào trong bảng phải tắt fuel cell sớm), nên phép đo công suất fuel cell ít quan trọng hơn khi quyết định **từng chuyến**: bỏ nó thì 98% vẫn đạt. Vẫn phải đo định kỳ, vì đó là số quyết định khi nào thay fuel cell (§8.7).

**b) Ở 15 °C, mọi pin cùng luật tăng điện trở danh nghĩa** (phần 2, 3); "chỉ đo pin" là đo cả dung lượng và điện trở:

| Biết mức già nhờ | 2 giờ: đạt / cho bay | 2,5 giờ: đạt / cho bay (trong 300) |
|---|---|---|
| Biết đúng (lý tưởng) | 290/290 | 273/273 |
| **Đo cả pin và fuel cell (shunt)** | **290/290** | **271/272** |
| Chỉ đo pin | 300/300 | 296/300 (99%) |
| Chỉ đo fuel cell | 123/300 (41%) | 127/298 (43%) |
| Không đo, coi như còn mới | 125/300 (42%) | 131/300 (44%) |
| Không đo, coi như già nhất | từ chối hết | từ chối hết (thật ra 297 chuyến bay được) |
| Đo cả hai, Hall chỉnh điểm 0 trước bay | 287/287 | 271/272 |
| Đo cả hai, Hall không chỉnh | 279/284 (98%) | 256/268 (96%) |

290/290 nghĩa là tỉ lệ đạt ít nhất 98,7% (khoảng tin cậy 95%, Clopper–Pearson). Hình: [ket_qua/hinh_5_can_do_gi.png](ket_qua/hinh_5_can_do_gi.png).

- **Không biết dung lượng pin thì chuyến hụt dự trữ mỗi khi pin đã mất quá khoảng 7%** (biên 5% chỉ che được tới đó). Tỉ lệ "58% số chuyến hỏng" phụ thuộc cách bốc mức già ở trên; mốc 7% thì không.
- **Với chuyến 2 giờ có thể thay phép đo dung lượng bằng biên 15%:** coi pin như mới nhưng chừa thêm 15% thì đạt 300/300, tốn thêm 1,4 g H₂ so với có đo; biên 10% thì chưa đủ (82%).
- **Quy tắc cho bay nghiêng về phía thận trọng:** trong các chuyến bị từ chối ở bảng trên, hầu hết thật ra bay được (10/10 ở 2 giờ, 25/28 ở 2,5 giờ khi đo bằng shunt).

**c) Phải đo điện trở pin, không suy từ dung lượng được** (phần 6). Dạng sụt áp, công suất treo và luật tăng điện trở của từng pin bốc riêng, quy tắc cho bay chỉ biết giá trị danh nghĩa. Chuyến 2 giờ, số chuyến đạt / bay hết trong 300:

| Biết điện trở pin nhờ | 15 °C | 5 °C | −5 °C |
|---|---|---|---|
| Không đo, coi như pin mới | 278/299 (93%) | 221/299 (74%) | 156/275 (57%) |
| Suy từ dung lượng, luật danh nghĩa 9,2% | 279/288 (97%) | 183/194 (94%) | 59/68 (87%) |
| Suy từ dung lượng, luật xấu nhất 23% | 143/143 | 77/78 | 31/36 |
| Đo (±10%), luôn chừa 35% | 222/222 | 114/114 | 12/12 |
| **Đo (±10%), chừa theo điện trở** | **256/256** | **190/190** | **79/80** |
| Như trên, tính lại sau khi cất cánh | 255/255 | 184/184 | 78/78 |
| Đo pin, không đo fuel cell (coi như mới), chừa theo điện trở | 270/270 | 215/218 | 107/111 |

- Mọi chuyến hỏng đều vì điện áp pin xuống dưới 3,0 V/cell. Nếu cứ bay hết 300 chuyến mà không đo thì điện áp xuống dưới 3,0 V/cell **lúc hạ cánh** ở 21 / 78 / 134 chuyến và **lúc cất cánh** ở 6 / 31 / 85 chuyến (15 / 5 / −5 °C).
- **Chừa pin theo điện trở cho bay được nhiều chuyến hơn hẳn luôn chừa 35% mà vẫn an toàn như nhau:** 256 thay vì 222 ở 15 °C, 190 thay vì 114 ở 5 °C, 80 thay vì 12 ở −5 °C. Mức chừa trung bình là 37 / 43 / 55%.
- **Khi đã đo và dùng ngưỡng 3,15 / 3,20 V/cell thì chỉ một trong 526 chuyến hỏng** (ở −5 °C), và không lần cất cánh nào xuống dưới 3,0 V/cell. Cái giá là từ chối oan: 32, 50 và 83 chuyến bị từ chối thật ra bay được.
- **Tính lại sau khi cất cánh** buộc 1 / 6 / 2 chuyến quay xuống; trong bộ thử này không cứu thêm được gì đáng kể, nên chỉ là lớp bảo vệ thêm.
- **Ngưỡng 3,15 / 3,20 được chọn trên một bộ 300 chuyến khác** trước v1.2 (21 m/s, chưa có giới hạn 24 V) và giữ nguyên. Kiểm lại trên bộ đó ở điều kiện mới (phần 8): cặp này đạt hết ở 15 và 5 °C, và 83/84 ở −5 °C.

**d) Chừa bao nhiêu cho gió và cho chuyến kéo dài** (phần 1, 4; chuyến dự kiến 2 giờ, 15 °C, luật điện trở danh nghĩa; gió chỉ tính lúc hành trình):

- **Gió tới mức vừa (Dryden 30 kt) gần như không đòi chừa thêm pin** khi biết đúng mức già: với biên 5%, HS đạt 290/290 trong gió đo thật và trong Dryden 10–20 kt, 289/290 ở 30 kt. SOC lúc hạ hụt so với mức chừa nhiều nhất 1,6 điểm % trong gió đo thật; ở 30 kt thì 99% số chuyến hụt không quá 8 điểm %, nhiều nhất 11,5 (trước v1.2: 4 và 7). Có thể vì fuel cell đã già không còn công suất dư để bù; phép thử chưa tách theo mức già. Chưa thử mức mạnh (45 kt), và chưa thử gộp sai số cảm biến với Dryden 20–30 kt.
- **Chuyến kéo dài hơn dự kiến** (có đo, tiếp tục chỉnh công suất sau giờ dự kiến): biên 5% mà chuyến dài thêm 10% thì 92% đạt, dài thêm 20% thì 81%; biên 10% thì 100% và 97%; biên 15% thì đạt hết. Nếu đặt công suất xong rồi giữ nguyên khi quá giờ thì chỉ còn 57% và 17% (biên 5%). Mỗi 5 điểm % biên tốn thêm khoảng 2 g H₂.

**e) Tính sẵn cho lần hạ cánh thứ hai** (`scripts/nc10_ha_lan_hai.py`). Cùng 300 chuyến ngẫu nhiên của bảng c, chuyến 2 giờ, cùng hai ngưỡng 3,15 và 3,20 V/cell. Phải bỏ lần hạ đầu: vọt lên 10 s (lực nâng 1,25 lần trọng lượng), treo 10 s, hạ lại từ 30 m.

| Đạt / được cho bay | 15 °C | 5 °C | −5 °C |
|---|---|---|---|
| Kế hoạch một lần hạ, hạ được ngay (như bảng c) | 256/256 | 190/190 | 79/80 |
| **Kế hoạch một lần hạ, phải hạ lại** | **212/256 (83%)** | **152/190 (80%)** | **57/80 (71%)** |
| Kế hoạch tính cả lần hạ thứ hai, hạ được ngay | 213/213 | 148/148 | 56/56 |
| **Kế hoạch tính cả lần hạ thứ hai, phải hạ lại** | **213/213** | **148/148** | **55/56** |
| Mức chừa trung bình: một lần / hai lần hạ | 37 / 46% | 43 / 62% | 55 / 78% |
| H₂ tốn thêm khi tính cả lần hạ thứ hai (chuyến mà cả hai kế hoạch đều cho bay) | 9% | 21% | 23% |

- **Lập kế hoạch cho một lần hạ mà phải hạ lại thì 17–29% số chuyến hỏng**, tất cả do điện áp. Tính sẵn lần hạ thứ hai thì chỉ còn 1 trong 417 chuyến hỏng.
- **Cái giá:** số chuyến được cho bay giảm 17% ở 15 °C, 22% ở 5 °C và 30% ở −5 °C, kèm phần H₂ tốn thêm ở bảng. Quy tắc mặc định trong đề tài vẫn tính một lần hạ, nên mọi bảng khác ở §8.8 chỉ đúng khi hạ được ngay.

### 8.9 Hỏng một stack giữa chuyến (`scripts/nc6_su_co.py`)

Mất một trong ba stack ở phút 60 của chuyến 2 giờ rồi quay về ngay, 15 °C. SOC lúc bắt đầu hạ cánh, xấu nhất trong 3 chuyến gió:

| | Bám tải 19 m/s | HS 19 m/s | HS 21 m/s |
|---|---|---|---|
| Mới | 0,70 | 0,44 | 0,36 |
| Già vừa | 0,53 | 0,32 | 0,21 |
| Già | 0,22 | 0,22 | **không về được** |

- **Ở 19 m/s mọi trường hợp đều về và hạ cánh được** theo ngưỡng khẩn cấp tự đặt (SOC ≥ 0,10 và ≥ 3,0 V/cell). Nguồn đã già thì chỉ còn 3,06 V/cell lúc hạ; phần dư 0,06 V/cell này cùng cỡ với sai lệch do pin và công suất treo thật khác công thức (§8.8c), nên chưa coi là chắc về được.
- **Ở 21 m/s, nguồn đã già mà hỏng một stack từ phút 60 trở đi thì không về được.** Hỏng ở phút 30 hoặc 45 thì còn về được vì quãng về ngắn. Đây là thêm một lý do phải bay chậm lại khi nguồn đã già.
- Khi mới và già vừa, HS về với ít pin hơn bám tải: đó là cái giá của việc dùng pin đều suốt chuyến. Khi đã già thì hai cách như nhau.
- **Trời lạnh hoặc pin già hơn nữa thì có thể không về được** kể cả ở 19 m/s (`nc8_pin_nho_sieu_tu.txt`, fuel cell x = 1,2, lặng gió): 5 °C, pin mất 10%: 2,97 V/cell, không; 15 °C, pin mất 10%: 3,13, về được; 15 °C, pin mất 20%: 2,87, không. **Quy tắc cho bay chưa tính tới việc hỏng một stack.** Hai ca "không" này đều đã dưới ngưỡng cho bay 3,15 V/cell khi hạ bình thường.

### 8.10 Kết luận có đứng vững không (`scripts/nc7_do_nhay.py`)

300 bộ, mỗi bộ đổi cùng lúc 30 hệ số chưa chắc chắn (khí động, công suất treo, fuel cell kể cả giới hạn điện áp 22–24 V, pin, lão hoá, giá); điện trở pack lúc mới 9,5–29 mΩ. Mỗi kết luận được tính lại cho từng bộ, chuyến 2 giờ, 15 °C, gió đo thật:

| Kết luận | Mới | Già vừa | Già |
|---|---|---|---|
| HS rẻ hơn bám tải, 19 m/s | 300/300 bộ; trung vị −32% (−78 tới −17) | 300/300; −28% (−69 tới −12) | 276/300; **−11% (−44 tới +1)** |
| ... chỉ tính các bộ mà cả hai cùng hoàn thành chuyến | 300/300; −32% | 153/153; −27% | 48/55; −12% |
| HS bay 19 m/s rẻ hơn bay 21 m/s | 300/300; −15% (−18 tới −8) | 296/300; −20% (−25 tới −13) | 300/300; −15% (−23 tới −8) |
| Còn bay được 2 giờ: bám tải 19 / HS 19 / HS 21 m/s | 100 / 100 / 100% số bộ | 62 / 51 / 50% | 27 / 19 / **9%** |

Trong ngoặc: phân vị 5 và 95%. Không bộ nào phải tắt fuel cell sớm vì gần hết H₂, trừ khoảng 1% khi bám tải với nguồn già vừa.

- **Chắc:** nguồn mới và già vừa thì HS rẻ hơn hẳn bám tải; HS ở 19 m/s rẻ hơn 21 m/s ở mọi mức già; khi nguồn đã già, bay 19 m/s làm số bộ còn bay được gấp khoảng hai lần so với 21 m/s.
- **Không chắc:** khi nguồn đã già, HS chỉ hơn bám tải khoảng 11%, và 8% số bộ thì không hơn. **HS không làm máy bay bay được trong nhiều trường hợp hơn bám tải; ở 19 m/s còn ít hơn** (19 so với 27% số bộ khi già), vì bám tải giữ pin đầy hơn nên điện áp lúc hạ cánh cao hơn khi pack có điện trở cao: trong cả 57 trường hợp chỉ bám tải bay được (32 khi già vừa, 25 khi già), nó hạ cánh với pin đầy hơn, trung vị 85 so với 35% và 62 so với 35% (tính từ `so_lieu_hinh.py` phần 4). Pack có điện trở quá giới hạn thì quy tắc cho bay sẽ từ chối; lúc đó thay hoặc sấy pin, hoặc bám tải để giữ pin đầy.
- Hệ số chi phối mức chênh giữa HS và bám tải: mức hại do đổi tải (mạnh nhất ở mọi mức già); khi nguồn đã già thì tới **giới hạn điện áp của stack** (22 hay 24 V) và công suất quạt.
- **Pin mất 8% hay 15% dung lượng còn bay được không thì không nói trước được:** 49% số bộ hệ số cho thấy nguồn già vừa đã không bay được ở 19 m/s, 15 °C, và 81% số bộ với nguồn già. Hệ số quyết định đều là điện trở pin. Đây là lý do phải đo điện trở của đúng pack đang dùng (§8.6, §8.8), không phải là kết luận rằng pin già thì không bay được.
- **Mức hại do đổi tải** là chỗ yếu nhất về số liệu. Chi phí của HS ít phụ thuộc hệ số này: thêm 3% khi mới và 1% khi già ở mức 3 µV (bám tải tăng gấp 4,2 và 2,0 lần, §8.4), nhưng ở mức 46–164 µV ([Ph19], stack làm mát bằng chất lỏng) thì cũng tăng 1,6–3,1 lần khi mới và 1,2–1,9 lần khi già. 300 bộ ở đây chỉ quét tới 3 µV.

