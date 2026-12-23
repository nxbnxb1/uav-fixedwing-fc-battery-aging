# Kết quả trước v1.0 (mục 8.6–8.23 cũ của mo_hinh.md)

> **Đừng dùng các số ở đây.** Chúng tính bằng mô hình có lỗi, xem [GHI_CHU.md](GHI_CHU.md). Giữ lại để biết đã thử gì. Kết quả hiện hành ở `mo_hinh.md` §8.

### 8.6 Kết quả chạy đầu tiên ([ket_qua/](ket_qua/))

- **Fig. 5 và kiểm tra H₂ tái tạo đúng** các số ở §4 và §8.2 (khởi động +0,1%, cất cánh −6,1%, hạ cánh −4,0%; 9,03 A, 153 phút).
- **Nhiệm vụ 3 h không khả thi với tham số danh nghĩa** (EMS bám tải): H₂ hết ở phút 138, SOC cuối 0,22 < SOC_min 0,30.
  - Nếu bỏ P_aux,fc và điện tử như Q25: H₂ hết ở phút 153, SOC cuối 0,48, khả thi.
  - Như vậy kết quả "3 h" của Q25 phụ thuộc vào việc bỏ qua phụ tải. Đây là điểm cần ghi rõ khi so sánh.
- **Điểm hành trình nằm ngay ngưỡng tải cao 0,8·P_max:** công suất net mỗi stack là 246 W (0,82) khi có phụ tải, và 230 W (0,77) khi không có.
  - Lão hoá mỗi nhiệm vụ nhảy từ 23 lên 37 µV/cell chỉ vì vượt ngưỡng. EMS có thể khai thác điểm này (đẩy một phần công suất sang pin để FC ở dưới ngưỡng).
  - Đồng thời đây là hệ quả của mô hình ngưỡng cứng; khi viết bài cần nêu và kiểm tra độ nhạy theo ngưỡng.
- **Độ nhạy một biến** (hành trình 2 h, [ket_qua/do_nhay_2h.txt](ket_qua/do_nhay_2h.txt)):
  - Tuổi thọ do FC quyết định (khoảng 1750 nhiệm vụ); pin chưa chạm EoL.
  - Ảnh hưởng lớn nhất: k_env (1050 nhiệm vụ ở 1,72) và v_ss (2900 nhiệm vụ ở 0,164).
  - e, η_tot, γ không đổi gì ở hành trình ổn định mực nước biển, đúng như §3 dự đoán. v_mid và dạng v_chg cũng gần như không ảnh hưởng, vì EMS bám tải giữ FC ở vùng cao và công suất hành trình phẳng.
  - Khi có rối (u₂₀ = 15–45 kt ở 200 m), số hạng chuyển tải tăng lên 6–9 µV/nhiệm vụ 30 phút. Như vậy hệ số chuyển tải chỉ quan trọng khi có rối hoặc khi EMS cho FC dao động.

### 8.7 Kết quả mô hình nhiệt pin (v0.4, [ket_qua/nhiet_pin.txt](ket_qua/nhiet_pin.txt), [nhiet_pin.png](ket_qua/nhiet_pin.png))

Cách ghép vào code (🟡):
- Nhiệt độ pack tích phân Euler cùng bước dt của nhiệm vụ. Lúc cất cánh pack bằng nhiệt độ môi trường ISA ở mặt đất (+ dT ngày nóng/lạnh, + `batt.dT0`). Giả thiết pack nguội hẳn giữa hai chuyến (hằng số thời gian khoảng 1,4 h).
- Điện trở dùng trong mô hình R-int là R(T) nhân với phần tăng do lão hoá: R = R0·(1 + R_inc)·f(T).
- Lão hoá [CA15] cần một nhiệt độ cho mỗi nhiệm vụ. Dùng **nhiệt độ tương đương Arrhenius** có trọng số theo throughput |I|·dt, tính riêng cho mất dung lượng (E_S) và tăng điện trở (E_R). Với R_inc (tuyến tính theo Ah) cách này đúng; với S_loss (mũ 0,48) là gần đúng.
- Lưu ý: so với v0.3, pin mặc định không còn ở 25 °C mà ở nhiệt độ ISA (15 °C ở mực nước biển). Lão hoá pin danh nghĩa vì thế chậm hơn v0.3.

Kết quả (EMS bám tải; lão hoá sau 100 nhiệm vụ; "so với đẳng nhiệt" là so với pin giữ ở nhiệt độ môi trường lúc cất cánh). Cập nhật v0.4.1 sau khi kẹp SOC_min:

| Trường hợp | T_max | T_cuối | Mất dung lượng sau 100 nhiệm vụ (so với đẳng nhiệt) | Tăng điện trở sau 100 nhiệm vụ (so với đẳng nhiệt) |
|---|---|---|---|---|
| 2 h, ngày chuẩn (15 °C), h = 8 | 18,3 °C | 15,8 °C | 0,52% (+7%) | 0,046% (+18%) |
| 3 h (hết H₂ ở phút 138, pin gánh phần cuối) | 25,2 °C | 25,2 °C | 1,74% (+21%) | 0,51% (+57%) |
| 2 h, ngày nóng +15 K | 31,8 °C | 30,5 °C | 0,80% (+2%) | 0,13% (+5%) |
| 2 h, gió cưỡng bức h = 48 | 18,2 °C | 15,1 °C | 0,52% (+7%) | 0,046% (+18%) |
| 2 h, dU/dT = −1 mV/K (đầu nhiệt thuận nghịch lớn nhất) | 21,2 °C | 16,7 °C | 0,54% (+12%) | 0,051% (+31%) |

- So với bản v0.4: tỉ lệ "so với đẳng nhiệt" gần như giữ nguyên, nhưng **giá trị tuyệt đối ở các nhiệm vụ 2 h giảm mạnh** (tăng điện trở sau 100 nhiệm vụ từ 7,85% xuống 0,046%; mất dung lượng từ 3,0% xuống 0,52%). Nhiệm vụ 3 h không đổi vì SOC_min = 0,21 đã ở dưới miền và được kẹp ở 0,25 từ trước.
- Kết luận về nhiệt độ pin (T_max, T_cuối) không đổi.

Nhận xét:
- Pha VTOL làm pack nóng thêm khoảng 3 K trong khoảng 2 phút, khớp ước lượng §5.3 (3–5 K). Sau đó pack nguội chậm suốt hành trình vì FC gánh hết tải.
- Khi hết H₂, pin gánh hành trình khoảng 33 A, pack nóng thêm khoảng 10 K trong 45 phút. Lúc này SOC đã thấp, nên đây là chỗ nhiệt và lão hoá tác động mạnh nhất.
- Ngày nóng chỉ nóng thêm khoảng 1,8 K (so với 3,3 K ngày chuẩn), vì R(T) giảm khi pin nóng: đúng hiệu ứng ngược chiều nêu ở §5.3.
- h = 48 hầu như không đổi đỉnh nhiệt VTOL (pha này gần như đoạn nhiệt) mà chỉ làm pack nguội nhanh hơn. Nhắc lại hạn chế số Biot: với h = 48, lõi pack nóng hơn kết quả của mô hình một khối.
- Độ nhạy một biến 2 h ([ket_qua/do_nhay_2h.txt](ket_qua/do_nhay_2h.txt)): các siêu tham số nhiệt không đổi tuổi thọ, vì ở nhiệm vụ 2 h FC chạm EoL trước pin (khoảng 1750 nhiệm vụ). Mô hình nhiệt chỉ có ý nghĩa với các nhiệm vụ mà pin gánh nhiều (nhiệm vụ dài, H₂ ít, hoặc EMS đẩy tải sang pin để bảo vệ FC).

### 8.8 Bay thử ở các mức lão hoá cho sẵn (v0.4.2, [ket_qua/bay_thu_lao_hoa.txt](ket_qua/bay_thu_lao_hoa.txt), [bay_thu_lao_hoa.png](ket_qua/bay_thu_lao_hoa.png))

Mục đích: xem mô hình ghép (khí động + FC + pin + nhiệt) phản ứng thế nào khi nguồn đã già, trước khi có mô hình lão hoá đúng linh kiện. Mức lão hoá được **đặt thẳng** (FC: 0–150% của ΔV_EoL = 59,5 mV/cell; pin: mất 0–20% dung lượng, điện trở tăng 0–100%), không chạy hàng nghìn nhiệm vụ. EMS bám tải. **Đây chưa phải kiểm chứng với số đo**: chỉ kiểm tra tính hợp lý và tìm điểm yếu của mô hình.

Sửa kèm trong code (🟡):
- v_oc(SOC) kẹp SOC về [0, 1]; trước đây SOC âm làm hàm mũ của [CR06] nổ ra điện áp vô nghĩa.
- Kết quả nhiệm vụ thêm `t_bat_empty_s` (thời gian pin đã cạn mà vẫn phải xả) và `V_bat_min`.

Kết quả chính (nhiệm vụ 2 h, ngày chuẩn 15 °C, trừ khi ghi khác):

| Trạng thái | P_max mỗi stack | H₂ dùng | Điện áp pin thấp nhất | Đánh giá |
|---|---|---|---|---|
| Mới | 279 W | 91,9 g | 3,51 V/cell | đạt |
| FC 50% EoL | 265 W | 98,5 g (+7%) | 3,50 | đạt |
| FC 100% EoL | 250 W | hết 104 g ở phút 118 | 3,49 | **hết H₂** |
| Pin mất 20% dung lượng | 279 W | 91,9 g | 3,50 (5,9C) | đạt |
| Pin điện trở ×2 | 279 W | 91,9 g | **2,60** (6,4C) | điện áp quá thấp lúc cất cánh |
| Pin điện trở ×2, ngày nóng +15 K | 279 W | 90,0 g | 3,42 | đạt |

Nhận xét:
1. **FC già làm tốn H₂, không chỉ giảm công suất.** Điện áp cell thấp hơn thì cần dòng lớn hơn cho cùng công suất, mà H₂ tỉ lệ với dòng. Ở 100% EoL (sụt 10% điện áp) nhiệm vụ 2 h hết H₂ ở phút 118. Như vậy với nhiệm vụ này, "hết tuổi thọ theo nhiệm vụ" của FC đến **trước** ngưỡng 10% điện áp. Đây là ví dụ cụ thể cho việc nên định nghĩa EoL theo nhiệm vụ (câu hỏi "khi nào thay").
2. **Biên công suất FC ở hành trình rất mỏng.** Hành trình cần khoảng 246 W net mỗi stack; P_max giảm từ 279 W (mới) xuống 250 W (100% EoL) và 236 W (150% EoL). Từ khoảng 100% EoL, pin bắt đầu phải gánh phần thiếu ngay cả khi bay bằng.
3. **Điện trở pin là thứ giới hạn pha VTOL, nhất là khi lạnh.** Điện trở ×2 ở 15 °C làm điện áp tụt xuống 2,6 V/cell khi cất cánh, gần điểm công suất cực đại của pin (V ≈ V_oc/2). Cùng mức lão hoá đó nhưng ngày nóng +15 K thì vẫn đạt (3,42 V/cell), vì R(T) giảm khi nóng (§5.3). Mất dung lượng 20% thì gần như không ảnh hưởng nhiệm vụ 2 h.
   - Kết quả này nhạy với f_ct (🔵 0,25–0,8): ở 15 °C, hệ số R(T) là khoảng 1,6 với f_ct = 0,36.
   - ⚪ Chưa có điện áp cắt có nguồn cho pack Tattu HV; mốc 3,0 V/cell trong bảng chỉ để đánh dấu.
4. **Hành trình 1000 m hết H₂ ngay cả khi mới** (phút 133), vì thêm pha leo và mật độ không khí thấp. Nhiệm vụ 2 h ở độ cao cần ít H₂ hơn hoặc hành trình ngắn hơn.
5. **Nhiệm vụ 3 h vốn đã không khả thi** (§8.6); khi FC hoặc pin già, pin cạn hẳn 1–21 phút trước khi hạ cánh.

Điểm yếu của mô hình lộ ra:
- Chưa có điện áp cắt của pin và giới hạn dòng của ESC, nên "pin không cấp đủ" chỉ xảy ra ở điểm công suất cực đại lý thuyết. Cần datasheet hoặc số đo.
- Mức lão hoá đặt thẳng giả định FC và pin già độc lập; thực tế chúng già cùng lúc và ảnh hưởng nhau (FC già → pin gánh nhiều hơn → pin già nhanh hơn).
- Mọi kết luận về "bao lâu thì tới mức này" còn phụ thuộc mô hình lão hoá chưa đúng linh kiện (issue #1, mục mở #10).

### 8.9 So mô hình lão hoá CA15 và Chen/Pei với số đo (v0.4.3, đính chính ở v0.7)

So bằng các bài đã đọc toàn văn trong đợt 21/12/2026 ([ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md), mục "Đợt đọc 21/12/2026"). Không có bài nào đo đúng linh kiện của mình, nên đây là so **cùng loại gần nhất**, chỉ để biết mô hình lệch về phía nào và cỡ bao nhiêu.

**Pin ([CA15] so với cell graphite/LCO dạng túi, chu kỳ đầy 100% DoD, 25 °C):**

| | Mô hình [CA15] (Ratio 0 / 0,5 / 1) | Số đo |
|---|---|---|
| Mất dung lượng sau 500 chu kỳ | 1,6% / … / 6,7% | 5,7–7,1% ([DOE], 1C, 4,4 V); 3,7% ([Tor], 1C, 4,2 V) |
| Tăng điện trở sau 500 chu kỳ | 8,6% | khoảng 18–26% ([DOE], cận dưới) |
| Số chu kỳ đến khi mất 20% | khoảng 91.000 / 7.000 / 4.900 | khoảng 1.100 ([Tor], sau điểm gãy); knee ở chu kỳ 974 khi 25 °C ([Di19], cell 4,4 V, 0,7C); hãng Tattu ghi "ít nhất 150" đến ">500" chu kỳ (không ghi điều kiện) |

- Cách tính: Ah_n = 2 × 15 Ah mỗi chu kỳ đầy (sạc + xả), SOC_min kẹp ở 0,25, T = 25 °C, CR_eq = 0.
- **Đính chính 22/12/2026.** Bản trước kết luận [CA15] thấp hơn thực tế 4–5 lần. Kết luận đó chỉ dựa trên một bài (chưa đọc trọn, nay đã gỡ) và **không đúng nói chung**. Hai bộ dữ liệu lớn hơn (§6.3) cho thấy cell LCO dạng túi ở 25 °C chỉ mất khoảng 4–5% sau 300 chu kỳ ([DOE], 48 cell) hoặc 1,9% ([Tor]), nằm trong khoảng của [CA15].
- Chỗ [CA15] thật sự sai cho pin của mình:
  1. Điện trở tăng chậm hơn thực tế khoảng 3 lần: [DOE] ở 25 °C, 1C tăng khoảng 25% sau 600 chu kỳ, [CA15] cho khoảng 9% sau 500 chu kỳ.
  2. Không có phần lão hoá khi cất giữ, trong khi đó lại là phần lớn nhất với UAV (§8.12).
  3. Không có điểm gãy cuối đời.
- Từ v0.7 mô hình mặc định là §6.3. Kết quả ở §8.6–8.7 vẫn là của [CA15], giữ để đối chiếu.

**Fuel cell (Chen/Pei, stack 10 kW, so với stack nhỏ):**

| | Mô hình hiện tại | Số đo |
|---|---|---|
| Chạy không tải (mô hình) so với giữ ở OCV (số đo) | v_low = 8,662 µV/h mỗi cell (đo ở 10 mA/cm², ≤ 0,9 V/cell) | 17 µV/h (cell đơn cathode kín 35 °C, không ngắn mạch); **93 µV/h** khi có xung ngắn mạch kiểu Horizon ([Tg20]) |
| Horizon H-100 hở catốt, khoảng 280 h và 60 lần bật/tắt không purge N₂ | 1,1–3,6 mV/cell (6% ngưỡng EoL 59,5 mV) | stack **không còn đạt 60 W** sau thêm khoảng 20 h; cell 1–2 về 0 V khi trên 2,5 A ([SG14]) |

- **Số đo trên stack của UAV thật** ([HNEI10], đọc toàn văn phần liên quan): hai stack 36 cell, 500 W của UAV Ion Tiger, anode kín có purge, **làm mát bằng nước, khí có làm ẩm**. Một stack bám tải theo dữ liệu bay thật 24 h (0,05–593 W) trong 307 h, một stack chạy đều (pin gánh dao động) trong 300 h. Đường phân cực của cả hai không đổi trong sai số đo; phổ trở kháng cho thấy xúc tác catốt của stack bám tải bắt đầu suy giảm, stack chạy đều ít hơn hẳn. Mô hình của mình cho vài mV/cell sau 300 h, phù hợp với "không thấy được".
- Vậy hai stack nhỏ cho hai kết cục trái ngược sau khoảng 300 h: được vận hành đúng cách thì gần như không đổi, còn bật/tắt không kiểm soát ở stack hở catốt ([SG14]) thì hỏng. **Cách bật/tắt và làm ẩm quan trọng hơn số giờ chạy.**
- **Đính chính (v0.8):** với hệ hở catốt được điều khiển đúng, mô hình Chen/Pei (k = 1) **cùng cỡ** với số đo dài nhất hiện có nhưng hơi cao ([Vi20]: 67 mV, suy ra từ 13 µV/cell/h × 5165 h, gồm cả cú sụt do ngắt khẩn cấp; mô hình 70 mV nếu coi cả phép thử ở 20 °C, khoảng 80 mV nếu áp f_T cho 1000 h ở 30 °C). Trước cú ngắt: khoảng 54 mV theo bài (11 µV/cell/h × khoảng 4950 h, giờ đọc trên Fig. 5), mô hình 67 mV (có f_T: 77 mV). Nó sai nhiều khi bật/tắt không kiểm soát (thấp hơn khoảng 5–8 lần so với [Yo24]) và khi cất kho (không có phần này, trong khi [Pa21] mất 73 mV/cell trong 2 năm, [Zh14] mất 125–187 mV/cell trong 4,5 năm). Bảng đầy đủ: [ket_qua/kiem_lao_hoa_fc_sieu_tu.txt](ket_qua/kiem_lao_hoa_fc_sieu_tu.txt).
- **Mô hình FC quá lạc quan cho stack hở catốt nhỏ bật/tắt không kiểm soát**, và tiêu chí hết tuổi thọ theo sụt áp trung bình không thấy được hỏng cục bộ ở cell đầu stack ([SG14], [Yo24]). Số đo của [SG14] gồm cả điều kiện phòng thí nghiệm thay đổi và khoảng 20 tháng lắp ở trạm trình diễn (chỉ chạy khoảng 20 h), nên chỉ so được về chiều hướng.
- Còn thiếu: số đo trên đúng stack 300 W, 40 cell, và tốc độ già khi cất kho với nhiều hơn một stack.

**Siêu tụ:** luật Eyring (§5.4); bộ số fit trên 23 thử nghiệm là θ₀ = 7,7 K, V₀ = 89 mV, 1470 h ở 2,7 V / 65 °C ([Kv15] Table II), cùng cỡ với datasheet Maxwell (1500 h ở 2,7 V / 65 °C). Có thêm số đo trên **đúng cell BCAP0350** ([Hahn], đọc toàn văn): dòng rò tăng 1,7–2,4 lần mỗi 10 °C và 1,5–2 lần mỗi 0,1 V, tức θ₀ = 7,9–13,1 K và V₀ = 0,100–0,171 V. **Đính chính (v0.8):** bản trước nói dùng [Kv15] là thiên về an toàn; điều đó không đúng. So với 8 điểm đo tuổi thọ trên BCAP0350 ([Ko10] Fig. 9, 30–85 °C, 2,5–3,5 V), [Kv15] lệch từ 0,6 đến 2,5 lần, trung bình lạc quan hơn 1,2 lần: khớp chấp nhận được. Nhưng khi ngoại suy về điều kiện dùng thật (2,52 V, 25 °C) thì [Kv15] cho 22 năm, còn bộ hệ số khớp riêng theo [Ko10] cho khoảng 6 năm. Vậy tuổi thọ siêu tụ của mình là **6–22 năm**. [Ko10] thử đời cell định mức 2,5 V; [Kv15] có thể đã dùng một phần số liệu này nên phép so không hoàn toàn độc lập.

### 8.10 Giá linh kiện (tra ngày 21/12/2026, phục vụ bài toán khi nào thay linh kiện nào)

| Linh kiện | Giá | Nguồn | Ghi chú |
|---|---|---|---|
| Stack Horizon H-300 (300 W, hở catốt) trọn bộ: stack + bộ điều khiển + van | **2.915 USD** mỗi bộ (3 bộ: 8.745 USD) | fuelcellstore.com, SKU 82132007 (kiểm lại) | Hãng chỉ báo giá theo yêu cầu. **Không tìm được giá stack/MEA thay riêng**; dùng giá trọn bộ là giả thiết. Stack của Q25 không phải H-300 (số cell khác); chỉ dùng làm mức giá tham khảo |
| Stack làm mát khí 100–500 W, giá niêm yết theo cái | **2.000 USD** (1–99 cái), 1.500 USD (100–999 cái) | Hefei Sinopower, made-in-china.com, HF-FCS100/200/300/500 (mở trang 22/12/2026) | Một giá chung cho cả dải công suất, giá thật phải hỏi hãng; không ghi số cell. Dùng làm giá stack rời |
| Horizon H-300 trọn bộ, nơi bán khác | 2.354,95 USD | robotixeducation.com (mở trang 22/12/2026) | 60 cell, stack 3 kg và bộ điều khiển 0,4 kg. Stack của [Q25] có **40 cell**, vậy **không phải** H-300 |
| Pack Tattu 32000 mAh 6S 22,8 V HV 10C | **579,82 €** (đầu XT90-S); 689,99 € (đầu AS150+XT150) | gensace.de, cửa hàng chính hãng ở Đức (kiểm lại bản XT90-S) | Không ghi VAT. Tuổi thọ hãng ghi: "ít nhất 150 chu kỳ" (grepow.com, kiểm lại) đến ">500" (tattuworld.com) |
| Siêu tụ 2,7 V khoảng 350 F | **10,64 USD/cell** khi mua 10 (Maxwell BCAP0350 P270 S18, DigiKey) | DigiKey | BCAP0310 P270 T10 nhiều khả năng đã ngừng sản xuất; 10 cell khoảng 106–140 USD |
| H₂ | **35,47 USD/kg** (bình quân trạm xe ở California, quý 2/2025) | CEC-600-2026-022, tr. 25–26 | Là giá trạm 700 bar cho ô tô, có trợ cấp; **chưa có giá H₂ đóng bình công nghiệp công khai**. Chi phí phân phối + cấp phát 12–13 USD/kg (DOE 2018, cũ) |
| Bình composite 35 MPa | 1.650 € (3,5 L); 2.350 € (9 L) | hyfindr.com (Spectronik) | Không ghi VAT |

Ước lượng thô (chỉ để thấy cỡ, chưa phải kết quả):
- H₂ cho một nhiệm vụ 2 h: khoảng 92 g × 35,47 USD/kg ≈ 3,3 USD (theo giá trạm xe).
- Pin: 580 € chia cho 150–500 chu kỳ ≈ 1,2–3,9 € mỗi chu kỳ.
- FC: 8.745 USD cho 3 stack; chưa chia được vì chưa có tuổi thọ đáng tin cho stack hở catốt nhỏ (§8.9).
- Như vậy chi phí lão hoá pin mỗi chuyến cùng cỡ với tiền H₂, còn chi phí FC phụ thuộc hoàn toàn vào tuổi thọ FC: đây là tham số quyết định cho bài toán thay thế.

### 8.11 Bay thử có và không có siêu tụ (v0.6)

`scripts/so_sanh_sieu_tu.py`, kết quả đầy đủ ở [ket_qua/so_sanh_sieu_tu.txt](ket_qua/so_sanh_sieu_tu.txt). Nhiệm vụ 2 h, ngày chuẩn, EMS bám tải. Mỗi ô: dòng đỉnh pin (C theo 32 Ah) / điện áp pin thấp nhất (V/cell), tính **có cộng khối lượng cell** (chưa gồm DC/DC).

| Trạng thái | Không siêu tụ | 1P, giữ 4C | **2P, giữ 4C** | 2P, giữ 3C | 3P, giữ 3C |
|---|---|---|---|---|---|
| Mới | 4,74 / 3,51 | 4,00 / 3,60 | **4,00 / 3,60** | 4,25 / 3,58 | 3,00 / 3,72 |
| Pin −20% dung lượng, điện trở ×2 | 6,43 / 2,59 | 6,23 / 2,78 | **4,00 / 3,17** | 6,46 / 2,69 | 3,83 / 3,28 |
| Siêu tụ hết tuổi thọ (SoA = 1) | 4,74 / 3,51 | 4,66 / 3,54 | **4,00 / 3,60** | 5,06 / 3,49 | 3,42 / 3,68 |
| Cả ba già | 6,87 / 2,49 | 6,51 / 2,71 | **5,68 / 2,88** | 7,10 / 2,59 | 6,57 / 2,67 |
| H₂ khi mới (g) | 91,9 | 94,2 | 96,5 | 96,7 | 99,4 |

Nhận xét:
1. **Siêu tụ có ích nhất khi pin đã già.** Với 2P giữ 4C, điện áp pin thấp nhất tăng từ 2,59 lên 3,17 V/cell. Khi pin còn mới, lợi ích nhỏ (3,51 lên 3,60).
2. **Đặt giới hạn dòng pin quá thấp thì phản tác dụng.** Với 2P giữ 3C, siêu tụ phải đỡ từ pha khởi động 30 s nên cạn trước hoặc giữa lúc cất cánh. Khi cả ba già, dòng đỉnh pin là 7,10C, cao hơn cả không có siêu tụ (6,87C). Vì vậy giới hạn này phải chọn theo mức lão hoá của pin và siêu tụ, không cố định được. Đây là bằng chứng đầu tiên trong mô hình cho câu hỏi 3 của README (có cần đổi chiến lược theo mức lão hoá không).
3. **Cái giá là khối lượng:** 2P thêm 1,2 kg cell làm tốn thêm khoảng 5% H₂. Nếu bớt được tải khác để giữ 22 kg thì gần như không tốn thêm, và cả ba già vẫn giữ được 4,00C.
4. **FC già không nạp lại được siêu tụ.** Khi FC ở mức EoL, công suất tối đa không đủ vừa bay hành trình vừa nạp 50 W, nên siêu tụ không còn năng lượng để đỡ lúc hạ cánh.
5. **Siêu tụ già theo thời gian, không theo số chuyến.** Mỗi chuyến 2 h chỉ dùng khoảng 4·10⁻⁶ tuổi thọ. Cất ở 2,52 V: khoảng 22 năm ở 25 °C, 6 năm ở 40 °C (V₀ = 89 mV); nếu V₀ = 200 mV thì 11 và 3 năm.

Hạn chế:
- DC/DC chưa có nguồn. Với pin già và 2P giữ 3C, thêm 1 kg DC/DC (hiệu suất 0,90) làm điện áp pin thấp nhất giảm từ 2,69 xuống 2,41 V/cell, tức tệ hơn không có siêu tụ. **Khối lượng DC/DC có thể quyết định siêu tụ có đáng dùng hay không.** Chưa quét cho cấu hình 2P giữ 4C.
- Cộng thêm khối lượng là vượt MTOW 22 kg của [Q25]; chưa kiểm tra khung và motor có chịu được không.
- Các mức già là đặt thẳng, chưa phải kết quả mô phỏng vòng đời.

### 8.12 Tuổi thọ pin khi bay UAV, theo mô hình khớp từ số đo (v0.7)

`scripts/tuoi_tho_pin.py`, kết quả đầy đủ ở [ket_qua/tuoi_tho_pin.txt](ket_qua/tuoi_tho_pin.txt). Hết tuổi thọ khi mất 20% dung lượng.

| Cách dùng | Tuổi thọ (ba bộ hệ số cất giữ) |
|---|---|
| Mỗi ngày một chuyến 2 h, cất ở 25 °C, SOC 50% | 4,9–6,2 năm |
| như trên nhưng cất **đầy** (SOC 100%) | 2,6–4,0 năm |
| như trên, cất đầy ở **40 °C** | 0,9–1,4 năm |
| cất ở 15 °C, SOC 50% | 10–14 năm |
| Mỗi ngày một chuyến 3 h (pin gánh cuối chuyến, xả 79%) | 3,1–3,4 năm |
| Mỗi ngày bốn chuyến 3 h | khoảng 1,7 năm (khoảng 2500 chuyến; chỉ tính với z_cal = 0,5) |

Nhận xét:
1. **Với chuyến 2 h, pin già vì nằm chờ chứ không vì bay.** Mỗi chuyến chỉ quay vòng 0,03 chu kỳ đầy và xả 6%; gần như toàn bộ hao mòn là do cất giữ. Đếm số chuyến để quyết định thay pin là sai; phải đếm thời gian, nhiệt độ và mức sạc khi cất.
2. **Cách giữ pin quan trọng hơn cách bay:** cất ở nửa dung lượng thay vì đầy kéo dài tuổi thọ khoảng 1,6–1,9 lần; tránh để nơi nóng còn lợi hơn.
3. Chuyến dài (pin gánh cuối chuyến) thì số chuyến mới có ý nghĩa: 30–50% hao mòn là do sạc xả.
4. Khi mất 20% dung lượng ở 25 °C, điện trở đã tăng khoảng 60–70%. Theo §8.8 và §8.11, điện trở mới là thứ làm sụt áp lúc cất cánh, nên pin có thể **không còn cất cánh an toàn trước khi mất đủ 20% dung lượng**. Tiêu chí thay pin nên theo điện áp lúc cất cánh.

Độ bất định lớn nhất là điểm gãy: với chuyến 2 h, q_k từ 8 đến 20% cho tuổi thọ từ 4,5 đến 20 năm. Mọi tuổi thọ trên 1 năm là ngoại suy.

### 8.13 Khi nào phải thay linh kiện: ước lượng đầu tiên (v0.8)

`scripts/khi_nao_thay.py`, kết quả đầy đủ ở [ket_qua/khi_nao_thay.txt](ket_qua/khi_nao_thay.txt). Ngưỡng thông dụng: FC sụt 10% điện áp, pin mất 20% dung lượng, siêu tụ mất 20% điện dung. Giá ở §8.10 (1 EUR = 1,1 USD là giả thiết).

| Kịch bản | FC (năm) | Pin (năm) | Siêu tụ (năm) | Chi phí thay FC / pin / siêu tụ (USD mỗi năm) |
|---|---|---|---|---|
| Mỗi ngày một chuyến 2 h, cất 25 °C | 1,5–2,0 | 4,2–10,7 | 5,8–22 | 4.450–6.000 / 60–154 / 10–37 |
| Mỗi ngày bốn chuyến 2 h | 1,0–1,1 | 4,2–10,7 | 5,8–22 | 7.990–8.540 / 60–154 / 10–37 |
| Mỗi tuần một chuyến | 1,7–2,5 | 4,2–10,7 | 5,8–22 | 3.440–5.270 / 59–153 / 10–37 |
| Mỗi ngày một chuyến, trời nóng, cất 40 °C, pin sạc đầy | 1,3–1,6 | **0,8–2,3** | 1,9–5,8 | 5.340–6.630 / 273–808 / 37–111 |
| Mỗi ngày một chuyến, tắt FC không kiểm soát | 0,7–1,4 | 4,2–10,7 | 5,8–22 | 6.120–12.100 / 60–154 / 10–37 |
| Mỗi ngày bốn chuyến, tắt FC không kiểm soát | **0,3–0,6** | 4,2–10,7 | 5,8–22 | 14.680–32.900 / 60–154 / 10–37 |

Khoảng là do các bộ hệ số khớp ngang nhau, chưa gồm sai khác giữa các cell. H₂ tốn thêm khoảng 1.190 USD mỗi năm nếu bay mỗi ngày một chuyến.

Nhận xét:
1. **Fuel cell tốn nhất trong mọi kịch bản, và phải thay sớm nhất khi bay mỗi ngày với cách cất bình thường.** Chi phí thay FC mỗi năm thường gấp hàng chục lần pin và siêu tụ. Riêng khi cất nóng và pin sạc đầy thì pin phải thay trước. Chính sách thay linh kiện vì vậy gần như là chính sách giữ FC.
2. **Cách tắt máy là đòn bẩy rẻ nhất:** tắt không kiểm soát làm tuổi thọ FC giảm khoảng 2–3 lần.
3. **Nóng hại cả ba** cùng lúc: FC già nhanh hơn khi chạy, pin và siêu tụ già nhanh hơn khi cất.
4. **Bay thưa không giữ được FC (v0.11):** bay mỗi tuần một chuyến thì FC vẫn chỉ được 1,7–2,5 năm, vì hai stack độc lập đều già khi cất kho. Bản trước ghi 1,7–33 năm vì còn để ngỏ khả năng FC không già khi cất.
5. Ba linh kiện có nhịp thay rất khác nhau nên thay cùng lúc là lãng phí: pin và siêu tụ còn dùng được qua nhiều đời FC.

Chưa làm: linh kiện già khiến linh kiện khác già nhanh hơn; tiêu chí "còn hoàn thành nhiệm vụ không" thay cho ngưỡng 10% và 20%; giá stack rời (đang dùng giá trọn bộ, nên chi phí FC là cận trên).

### 8.14 Khi nguồn đã già thì chia tải thế nào (v0.9, bay êm)

> **Đọc cùng §8.16.** Mục này giả thiết hành trình êm. Khi có gió thật, cách pin gánh cố định (B) không giữ được dự trữ và không giảm lão hoá FC; nên dùng cách "FC êm".

`scripts/dieu_khien_theo_muc_gia.py`, kết quả đầy đủ ở [ket_qua/dieu_khien_theo_muc_gia.txt](ket_qua/dieu_khien_theo_muc_gia.txt). Ba cách bay:
- **A. Bám tải:** FC gánh hết khi hành trình, pin chỉ đỡ lúc cất và hạ cánh (cách dùng từ đầu tới nay).
- **B. Pin gánh cố định:** pin gánh đều một phần tải suốt chuyến (223 W cho chuyến 2 h), dừng ở SOC 0,32 để dành cho hạ cánh.
- **C. Theo mức già:** như B nhưng chọn lại mức gánh trước mỗi chuyến theo mức già của pin và FC.

| Mức già | H₂ chuyến 2 h (g): A / B / C | Bay được lâu nhất (phút): A / B / C |
|---|---|---|
| Mới | 92 / 60 / 60 | 135 / 180 / 178 |
| FC 100% EoL | **hết H₂ ở phút 118** / 66 / 67 | 115 / 163 / 162 |
| Pin mất 20% | 92 / 67 / 67 | 135 / 170 / 170 |
| Cả hai hết đời | **hết H₂ ở phút 118** / 75 / 74 | 115 / 152 / 153 |

Thời gian bay dài nhất chưa xét điện áp lúc cất cánh.

1. **Cho pin gánh một phần là thay đổi có tác dụng lớn nhất:** bớt khoảng 28–36% H₂, bay lâu thêm khoảng 35–48 phút. Hệ đã hết đời theo ngưỡng thông thường vẫn bay lâu hơn hệ mới dùng cách bám tải (152 so với 135 phút).
   - Lý do: với bám tải, hết chuyến 2 h pin vẫn còn 94%, tức gần 700 Wh mang theo mà không dùng.
   - Cái giá: pin xả sâu tới 67% mỗi chuyến, già nhanh hơn do sạc xả. Tính vào chi phí ở §8.15.
2. **Đổi mức gánh theo mức già (C) gần như không hơn B.** Trả lời câu hỏi 3 của README: với chia tải khi hành trình, **không cần** đổi chiến lược theo mức lão hoá, miễn là có ngưỡng dừng SOC. Chi tiết ở [_rac/2026-12-22_chia_tai_doi_theo_muc_gia](_rac/2026-12-22_chia_tai_doi_theo_muc_gia/GHI_CHU.md).
3. **Giới hạn dòng pin khi có siêu tụ (10S2P)** có đổi theo mức già nhưng ít: tốt nhất là 3,5C khi siêu tụ mới, 4,0C khi siêu tụ già. Giữ cố định 4,0C thì điện áp chỉ kém tối đa 0,09 V/cell so với tốt nhất.
4. **Chia tải không sửa được sụt áp lúc cất cánh.** Pin mất 20% (điện trở +66%) xuống 2,99 V/cell ở cả ba cách. Muốn sửa thì dùng siêu tụ (3,31 V/cell), hoặc bay khi trời ấm (+15 K cho 3,55 V/cell), hoặc thay pin.

Hạn chế: coi như biết đúng mức già; hành trình không gió rối; ngưỡng 3,0 V/cell chưa có số của hãng; pin phải được sạc lại ở mặt đất sau mỗi chuyến; tuổi thọ FC khi giảm tải có một phần do mô hình đếm nhảy bậc ở 240 W mỗi stack (bám tải là 246 W, ngay trên ngưỡng).

### 8.15 Lịch thay linh kiện rẻ nhất mà vẫn bay được (v0.12)

`scripts/lich_thay_linh_kien.py`, kết quả đầy đủ ở `ket_qua/lich_thay_linh_kien.txt` (FC già khi cất 96 µV/ngày), `_61.txt` (61 µV/ngày), và hai file `_sieu_tu.txt` (có siêu tụ). Mô phỏng 20 năm; chuyến 2 h trong gió RAAVEN vừa; cả ba linh kiện già khi cất kho; phần FC già do cất sụt nhiều hơn khi dòng lớn (§6.1). Thay khi chạm ngưỡng đặt trước hoặc khi không còn bay được. Thay cho các bản v0.9–v0.11.

Chi phí mỗi năm (USD, gồm H₂, FC 6.000 USD, không siêu tụ), lịch tốt nhất trong vùng có số đo. Số trước ứng với 61 µV/ngày, số sau với 96:

| Tần suất | Bám tải | FC êm, dự trữ 35% cố định | FC êm, dự trữ 45% cố định | **FC êm, dự trữ theo mức già** |
|---|---|---|---|---|
| 1 chuyến/ngày | 4.280–4.930 | 3.510–5.210 | 3.510–4.430 | **3.450–4.380** |
| 4 chuyến/ngày | 11.550–10.970 | 7.800–8.390 | 8.070–8.470 | **7.800–8.280** |
| 1 chuyến/tuần | 2.300–3.310 | 2.270–4.060 | 2.190–3.250 | **2.190–3.240** |

1. **FC êm vẫn rẻ nhất, với điều kiện dự trữ pin đủ.** So với bám tải: rẻ hơn 11–20% (1 chuyến/ngày), 25–33% (4 chuyến/ngày), 2–5% (1 chuyến/tuần).
2. **Dự trữ 35% cố định là không đủ khi FC đã già do cất kho:** công suất cực đại của FC xuống dưới tải hành trình, nên sau khi chạm mức chừa pin vẫn hụt tiếp tới hết chuyến (§8.18), và pin phải thay sớm hơn nhiều. (Bản v0.12 giải thích nhầm là do hạ cánh.) Ở trường hợp 96 µV/ngày, cách này đắt hơn cả bám tải nếu bay 1 chuyến/ngày hoặc ít hơn.
3. **Dự trữ theo mức già** (mức thấp nhất còn đạt trong 35, 45, 55, 65%) chỉ rẻ hơn mức cố định tốt nhất từng trường hợp 0–2%. Lợi ích chính là không phải biết trước mức nào đúng, và đủ an toàn khi gió mạnh (§8.16). Kết quả này giả thiết biết đúng mức già.
4. **Ngưỡng thay:** FC ở khoảng 120% ngưỡng 10% điện áp (giới hạn vùng có số đo), pin 15–20% dung lượng.
5. **Đính chính về "thay cùng lúc":** bản trước ghi đắt hơn 12–27%, nhưng con số đó so ngưỡng chung chưa tối ưu với ngưỡng riêng đã tối ưu. So cùng ngưỡng thì thay cùng lúc chỉ đắt hơn **1–6%**.
6. **Tắt FC sai cách** làm chi phí tăng 56–71%.
7. **Siêu tụ** tốn thêm khoảng 20–430 USD mỗi năm, và cần dự trữ pin cao hơn vì máy bay nặng hơn.

### 8.16 Bay trong gió (v0.10)

`scripts/bay_trong_gio.py`, kết quả đầy đủ ở [ket_qua/bay_trong_gio.txt](ket_qua/bay_trong_gio.txt). Mô hình gió và động lực học ở §7.1. Ba cách bay: A bám tải; B pin gánh 220 W; **E "FC êm"**: pin gánh 220 W và mọi dao động nhanh hơn 60 s, khi pin xuống tới 0,35 thì FC phát dư để nạp lại.

| Gió (hệ còn mới, chuyến 2 h) | σ công suất đẩy (W) | FC già thêm mỗi chuyến (µV/cell): A / B / E | H₂ (g): A / B / E | SOC thấp nhất: A / B / E |
|---|---|---|---|---|
| Êm | 0 | 16 / 10 / 10 | 94 / 62 / 63 | 0,93 / 0,32 / 0,35 |
| RAAVEN mạnh (đo thật) | 230 | 32 / 32 / **12** | 88 / 62 / 61 | 0,83 / 0,34 / 0,34 |
| BLUECAT5 mạnh (đo thật) | 217 | 30 / 31 / **13** | 89 / 63 / 63 | 0,82 / 0,34 / 0,35 |
| Dryden vừa | 401 | 32 / 33 / **14** | 80 / 62 / 65 | 0,63 / **0,27** / 0,34 |
| Dryden mạnh | 569 | 32 / 32 / **16** | 71 / 60 / 68 | 0,39 / **0,16** / 0,33 |

1. **Gió làm đổi tải trở thành nguyên nhân già chính của FC:** từ 0,2 µV mỗi chuyến khi êm lên 17–21 µV, khoảng 2/3 tổng phần khi chạy. Các kết quả bay êm trước đây (§8.14) đánh giá thiếu phần này.
2. **FC êm giảm khoảng 60% phần già khi chạy**, vẫn giữ được mức tiết kiệm khoảng 30% H₂ của cách pin gánh.
3. **FC êm là cách duy nhất đạt ở mọi mức gió, cả khi nguồn đã già** (FC 100% ngưỡng do chạy, pin mất 15%; nếu do cất kho, xem mục 5). Bám tải hết H₂ khi êm và cạn pin khi rối mạnh; pin gánh cố định không giữ được dự trữ khi có gió.
4. **Phải biết đúng dung lượng pin:** pin đã mất 15% mà hệ thống vẫn tin là mới thì SOC thật xuống 0,23; tin cao hơn 5% thì còn đạt (0,31). Vậy mức già không cần cho việc **chọn mức gánh** (§8.14), nhưng cần cho việc **giữ dự trữ**. Đặt dự trữ theo ước lượng thấp hơn 5% là an toàn.
5. **Khi FC già chủ yếu do cất kho (80%, v0.12), dự trữ 35% không còn đủ:** SOC thấp nhất của FC êm xuống 0,25–0,28 trong gió đo thật. Nguyên nhân: FC chỉ còn phát tối đa khoảng 607 W trên bus trong khi hành trình cần 713 W. Cần dự trữ **45%** với gió đo thật, **55%** với Dryden vừa, **65%** với Dryden mạnh; mỗi 10% tốn thêm khoảng 3–5 g H₂. Bám tải cũng không đạt từ Dryden vừa trở lên. Đây là chỗ mức già của **fuel cell** thật sự phải đổi cách vận hành.

Hạn chế: tác hại của đổi tải dùng quy đổi tương đối của [7] (§6.1, 🔵). Nếu đổi tải không hại FC thì FC êm vẫn rẻ nhất (4.330 so với 4.520 USD mỗi năm của A, §8.15). Bay thẳng, không có rối khi cất và hạ cánh.

### 8.17 Siêu tụ: thử nhiều cách dùng (v0.10)

`scripts/thu_sieu_tu.py`, kết quả đầy đủ ở [ket_qua/thu_sieu_tu.txt](ket_qua/thu_sieu_tu.txt). Đều tính khối lượng siêu tụ; chỉ mục 4 tính khối lượng DC/DC.

| Cách dùng | Kết quả | Đánh giá |
|---|---|---|
| Lọc dao động do gió (2P, 20 s) | Pin quay vòng ít hơn 10–14% trong gió đo thật, 30% khi rối mạnh; tốn thêm 7–9 g H₂; khi rối mạnh không giữ được dự trữ vì máy bay nặng hơn | Không đáng |
| **Cất cánh khi lạnh hoặc pin già** | 5 °C, pin mới: 2,77 → 3,32 V/cell. 15 °C, pin mất 25%: 2,81 → 3,24 V/cell | **Có ích rõ nhất** |
| Thay một phần pin | Pin 24 Ah + 3P (nặng hơn gốc 0,95 kg): đạt cả khi nguồn đã già (3,29 V/cell). Cùng cỡ pin đó mà không có siêu tụ thì không đạt (2,63). Pin 16 Ah trở xuống không đạt | Dùng được, không lợi về khối lượng |
| Khối lượng DC/DC | Tới 0,7 kg vẫn giữ được 3,31 V/cell; 1,4 kg thì siêu tụ cạn sớm, còn 2,92–3,20 V/cell | Ngưỡng khoảng 0,7–1 kg |

1. Giá trị của siêu tụ là **mở rộng điều kiện cất cánh được** (lạnh hơn khoảng 10 K, hoặc pin già hơn), không phải giảm chi phí: tốn thêm khoảng 20–450 USD mỗi năm (§8.15).
2. **Đối thủ thật của siêu tụ là sấy ấm pin trước khi bay:** đưa pin lên 25 °C ở mặt đất cho 3,74 V/cell với pin mới và 3,40 V/cell với pin mất 25% khi trời 5 °C, tốt hơn siêu tụ mà gần như không thêm khối lượng. Ở −5 °C chỉ có cách này dùng được. Siêu tụ còn lợi thế khi không sấy được.
3. Kết quả khi lạnh dựa vào R(T) của [Tr14]; dưới khoảng 0 °C cần số đo trên đúng pack.

### 8.18 Tự đo mức già trước mỗi chuyến (v0.13)

`uavsim/do_muc_gia.py`, `scripts/tu_do_muc_gia.py`; kết quả ở `ket_qua/tu_do_muc_gia_1.txt` đến `_3.txt`.

**Quy trình:**
1. **Pin:** dung lượng Q = điện lượng đã xả của chuyến trước / độ giảm SOC đọc từ điện áp nghỉ.
2. **Fuel cell:** chạy tải cao dưới đất, đọc công suất lớn nhất P_max.
3. **Đặt mức chừa R** từ cân bằng năng lượng (🟡 suy ra). Gọi d = max(P_hành trình − P_max, 0) là phần FC thiếu, E năng lượng pin, T thời gian hành trình, S₁ SOC sau cất cánh, L = 0,30 + biên + phần cần cho hạ cánh:
```
R·(1 − d/220 W) ≥ L + d·T/E − (d/220 W)·S₁,   và R ≥ L
```
4. Nếu R > S₁ thì **không bay**: rút ngắn chuyến hoặc thay linh kiện.

**Sai số cảm biến:**

| Cảm biến dòng | Lệch điểm 0 | Sai hệ số | Nguồn |
|---|---|---|---|
| Hall ±200 A, không chỉnh 0 | ±2,5 A | ±1,2% | 🟢 [ACS758]: ±25 mV ở 10 mV/A (khi lạnh, hoặc trôi theo tuổi) |
| Hall, chỉnh 0 trước bay | ±0,5 A | ±1,2% | 🔵 0,25–1,0: từ dư 0,23 A (🟢 [ACS758]) cộng trôi nhiệt |
| Shunt 75 mV/200 A | ±0,027 A | ±0,6% | 🟢 [INA226] 10 µV, 0,1%; dung sai shunt 0,5% 🔵 |

SOC từ điện áp nghỉ: ±10 mV/cell (🔵 5–20). Công suất FC: ±13% (Hall) hoặc ±5,6% (shunt), gồm 5% độ lệch công suất FC khi môi trường khác điểm chuẩn (🔵, theo khoảng k_amb ở §5.1; đây không phải độ lặp lại do [12] đo).

**Kết quả:** 48 chuyến 2 h ngẫu nhiên, gió đo thật, FC già 40–120% ngưỡng (phần lớn do cất), pin mất 2–18%. Đạt = SOC thật ≥ 0,30. **Chưa xét điện áp:** 4 trong 48 chuyến có pin xuống dưới 3,0 V/cell lúc cất cánh, dù chia tải kiểu nào (§8.20 mục 4).

| Cách đặt mức chừa | Đạt | SOC thấp nhất | H₂ trung bình (g) |
|---|---|---|---|
| Không đo, cố định 35% | 4/48 | 0,15 | 68 |
| Không đo, cố định 45% | 34/48 | 0,22 | 74 |
| Không đo, cố định 55% | 47/48 | 0,28 | 80 |
| Không đo, cố định 65% | 48/48 | 0,35 | 86 |
| Đo bằng Hall không chỉnh 0, biên 5% | 29/48 | 0,15 | 77 |
| Đo bằng Hall chỉnh 0 trước bay, biên 5% | 44/48 | 0,29 | 78 |
| Đo bằng Hall chỉnh 0 trước bay, biên 10% | 46/46 (2 chuyến không cho bay) | 0,33 | 82 |
| **Đo bằng shunt, biên 5%** | **48/48** | 0,32 | **77** |
| Đo đúng tuyệt đối, biên 0% | 47/48 | 0,30 | 73 |

1. **Công thức đúng với mô phỏng:** biết đúng mức già và biên 0% thì SOC thấp nhất rơi vào khoảng 0,30, đúng mục tiêu.
2. **Đo bằng shunt là đủ.** So với chừa cố định 65% (mức cố định duy nhất đạt cả 48 chuyến) tiết kiệm khoảng 10% H₂. Lợi ích có nhưng không lớn; phần thêm được là biết khi nào không nên bay.
3. **Cảm biến Hall phải chỉnh điểm 0 trước mỗi chuyến.** Không chỉnh thì qua 2 h sai tới 5 Ah, dung lượng đo sai tới ±32%, **tệ hơn là không đo** và chừa cố định 55%.
4. **Dung lượng pin cần chính xác hơn công suất FC:** sai số công suất FC ±10% vẫn đạt 48/48, còn sai số điện áp nghỉ ±20 mV/cell bắt đầu có chuyến không đạt.
5. **Gió mạnh cần biên lớn hơn:** Dryden vừa với biên 5% đạt 42/48, với biên 15% đạt cả 46 chuyến được cho bay. Biên nên đặt theo dự báo gió.

Hạn chế: 48/48 chỉ cho phép nói tỉ lệ hỏng dưới khoảng 6% (tin cậy 95%). Giả thiết biết trước độ dài chuyến và tải hành trình trung bình, FC dưới đất và trên không như nhau, và mô hình pin dùng để đo trùng với pin thật ngoài sai số ±10 mV. Chưa có số đo thật.

### 8.19 Kết luận có đứng vững không (v0.14)

`scripts/do_chac.py`; kết quả ở `ket_qua/do_chac_1.txt` đến `_3.txt`. Trung bình hai chuỗi gió đo thật (RAAVEN mạnh, BLUECAT5 mạnh). So **chi phí biên mỗi chuyến** = H₂ + phần FC già thêm khi chạy + phần pin già thêm do sạc xả; phần già khi cất kho giống nhau nên không tính. Giả thiết biết đúng mức già.

Ba cách: **A** bám tải; **E** FC êm, pin gánh 220 W, chừa theo công thức §8.18; **E\*** FC êm, mức gánh P\* tính để pin vừa chạm mức chừa đúng lúc hết hành trình:
```
P* = (S₁ − L)·E / T,   không quá 60% tải hành trình;   chỉ bay nếu P_hành trình − P_max ≤ (S₁ − L)·E / T
```

**1. Hai số đặt tay (220 W và 60 s).** Quét pin gánh 100–400 W và lọc 10–600 s, chuyến 2 h:
- Mọi tổ hợp đều rẻ hơn bám tải: 25–45% khi nguồn mới, 8–22% khi nguồn già. Kết luận không phụ thuộc hai số này. Riêng hàng 400 W khi nguồn già bị loại vì không đạt nhiệm vụ.
- Lọc từ 60 s trở lên gần như như nhau (chênh dưới 4%); lọc 10 s kém rõ.
- Mức gánh tốt nhất giảm khi nguồn già: 220 W khi mới, 150 W khi già.

**2. Độ dài chuyến** (USD mỗi chuyến, A / E / E\*; ✗ = không đạt):

| Hành trình | Nguồn mới | Nguồn già (FC 100% ngưỡng, pin mất 15%) |
|---|---|---|
| 1 h | 3,26 / 1,86 / **1,51** | 2,64 / 1,96 / **1,75** |
| 1,5 h | 4,52 / 2,46 / **2,38** | 3,65 / 2,74 / **2,71** |
| 2 h | 5,77 / 3,29 / **3,27** | 4,66 / 3,85 / **3,72** |
| 2,5 h | ✗ / 4,30 / **4,20** | ✗ / ✗ / **4,73** (sát giới hạn: 102 g H₂, SOC 0,30) |
| 3 h | ✗ / ✗ / ✗ | ✗ / ✗ / ✗ |

- E\* tốt bằng hoặc hơn E ở mọi chuyến đạt, rõ nhất ở chuyến ngắn, và là cách duy nhất bay được 2,5 h khi nguồn già.
- **E\* thay được việc tăng mức chừa theo mức già:** mức chừa giữ khoảng 0,36, còn mức gánh tự giảm khi già (chuyến 2 h: 199 → 172 → 160 W). Khi già tốn ít H₂ hơn E (76 so với 83 g).

**3. Nhiệt độ ngày** (chuyến 2 h):
- **Nóng:** lợi thế của FC êm tăng. Ở 40 °C rẻ hơn bám tải khoảng 50% khi nguồn mới, 28% khi già, vì FC già nhanh hơn khi nóng ([Vi20]). Đây là ngoại suy tuyến tính (f_T ≈ 2,5) từ một cặp đo 20 → 30 °C: [Vi20] không đo trên 30 °C, và hãng chỉ cho hệ đó chạy ở môi trường 5–35 °C.
- **Lạnh (5 °C trở xuống): không cách nào đạt**, vì điện áp pin sập lúc cất cánh. Đây là việc của sấy pin hoặc siêu tụ (§8.17), không phải của cách chia tải.

Hạn chế: mô hình chưa cho công suất FC đổi theo nhiệt độ không khí, nên kết quả ngày nóng chỉ phản ánh tốc độ già. E\* với sai số cảm biến và gió mạnh: xem §8.20. Với chuyến 0,5 h khi nguồn già, E\* không đạt điện áp (2,98 V/cell) vì FC vẫn trừ phần pin gánh cả lúc cất cánh; nên bỏ phần trừ này khi tải lớn (ý 22).

### 8.20 Mức gánh tính theo chuyến khi đo có sai số và gió mạnh (v0.15)

`scripts/tu_do_muc_gia.py 4 | 5 | 6`; kết quả ở `ket_qua/tu_do_muc_gia_4.txt` đến `_6.txt`. Cùng 48 chuyến ngẫu nhiên của §8.18, đo bằng shunt. **E\*v** là E\* (§8.19) nhưng tính lại mức gánh liên tục khi bay: P_gánh = (SOC đọc được − mức chừa)·E / thời gian còn lại. Cả E\* và E\*v cho FC phát hết sức lúc cất cánh. Đạt = SOC thật ≥ 0,30.

| Gió, biên | A (bám tải) | E (gánh 220 W) | E\* (tính trước chuyến) | E\*v (tính lại khi bay) |
|---|---|---|---|---|
| Đo thật, 5% | 48/48, 4,86 USD | 48/48, 3,69 USD | 48/48, 3,58 USD | 48/48, 3,59 USD |
| Dryden vừa, 5% | 35/48 | 42/48, 79 g H₂ | **17/48**, 75 g | 40/48, 75 g |
| Dryden vừa, 15% | – | 46/46, 87 g | 45/46, 80 g | 46/46, 80 g |
| Dryden mạnh, 15% | 0/48 | 46/46, 88 g | 41/46, 84 g | 43/46, 85 g |
| Dryden mạnh, 25% | – | 39/39, 94 g | 39/39, 89 g | 39/39, 89 g |

(Mẫu số nhỏ hơn 48 là do công thức không cho bay. A không có biên nên chỉ ghi một lần cho mỗi loại gió.)

1. **Gió thường: E\* và E\*v đạt như E, rẻ hơn khoảng 3%** và ít H₂ hơn khoảng 6%. Lợi ích nhỏ.
2. **Gió mạnh: E\* không tính lại là kém nhất** trong ba cách FC êm, vì không có gì bù khi gió làm tốn pin hơn kế hoạch. E\*v khá hơn nhưng vẫn cần biên lớn hơn E.
3. **Với cùng lượng H₂ thì E và E\*v gần ngang nhau:** ở Dryden vừa E\*v tốt hơn (46/46 với 80 g, so với 42/48 với 79 g); ở Dryden mạnh E tốt hơn (46/46 với 88 g, so với 39/39 với 89 g nhưng từ chối 9 chuyến). Không cách nào thắng ở mọi loại gió. Đề xuất: **E\*v là mặc định, biên theo dự báo gió**; khi dự báo gió mạnh thì dùng E.
4. **Điện áp cất cánh là giới hạn riêng của pin:** 4/48 chuyến xuống dưới 3,0 V/cell ở mọi cách, kể cả bám tải. Đó là pin mất khoảng 17% dung lượng trở lên ở 15 °C (🟡 nội suy từ §8.15). Quy trình trước bay vì vậy cần thêm bước đo điện trở pin và dự đoán điện áp cất cánh; không đạt thì sấy pin, dùng siêu tụ hoặc thay pin.
5. Cảm biến Hall đã chỉnh điểm 0, biên 5%: E\* đạt 44/48, E\*v 46/48; vẫn cần biên lớn hơn.

### 8.21 Pin đã già thì cất cánh thế nào, khi nào phải thay (v0.16)

`scripts/ban_do_cat_canh.py`, kết quả đầy đủ ở [ket_qua/ban_do_cat_canh.txt](ket_qua/ban_do_cat_canh.txt). FC đã già (100% ngưỡng, 80% do cất). Bảng ghi **pin được phép mất tối đa bao nhiêu % dung lượng** mà cất cánh vẫn trên 3,0 V/cell ("–" = pin mới cũng không đạt):

| Ngoài trời | 0 °C | 5 °C | 10 °C | 15 °C | 20 °C | ≥ 25 °C |
|---|---|---|---|---|---|---|
| Bay luôn | – | – | 5 | 17 | 29 | > 40 |
| Siêu tụ 10S2P | – | 8 | 22 | 35 | > 40 | > 40 |
| Sấy pin tới 25 °C | > 40 | > 40 | > 40 | > 40 | > 40 | > 40 |

1. **Ngưỡng thay pin phụ thuộc nhiệt độ, không phải một con số 20%.** Không có biện pháp nào thì ở 10 °C pin mất 5% đã phải thay, ở 20 °C dùng được tới 29%.
2. **Sấy pin bỏ hẳn giới hạn này**; khi đó pin được thay theo dung lượng (§8.15). Với ngưỡng chặt hơn 3,2 V/cell, sấy cho phép mất 31–35%.
3. **Siêu tụ dời giới hạn xuống khoảng 5–10 °C**, tức cho phép pin mất thêm 17–18 điểm % ở cùng nhiệt độ 10–15 °C. Có ích khi không sấy được; dưới khoảng 5 °C thì không đủ.
4. **Trước khi bay:** đo điện trở pin, dự đoán điện áp cất cánh, bay nếu ≥ 3,0 V + biên. Đo điện trở thấp hơn thật 5 / 10 / 15% thì cần biên 0,10 / 0,15 / 0,30 V (160 trường hợp ngẫu nhiên, không còn chuyến nào sụt dưới 3,0 V).
5. Độ nhạy: nếu điện trở tăng nhanh hơn (4,5% cho mỗi 1% dung lượng mất, thay vì 3,3%) thì ở 15 °C ngưỡng là 12% thay vì 17%.

Hạn chế: R(T) dưới 0 °C là ngoại suy; mức mất trên khoảng 20–30% nằm ngoài vùng có số đo tin cậy (điểm gãy, §6.3); chưa tính khối lượng DC/DC, năng lượng sấy và pin nguội dần khi chờ.

### 8.22 FC già chậm dần thì có nên chuyển sang bám tải không (v0.17)

[Wa19] (xe buýt) kết luận: FC càng già thì tốc độ già càng giảm, nên về cuối đời nên chuyển từ chạy đều sang bám tải. Kết luận này ngược với "FC êm suốt đời", nên phải thử. `scripts/fc_gia_cham_dan.py`; kết quả ở `ket_qua/fc_gia_cham_dan_96.txt` và `_61.txt`.

- **Cách thử:** mức già = D₀·(phần tuyến tính/D₀)^z, giữ nguyên ở D₀ = 67 mV là nơi có số đo. z = 1 là mặc định; z = 0,7 và 0,5 là già chậm dần.
- **z đo được bao nhiêu:** so [Pa21] (760 ngày) với [Zh14] (1660 ngày) cho phần cất kho: 0,43 nếu lấy số sau phục hồi, 0,94 nếu lấy số vừa lấy ra khỏi kho (🟡, hai stack khác hãng). [Pa21] đo sau vài lần chạy phục hồi, nên 0,43 so sánh hợp lý hơn; **già chậm dần là khả năng thật**.

Chi phí mỗi năm (USD, FC già khi cất 96 µV/ngày, thay FC ở 120% trở xuống):

| Tần suất | z | Bám tải suốt đời | FC êm suốt đời | FC êm, từ 50% thì bám tải | FC êm, từ 100% thì bám tải |
|---|---|---|---|---|---|
| 1 chuyến/ngày | 1,0 | 4.930 | **4.380** | 4.620 | 4.430 |
| | 0,5 | 4.670 | **4.200** | 4.540 | 4.300 |
| 4 chuyến/ngày | 1,0 | 10.970 | **8.280** | 9.410 | 8.500 |
| | 0,5 | 10.450 | **8.090** | 9.740 | 8.530 |

1. **FC êm suốt đời rẻ nhất ở mọi tổ hợp trong vùng có số đo** (3 tần suất × 3 giá trị z × 2 tốc độ già khi cất). Mức lợi so với bám tải gần như không đổi theo z.
2. Khi ngoại suy tới 200% ngưỡng, có hai tổ hợp mà chuyển sang bám tải ở 100% rẻ hơn 0,3–0,4%, không đáng kể.
3. **Vì sao khác [Wa19]** (🟡 suy luận): ở UAV này FC êm còn tiết kiệm H₂ nhờ pin nạp dưới đất gánh một phần tải, lợi ích đó không mất khi FC già; và pin rẻ hơn FC nhiều nên để pin gánh dao động luôn có lợi.

Hạn chế: cùng một z cho phần khi chạy và phần khi cất; chỉ so các cách chuyển một lần, chưa phải tối ưu liên tục như quy hoạch động của [Wa19].

### 8.23 "FC êm" còn cách mức tối ưu bao xa (v0.18)

`scripts/so_voi_toi_uu.py`, kết quả đầy đủ ở [ket_qua/so_voi_toi_uu.txt](ket_qua/so_voi_toi_uu.txt). Mốc so sánh là **quy hoạch động (DP) biết trước toàn bộ tải**: trạng thái (SOC, công suất FC bước trước), bước 10 s, tối thiểu H₂ + hao mòn FC + hao mòn pin, SOC ≥ 0,35. Lời giải DP được bay lại trong cùng bộ mô phỏng, tính tiền bằng cùng công thức. Bảng ghi **đắt hơn DP bao nhiêu %**:

| Trường hợp (gió đo thật) | Bám tải | E (gánh 220 W) | E\* (tính trước chuyến) | E\*v (tính lại khi bay) |
|---|---|---|---|---|
| Mới, 2 h | 85–91 | 7–8 | 7 | 7 |
| Già vừa, 2 h | 44–49 | 9 | 6 | 6 |
| Già, 2 h | 28–32 | 7–8 | 4 | 5 |
| Mới, 1 h | 133 | 30 | 5 | 8 |
| Già, 1 h | 60 | 18 | 5 | 6 |

1. **E\* và E\*v chỉ đắt hơn mức tối ưu 4–8% trong gió đo thật, dưới 2% khi bay êm,** dù không biết trước gió.
2. **Phần còn thiếu gần như hoàn toàn do đổi tải của FC:** lượng H₂ bằng nhau (chênh dưới 2 g), chỉ khác FC già thêm 9–12 so với 8–10 µV. DP giữ FC gần như không đổi suốt hành trình. Lọc chậm hơn (120–300 s) thu hẹp được một phần (§8.19).
3. **Gánh cố định 220 W kém rõ ở chuyến ngắn** (18–30%), vì không dùng hết pin.

Hạn chế: DP tối ưu theo bước 10 s, lưới công suất 61 mức, hao mòn pin tuyến tính theo Ah, nên là gần tối ưu chứ không phải cận dưới tuyệt đối. DP không ràng buộc điện áp: ở chuyến 1 h khi nguồn già, nó để pin xuống 2,95 V/cell. Mọi cách đều giả thiết biết đúng mức già.
