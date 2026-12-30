# Ghi chú đọc toàn văn

Mỗi mục ghi lại nội dung đã kiểm tra trong bài đầy đủ. Số liệu đi kèm vị trí trong bài (Sec./Table/Fig./Eq.). Mã bài trùng với mã trong [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md).

---

## [1] G23: Gao, Lei, Yao, Zhang, Zhang 2023, *Energy* 283:129092 (bản PDF bạn cung cấp, 13 trang, đã đọc toàn văn)

- **Nền tảng** (Sec. 2.1, Table 3): UAV **cánh bằng** hai cánh, 40 kg, sải cánh 4,39 m, dài 2,43 m, bay hành trình 35 m/s, vận tốc thất tốc 18 m/s, độ cao 10–1000 m. Động cơ đẩy phân tán: 4 phân đoạn × 6 động cơ. Có tải nhiệm vụ dạng xung (radar).
- **Hệ nguồn** (Fig. 3, Sec. 2.2–2.3):
  - FCS 8 kW gồm 5 stack Doosan ST 2.2 (mỗi stack 1,6 kW) mắc song song, qua boost converter.
  - Pin Li-ion 80 V 20 Ah **nối thẳng** vào bus 80 V.
  - Mô hình FC dựng từ efficiency map đo trên bench, sai số ≤ ±1,89%. Mô hình pin R-int, sai số ≤ ±2,01%.
- **Mô hình lão hoá FC** (Eq. 5, Table 1, lấy từ Chen, Pei, Song 2015 [34]):
  - ΔVfc = k1·n1 + k2·n2 + k3·t3 + k4·t4
  - Tải quá độ 0,4815 µV(kW/s) (đơn vị in nguyên văn, thiếu dấu chia; hiểu là µV/(kW/s)); start-stop 13,79 µV; idling 8,622 µV/h; công suất cao 10,00 µV/h.
  - Hết tuổi thọ (EoL) khi điện áp giảm 10%.
- **Mô hình lão hoá pin** (Eq. 7–8, Table 2, lấy từ Wang 2011 [37]):
  - ΔQ = M(c)·exp(−Ea/RT)·A^z, với z = 0,55.
  - **Ea = 31700 − 307,3·c** (trong khi Q25 ghi 370,3; xem cảnh báo bên dưới).
  - M = 31630 / 21681 / 12934 / 15512 tại c-rate 0,5 / 2 / 6 / 10.
  - EoL khi mất 20% dung lượng.
- **Hàm chi phí** (Eq. 13–16), phần thưởng r = −(C_H2 + C_fc + C_bat):
  - C_H2: giá H₂ 6,9 USD/kg, cộng phần H₂ tương đương của ΔSoC.
  - C_fc = p_fc·Pmax·ΔV/ΔV_EoL, với p_fc = 560 USD/kW.
  - C_bat = p_bat·E_bat·ΔQ/ΔQ_EoL, với p_bat = 720 USD/kWh.
- **Phương pháp** (Sec. 3–4):
  - Bài toán CMDP giải bằng TD3.
  - State gồm vị trí, độ cao, vận tốc, tư thế, SoC, SoC_ref, P_fc và chi phí. Action là dòng tham chiếu FC.
  - Bộ tối ưu an toàn: giải QP để chiếu action vào miền SoC ∈ [0,4; 0,9], dùng mô hình tuyến tính một bước học từ dữ liệu offline (Eq. 24–26).
  - Ràng buộc FC: dòng 0–200 A, tốc độ thay đổi dòng ±40 A/s.
- **Huấn luyện** (Sec. 5.1): 3 profile bay, mỗi profile 300 s. Gió Dryden. Tải nhiệm vụ 3–4 kW trong 50 s, bật tại giây thứ 150. SoC ban đầu ngẫu nhiên.
- **Kiểm chứng** (Sec. 5.3): mô phỏng trên quỹ đạo tứ giác chưa xuất hiện khi huấn luyện, so với DP (cận trên) và ECMS (cận dưới).
- **Kết quả** (Table 4, đã tự kiểm tra lại phép tính):
  - Chi phí chuyến bay kiểm chứng (USD, theo trục Fig. 16): DP 0,4534; ECMS 0,5526; SDRL 0,4718 (SDRL đạt 96,1% so với DP).
  - SDRL so với ECMS: chi phí H₂ −15,3%, chi phí suy giảm FC −18,5%, tổng chi phí −14,6%. Chi phí suy giảm pin lại **tăng** (0,0095 → 0,0181).
  - Tỷ lệ điểm làm việc FC nằm trong vùng bình thường: DP 99,5%, SDRL 93,05%, ECMS 65,7%.
  - Stress σ: DP 0,107, SDRL 0,129, ECMS 0,140.
  - Không vi phạm ràng buộc SoC trong cả huấn luyện lẫn triển khai (Fig. 9).
- **Hạn chế**:
  - Chỉ mô phỏng. Dữ liệu không được chia sẻ.
  - Chi phí lão hoá là chi phí **trong một chuyến** ngắn: 3 profile huấn luyện dài 300 s (Sec. 5.1); chuyến kiểm chứng cho Table 4 dài khoảng 460 s (🟡 đọc từ trục thời gian Fig. 11–13, bài không ghi số).
  - **SOH không có trong state**, nên chính sách không thích nghi khi FC hoặc pin đã lão hoá tích luỹ. Đây chính là khoảng trống mà đề tài có thể nhắm vào.
- ⚠️ **Cảnh báo**:
  - (1) Abstract ghi "giảm 15,3% suy giảm FC", nhưng Table 4 cho thấy 15,3% là mức giảm chi phí H₂; suy giảm FC giảm 18,5%.
  - (2) Eq. 5 gọi ΔV là "phần trăm" nhưng hệ số lại có đơn vị µV.
  - (3) Hệ số của Gao **khác Q25**: tải quá độ 0,4815 µV(kW/s) (nguyên văn) so với 0,0441 µV/ΔkW; idling 8,622 so với 8,662 µV/h; Ea 307,3 so với 370,3. Cần đọc **Chen 2015** và **Wang 2011** gốc để biết bên nào đúng trước khi dùng các hệ số này.
- **Liên quan: CAO.** Đây là bài duy nhất đã đọc có UAV cánh bằng + FC + pin, với chi phí lão hoá của **cả hai** nguồn nằm trong hàm mục tiêu của EMS.
- **Giới hạn khi dùng lại số liệu:**
  - Khoảng SoC [0,4; 0,9] (Table 3; Sec. 4.2) là ràng buộc tự đặt, bài không nêu lý do hay thử nghiệm cho hai đầu khoảng.
  - Điện trở pin phụ thuộc SoC và khác nhau giữa sạc và xả (Eq. 6, Fig. 5b, cho một cell); R hằng số không phải của G23.
  - Bài không nêu giá trị nhiệt độ pin T_c dùng trong Eq. 7 và không có mô hình nhiệt pin.
  - Eq. 9 in đúng là phép chia T·V/(η_prop·η_motor); dấu gạch phân số chỉ bị mất khi trích chữ từ PDF.

## [8] Pei, Chang, Tang 2008, *IJHE* 33:3829 (đã đọc toàn văn)
- **Eq. 3:** T_f = ΔP / [k_p(P′₁n₁ + P′₂n₂ + P′₃t₁ + P′₄t₂)]. ΔP = 10%: cell giảm 10% điện áp tại dòng giới hạn (dòng ứng với 0,7 V/cell lúc mới), §3.2. Suy ra ngưỡng của bài là 70 mV/cell; mô hình của mình giữ nguyên tốc độ µV nhưng dùng ngưỡng 59,5 mV (10% của 0,595 V), nên với cùng tốc độ thì tuổi thọ ngắn hơn 15% so với cách tính của bài.
- **Xe buýt pin nhiên liệu:** 43000 km; 5 stack, mỗi stack 100 cell × 280 cm² (Chen 2015 ghi 274 cm²). Hết tuổi thọ sau khoảng 1100 h.
- **Phổ tải của xe:** 56 lần chuyển tải/h, start-stop 0,99/h, idle 13 min/h, công suất cao 14 min/h (§3.1). Bài in nhầm "n1 = 0,99"; phải là n₂.
- **k_p = 1,72** (§3.2): tỉ số giữa suy giảm khi xe chạy thực tế và khi chạy cùng chu trình trong phòng thí nghiệm (0,00534 %/h). Fig. 2 không tự khớp: nhãn 0,00917 %/h cho 1,72, còn đường khớp in trên hình (6,875·10⁻⁵ V/h trên 0,7 V) cho 0,0098 %/h, suy ra k_p ≈ 1,84. Giá trị này chỉ dựa trên một xe buýt và một lần thử 100 h trên một stack.
- **Start-stop** (§3.3.1): khởi động → idle 1 phút ở 10 mA/cm² → dừng → purge H₂ bằng N₂ → chờ điện áp về 0. Kết quả **0,00196 %/chu kỳ**.
- **Idle** (§3.3.2): 10 mA/cm², ≤ 0,9 V/cell, ≤ 60 °C, tỉ lượng không khí 2,5, H₂ 1,2. Kết quả **0,00126 %/h** sau khi trừ ảnh hưởng start-stop. Đây chỉ là phần không hồi phục: trong mỗi ngày thử 5 h điện áp còn sụt khoảng 25–30 mV rồi hồi gần hết ở lần chạy sau (Fig. 6, đọc từ hình).
- **Chuyển tải** (§3.3.3): idle ↔ công suất định mức, 2000 chu kỳ/ngày. Đo được 0,0000606 %/chu kỳ, còn **0,0000593 %/chu kỳ** sau khi trừ ảnh hưởng idle và start-stop. Bài nói tốc độ đổi tải làm thay đổi tuổi thọ (§3.3) nhưng không ghi tốc độ đã thử (Fig. 7 không có thang đo), nên hệ số chỉ ứng với tốc độ không rõ đó.
- **Công suất cao** (§3.3.4): công suất định mức ở điện áp giới hạn. Đo được 0,00199%, còn **0,00147 %/h** sau hiệu chỉnh.
- **Kiểm chứng:** tính ra T_f ≈ 1000 h, so với 1100 h thực tế (§3.4). Đóng góp vào suy giảm: chuyển tải 56%, start-stop khoảng 1/3 (Fig. 10).
- **Xả điện áp hở mạch nhanh sau khi dừng:** start-stop chỉ còn 0,0000234 %/chu kỳ, tuổi thọ khoảng 1500 h (§4, Fig. 12). Không xả thì điện áp hở mạch còn > 0,8 V/cell khoảng 5 phút (Fig. 11).
- **Độ chính xác:** các hệ số lấy từ thử nghiệm ngắn (khoảng 25–80 h mỗi chế độ; start-stop khoảng 160 và 250 chu kỳ), tổng sụt áp suy ra từ các đường khớp chỉ khoảng 0,04–7 mV, cùng cỡ hoặc nhỏ hơn độ tản của điểm đo (đọc từ hình), và bài không cho sai số.

## [7] Chen, Pei, Song 2015, *Applied Energy* 142:154 (đã đọc toàn văn)
- **Stack** (§2): 10 kW, 100 A, 100 cell × 274 cm², 60 °C, áp suất khí quyển; dùng trên xe buýt Olympic 2008. Các số định mức không khớp nhau: 10 kW ở 100 A với 100 cell cần 1,0 V/cell, trong khi Fig. 3 cho khoảng 0,7 V/cell và Fig. 1 cho dòng tải cao khoảng 200 A (đọc từ hình).
- **Table 1** (µV mỗi cell): start-stop 13,79/chu kỳ; idling 8,662/h; chuyển tải **0,4185/chu kỳ**; công suất cao 10,00/h; cả chu trình lái 42,16/h.
- **Eq. 3:** phổ tải × Table 1 = 41,44 µV/h, lệch 1,7% so với đo. Kiểm tra lại cho kết quả đúng, nên đơn vị "mỗi chu kỳ" là chắc chắn.
- **Eq. 5:** T_f = ΔV/[k·(n̄₁V′₁ + t̄₁U′₁ + n̄₂V′₂ + t̄₂U′₂)], k ≈ 1,72. Eq. 7–8 là dạng tổng quát cho mọi ứng dụng, với điều kiện suy giảm tuyến tính.
- **Table 2:** hai xe buýt, tuổi thọ dự báo 2600 h và 1900 h. EoL = giảm 10% điện áp tại dòng định mức. Tốc độ in trong bảng là 26,6 và 36,5 µV/h, không khớp với k = 1,72: tự tính từ Table 1 và phổ tải được 32,8 và 34,9 µV/h với k = 1, 56,4 và 60,0 với k = 1,72.
- **§3:** dự báo tuổi thọ còn lại trực tuyến (Eq. 9–23). Cập nhật k hằng tuần và các tốc độ suy giảm mỗi 4 tuần theo điện áp đo. **Có thể dùng làm khung ước lượng SOH_fc trong EMS.**
- **§4:** tuổi thọ kinh tế (Eq. 24–40). Table 4: 50 $/kW, 88 kW, λ = 1,5 (tỉ lượng H₂), α = 6 µV/h, H₂ 6,5 $/kg, V₀ = 0,7 V, η = 0,95; kết quả 5581 h (72,051 $/h).
- **Lỗi trong bài:** §4.1 trỏ sai số phương trình.
- **Không có** giá trị 0,4815 µV(kW/s) hay 8,622 µV/h. Hai giá trị này trong G23 Table 1 là lỗi chép.
- **Giới hạn** (§2): mỗi tốc độ ở Table 1 chỉ thử gần 50 h (tổng khoảng 200 h), và bài ghi kết quả start-stop dễ bị nhiều yếu tố làm nhiễu; dùng cho hàng nghìn giờ là ngoại suy tuyến tính.

## [9] Wang J. et al. 2011, *J. Power Sources* 196:3942 (đã đọc toàn văn)
- **Cell:** A123 26650 LiFePO₄/graphite, 2,2 Ah, hạ định mức xuống 2 Ah.
- **Ma trận thử:** −30…60 °C, DOD 10–90%, xả C/2…10C.
- Ở C/2, DOD gần như không ảnh hưởng khi vẽ theo thời gian (Fig. 3–4).
- **Eq. 5 (C/2):** Q_loss = 30330·exp(−31500/(8,314T))·Ah^0,552. **Table 1:** mô hình riêng cho từng C-rate.
- **Eq. 7, mô hình tổng quát:** Q_loss = B·exp[(−31700 + 370,3·C)/(RT)]·Ah^0,55.
- **Table 3:** B = 31630 (C/2), 21681 (2C), 12934 (6C), 15512 (10C). Ah = số chu kỳ × DOD × 2, tức chỉ tính throughput xả. B chỉ có tại bốn C-rate này và không đơn điệu (10C cao hơn 6C); tác giả nói khó mô tả quan hệ B–C bằng một tương quan toán học đơn giản (§3.3), nên B ở C-rate trung gian không có trong bài.
- **Nhiệt độ:** fit ở 15–60 °C; số liệu 0 °C bị loại (§3.1). Ở C-rate cao, dùng nhiệt độ bề mặt cell (Table 2).
- **Kết luận:** Q25 ghi 370,3 là đúng; G23 ghi 307,3 là sai. Tác giả cho rằng mô hình áp được cho Li-ion khác "nếu cơ chế lão hoá tương tự" (§4).
- **Giới hạn khi áp cho UAV:** C trong Eq. 7 là C-rate xả không đổi của phép thử chu kỳ (1C = 2 A), dòng sạc cố định C/2 (khi xả C/2) hoặc 2C (khi xả nhanh hơn) (§2.1, §3); bài không nói cách chọn C cho profile có dòng thay đổi, nên C-rate đưa vào là lựa chọn của mình (🟡).

## [5] Deng et al. 2026, *GEIT* 100465, bản pre-proof (đã đọc toàn văn) → liên quan TRUNG BÌNH
- **Nền tảng:** UAV **quadrotor**, không ghi khối lượng. Ba nguồn: PEMFC 9 kW + pin 48 V 40 Ah + siêu tụ, mỗi nguồn có DC/DC riêng (Table A1).
- **Nhiệm vụ:** profile tổng hợp 360 s; bản thử có nhiễu, gió giật và bước tải khẩn cấp.
- **EMS:** chia tần số bằng hai bộ lọc EMA (Eq. 26–32): tần số cắt thấp f1 thích nghi theo SOC của pin (Eq. 28–30, danh nghĩa 0,06 Hz), ranh giới trung/cao f2 cố định 0,35 Hz (Table A1) + baseline luật vật lý cho FC (Eq. 33–44) + SAC hiệu chỉnh ±10% (Eq. 46–48).
- **Hàm mục tiêu:** H₂ + ứng suất FC + vi phạm SOC + vi phạm siêu tụ + làm mát (Eq. 23). Các trọng số không công bố.
- **Suy giảm FC:** chỉ là đại lượng thay thế (proxy), không phải mô hình suy giảm điện áp: α_fc tích luỹ |ΔP| và phần công suất vượt ngưỡng (Eq. 22). Không có start-stop, idle hay đơn vị µV.
- **Pin:** không có mô hình lão hoá, chỉ có chỉ số C-rate.
- **SOH trong EMS:** α_fc là phần tử thứ 6 của state SAC (Eq. 45), nhưng **bị đặt về 0 đầu mỗi nhiệm vụ** (Algorithm 1). Đó là ứng suất trong một chuyến, không phải SOH tích luỹ cả đời.
- **Kết quả:** chỉ có hình. Ví dụ Fig. 15: H₂ khoảng 20–21,5 g. Không có bảng số.
- **Lỗi:**
  - Thiếu tham số (trọng số, k1/k2, λ_cool, σ_fc, tốc độ ramp), nên không tái lập được.
  - Một quadrotor dùng FC 9 kW nhưng lại có pha "hành trình".
  - Số phương trình trỏ lệch; còn sót mẫu "Nuclear Physics B".
  - Cân bằng năng lượng đáng ngờ (ước tính của agent, chưa kiểm chứng).
- **Ý nghĩa cho khoảng trống nghiên cứu:** không mâu thuẫn, nhưng buộc câu chữ phải chính xác: đây là bài đã đưa một đại lượng ứng suất FC tích luỹ (trong một chuyến) vào state của EMS.
- **Giới hạn của lần đọc:** bài dẫn tới Supplementary material (kiểm tra dòng pin khi gió giật và độ độc lập lưới của DP, cuối Sec. 4.3) nhưng repo chưa có tài liệu này; các nhận xét "không công bố", "thiếu tham số" ở trên chỉ đúng cho bài chính và phụ lục (Table A1).

## [6] Boukoberine, Donateo, Benbouzid 2022, *IEEE TEC* 37(3):2080 (đã đọc toàn văn; các bảng là ảnh) → liên quan THẤP

*Người viết chính tự đọc trọn phần chữ ngày 24/12/2026; ghi chú dưới đây khớp với bài.*
- **Nền tảng:** multirotor DJI M100 + module FC Intelligent Energy 650 W. Profile tải lấy từ chuyến bay của hexacopter Y6, lặp 5 lần (khoảng 1000 s). Khi mô phỏng, tác giả thêm hai pin để tăng dung lượng và chỉnh lại profile tải theo khối lượng cất cánh, P_prop = K·m^(3/2) (Sec. V, Eq. 6), nên các số H₂ bên dưới thuộc cấu hình đã sửa này.
- **EMS:** chia tần số + luật (FSRB). Tham số tối ưu offline bằng thuật toán di truyền đa mục tiêu: H₂ và độ lệch SOC theo các chế độ CS/CD/CI (Eq. 5).
- **Lão hoá:** **không** mô hình hoá cho cả FC lẫn pin.
- **Kết quả:** chiến lược CS tốn 10,76 g H₂ so với 11,35 g của RB-EMS (−5,2%; bài ghi 5,1%). Phép so sánh không công bằng vì RB-EMS sạc pin từ 70% lên 79%. So với chuẩn thứ hai là RBFL-EMS (logic mờ), CS lại tốn nhiều H₂ hơn (10,76 g so với 10,31 g), do RBFL-EMS xả pin xuống còn 59%; SOC cuối ở phép so sánh này cũng không bằng nhau.
- **Lỗi:**
  - FC "cấp 800 W" trong khi định mức 650 W.
  - Eq. 7 thiếu khối lượng mol và hệ số 2 trong công thức H₂.
  - Con số tiết kiệm €1450 dùng số liệu của Ballard, không phải của module đang thử.

## [4] Yue, Jemei, Gouriveau, Zerhouni 2018, IEEE VPPC (đã đọc toàn văn) → TRUNG BÌNH

*Người viết chính tự đọc trọn ngày 24/12/2026; ghi chú dưới đây khớp với bài.*
- **Nền tảng:** xe điện Tazzari Zero, 698 kg. FC 16 kW làm bộ kéo dài tầm hoạt động; pin LiFePO₄ 80 V 40 Ah nằm trên bus là nguồn chính (Table I). Chỉ mô phỏng, chu trình WLTC Class 2.
- **Dự báo RUL:** particle filter với mô hình hai hàm mũ (Eq. 3; hệ số a, b, c, d không công bố), huấn luyện trên dữ liệu một cell của NASA. EoL pin = mất 30% dung lượng; EoL FC = suy giảm 10% (chỉ định nghĩa, không dùng).
- **EMS:** mờ Mamdani, đầu vào P_dem, SOC, RUL_bat (0–1500 h); 36 luật (Table II). Mỗi khi RUL tụt một mức (dài → trung bình → ngắn) thì tập mờ dòng FC tăng một bậc (ví dụ low → low1 → low2), tức RUL ngắn cao hơn RUL dài hai bậc; riêng khi SOC cao thì FC luôn tắt, bất kể RUL. RUL chỉ đưa vào **một lần**, tại giờ thứ 200. Sức khoẻ FC không vào EMS.
- **Mô hình hao mòn pin dùng để đánh giá** (Eq. 5–7): Ah có trọng số, F(SOC) = 1 + 3,25(1 − SOC)², G(i) = 1 + 0,45 hoặc 0,55·|i|/i_nom.
- **Kết quả:** hao mòn pin giảm 4,75% (Fig. 10; mức giảm tương đối của chỉ số D_bat tính theo Eq. 5–7, suy ra từ thang trục Fig. 10, không phải dung lượng đo được). Cửa sổ mô phỏng chỉ 200 h (giờ 150–350); chính tác giả ghi cần mô phỏng khoảng thời gian dài hơn để có kết quả rõ rệt hơn. Không có số liệu H₂ hay lão hoá FC.
- **Lỗi:**
  - Sai số RUL ghi 6,8% không khớp số liệu (tính lại được 7,5–11,9%).
  - Tên tập mờ giữa Fig. 7 và Table II không khớp nhau.
  - Dữ liệu dự báo (một cell NASA) không khớp với pack thật trên xe.
- **Ý tưởng dùng được:** đưa SOH (chuẩn hoá 0–1) của **cả hai** nguồn vào EMS và cập nhật sau mỗi nhiệm vụ.

## [10] de Hoog et al. 2017, *Applied Energy* 200:47 (đã đọc toàn văn) → không dùng làm mô hình chính

*Người viết chính tự đọc trọn ngày 24/12/2026; ghi chú dưới đây khớp với bài.*
- **Cell:** pouch NMC/graphite EIG 20 Ah, 3,65 V, tối đa 5C (Table 1). 146 cell, 36 điều kiện chu kỳ và 30 cell lưu kho, khoảng 2,5 năm thử.
- **Phần chu kỳ** (Eq. 1): mặt đa thức RCD(FEC, DoD) ở 25/35/45 °C. **Không công bố hệ số.** Ảnh hưởng của SOC trung bình chỉ đo ở 35 °C. Bỏ qua C-rate vì chênh lệch nhỏ trong khoảng C/3–2C (Table 4, dòng sạc: độ dốc 0,0090 / 0,0089 / 0,0102). Kết luận này chỉ cho riêng cell này ở nhiệt độ không đổi (§3.1.2), và tác giả nói ma trận thử không có đủ điều kiện dòng khắc nghiệt (§2.1), nên không dùng được cho dòng trên 2C hay khi nhiệt độ cell thay đổi.
- **Phần lưu kho** (Eq. 4–5, Table 5): f = a·t^b·SOC^c + d·t·SOC. In ra không tái tạo được: t tính bằng ngày, nhưng không ghi đơn vị của T và SOC trong Eq. 4–5, và d3 viết là "001928".
- **Cách cộng:** lão hoá tổng = chu kỳ + lưu kho (cộng chồng). Không có mô hình tăng điện trở.
- **Kiểm chứng:** với chu trình WLTC "normal", dự báo 6,36% so với đo 3,32% sau 17 tháng (lệch khoảng 1,9 lần, Table 7). Theo tác giả, một nguyên nhân có thể là 50% nhiệt độ kiểm chứng (16–35 °C) nằm dưới 25 °C, ngoài miền thử 25–45 °C, và một nguyên nhân khác có thể là khác biệt về thời gian lưu kho giữa bản "normal" và bản tăng tốc (§5.2.4).
- **Lỗi khác:** cột "RMSE" không khớp số liệu; Eq. 1 không có số hạng chéo; khoảng hợp lệ ghi khác nhau giữa abstract và thân bài.

## [11] Götten et al. 2021, *CEAS Aeronaut. J.* 12:589 (đã đọc toàn văn, CC BY)

*Người viết chính tự đọc trọn ngày 24/12/2026.*
- **Phương pháp:** CFD URANS (StarCCM+, Menter SST + EARSM, cường độ rối đầu vào 0,5%; bài không nhắc đến mô hình chuyển tiếp) cho 10 UAV giám sát cánh bằng, 25–630 kg, dựng lại hình học bằng OpenVSP. Cánh dùng NACA 0015 ở góc 0°, nên chỉ có lực cản ở lực nâng bằng 0; hiệu chỉnh sang NACA 4415 bằng ×1,08 cho cánh (hệ số này bài ghi là giả thiết chảy rối hoàn toàn). Không mô hình hoá hệ đẩy.
- **Eq. 1:** C_D,min = C_feq·S_wet/S_ref.
- **Table 3:** C_D0 = 0,030–0,062; C_feq trung bình 0,01084 (0,01115 sau hiệu chỉnh). UAV 1 (25 kg, S = 1 m², S_wet = 4 m²): C_D0 = 0,0516 / 0,0528.
- **Fig. 11, tỉ trọng lực cản trung bình:** càng 28%, turret 19%, cánh 27%, thân 17%, đuôi 5%. Lực cản áp suất chiếm 57–73%.
- **Kiểm chứng:** so với hầm gió Pioneer, sai lệch trong 5% đến khoảng 8° góc tấn.
- **Lỗi:** C_feq trung bình in thành 0,1084; hiệu chỉnh của UAV 5 là +7,5% trong khi bài ghi < 3%; tỉ trọng 53% trong text không khớp 49% trong Fig. 11.
- **Không có** cấu hình VTOL, không có e, không có η.
- **Giới hạn khi đối chiếu:** càng và turret chiếm 36–60% lực cản ký sinh (trung bình 47%), nên C_D0 ở Table 3 là của cấu hình có đủ hai bộ phận này, không so thẳng được với máy bay không mang chúng.

## [12] Mus et al. 2025, *J. Power Sources* 660:238467 (đã đọc toàn văn)
- **Stack:** H3 Dynamics HES A250: 250 W net ở 8,9 A, 37 cell, open-cathode, một quạt vừa cấp O₂ vừa làm mát. Purge kèm ngắn mạch 50–100 ms mỗi 10 s.
- **Điều kiện thử:** buồng khí hậu, 6 điều kiện từ 0 đến 35 °C, RH 9–81%. Không thay đổi áp suất.
- **Eq. 3, quạt:** P_fan = 0,41453 + 28,2302·PWM^2,391 W (R² = 0,9945).
- **Table 3:** ở 35 °C, khô (RH 9%) kém ẩm (RH 75%) 1,36 W tại 1 A và 13,03 W tại 9 A (4,1–5,3%).
- **Table 5:** chênh lệch công suất thô lớn nhất 15,69 W (6,2%) tại 9 A.
- **Fig. 7a:** quạt < 2 W ở 0 °C và 12 °C; ở 25 °C < 5 W (khoảng 3,6 W tại 9 A, đọc từ hình); ở 35 °C và 9 A tốn 12–15,2 W.
- **Fig. 8:** nhiệt độ stack 40–45 °C ở tải cao.
- **Không có** công thức hiệu chỉnh theo môi trường và không nghiên cứu lão hoá.
- **Hạn chế khi dùng cho k_amb:** mức chênh công suất net đã gồm công suất quạt; điều kiện net thấp nhất (35 °C, RH 9%) lại đứng thứ hai về công suất thô vì quạt tốn 15,16 W (5,9% công suất thô).
- **Lỗi nhỏ:** Table 4 hàng 5 A ghi 62,3% nhưng đúng là 62,7%; dòng định mức ghi 8,9 A và 9 A ở hai chỗ.
- **Mức chênh có thể bị đánh giá thấp:** RH của trường hợp ẩm ở 35 °C tụt từ 86,5% (1 A) xuống 68,5% (9 A); tác giả ghi mức chênh ở dòng cao có thể thấp hơn thực tế và 6% công suất thô có thể là cận dưới.

## [13] Pratt, Brouwer, Samuelsen 2007, *J. Propulsion & Power* 23(2):437 (đã đọc toàn văn)
- **Stack:** DCH Enable, thụ động (không quạt), 23 cell × 13 cm², dòng rất thấp (khoảng 11–63 mA/cm² ở các run đưa vào ANOVA, suy ra từ 0,14–0,82 A trên 13 cm²; điểm so sánh 50 Ω ở khoảng 24 mA/cm²).
- **Điều kiện thử:** buồng chân không 10–101 kPa, thiết kế thí nghiệm + ANOVA.
- **Eq. 1, 3–7:** p_O2 = x_O2·P; Nernst; Butler–Volmer với i₀ ∝ p_O2^y, y = 1.
- **Kết quả tại 50 Ω** (đọc từ mặt đáp ứng ANOVA Fig. 2, không phải điểm đo: Table 3 không có run nào ở 70 kPa, hai mức áp gần nhất là khoảng 84 và 44 kPa; các run dưới 16 kPa không đưa vào ANOVA)**:**
  - Giảm áp 101 → 70 kPa: −0,035 V/cell (bài in nhầm "0,35").
  - Giảm áp 101 → 23 kPa: −0,13 V/cell.
  - Áp thấp kèm lưu lượng khí thấp: −0,28 V/cell.
- Nhiệt độ và RH không có ý nghĩa thống kê trong khoảng thử.
- **Lỗi:** dữ liệu thô Table 3 không nhất quán (R ≠ V/I; dòng ghi "039"); điểm áp suất cuối ghi khác nhau: 25,3 kPa (chú giải Fig. 1), 23,3 kPa (Kết luận; trục Fig. 2 ghi ln P = 3,15, 35.600 ft), còn tóm tắt ghi 35.000 ft (suy ra khoảng 23,8 kPa theo ISA, bài không in số này).
- Bài dẫn lại số liệu cấp hệ thống của Plug Power và Ballard; đó không phải số đo của chính bài.
- **Giới hạn:** chính tác giả ghi kết quả áp suất tổng ảnh hưởng mạnh hơn nồng độ (14,6 so với 15,0 V ở 50 Ω) còn nằm trong sai số thí nghiệm (tr. 442; Fig. 3 cho sai số chuẩn khoảng 0,2 V trên điện áp stack).

## [14] Zhou, Ravey, Péra 2021, *Energy Convers. Manag.* 229:113721 (đã đọc toàn văn, bản tải lần 2)
- **Nền tảng:** xe sedan (ADVISOR), PEMFC 30 kW, 300 cell; pin A123 ANR26650M1, 97S10P, 7,4 kWh. EMS dạng MPC + DP với dự báo tốc độ bằng chuỗi Markov học trực tuyến (OL-MC); bước 1 s, H_p = 10 s.
- **Lão hoá FC** (Eq. 5, Table 2): start-stop 13,79 µV/chu kỳ; công suất cao 10,00 µV/h; công suất thấp 8,66 µV/h (ba giá trị này dẫn [7]); chuyển tải **0,0441 µV/ΔkW** (dẫn F16).
  - Ngưỡng vùng: thấp ≤ 0,2·P_max, cao ≥ 0,8·P_max.
  - **Không có** hệ số công suất trung bình 4,881 µV/h, cũng không có ngưỡng P_max/3 mà Q25 dẫn tới bài này.
- **Eq. 21:** chi phí chuyển tải = [α_shift·Σ|ΔP_FC|·ΔT/(1000·N_FC)]/U_EoL,FC·p_stack, N_FC = 300 cell. Phần trong ngoặc vuông là độ giảm điện áp mỗi cell (µV), tức ΔP được quy về **kW trên mỗi cell**.
- **Table 5:** U_EoL = 60000 µV (60 mV/cell, dẫn Hua 2020). Eq. 35: D_FC = ΔU_permitted/(k·ΔU_rate), lấy k = 1.
- **Lão hoá pin:** dùng mô hình Wang 2011 (Eq. 9–10, Table 4: B = 31630 / 21681 / 12934 / 15512).
  - Eq. 11–13: SoH = 1 − ∫|i_cell|dt/(2·N_EoL·Q_cell). Hệ số 2 là do tính cả dòng sạc lẫn xả, nhất quán với Ah chỉ tính phần xả của Wang.
  - EoL pin = mất 20% dung lượng.
- **Kết quả** (WLTP Class 3, Fig. 9):
  - Độ giảm điện áp FC: DP 14,06 µV; MPC tối thiểu chi phí 15,82 µV; MPC tối thiểu H₂ 16,51 µV; luật 17,55 µV (text ghi 17,26).
  - H₂: 0,1709 / 0,1825 / 0,1848 / 0,2287 kg.
  - Trung bình 5 chu trình: chi phí giảm 14,17% so với luật, 2,23% so với MPC tối thiểu H₂; tuổi thọ FC 1638 h, dài hơn chiến lược luật 8,48%.
- **Start-stop chiếm phần lớn chi phí suy giảm FC** (Fig. 10, WLTP: 0,6412 USD, so với 0,0123–0,1614 USD của các nguyên nhân khác). Trong tổng chi phí ở WLTP, start-stop đứng thứ hai sau H₂ (khoảng 36–45%, suy ra từ Fig. 10); chỉ lớn nhất ở chu trình đô thị (UDDS, LA92; Fig. 12). H₂ và start-stop cộng lại chiếm ít nhất 84,87% ở mọi chu trình thử. Phần start-stop bằng nhau ở mọi chiến lược, vì mỗi chu trình lái chỉ có một lần bật/tắt. Khuyến nghị giữ FC luôn bật, công suất tối thiểu khoảng 100 W.
- **Lỗi:**
  - Độ giảm điện áp của chiến lược luật ghi 17,26 µV trong text nhưng 17,55 µV trong Fig. 9.
  - Mục (6) của kết luận viết "non-horizontal road" trong khi mô hình là đường bằng.
  - Các dấu trừ trong Eq. 10, 13 bị mất khi trích xuất text.
- **Giới hạn do bài tự nêu** (tr. 15–16): hệ số start-stop lấy từ [7] có thể quá cao, nên hiệu chỉnh lại theo PEMFC đời mới; giả thiết các nguyên nhân suy giảm tuyến tính theo thời gian và độc lập với nhau có thể chỉ đúng cho dự báo tuổi thọ ngắn hạn.

## [3] Boukoberine, Zia, Benbouzid, Zhou, Donateo 2021, *Energy Conv. Manag.* 236:113987 (bản HAL, đã đọc toàn văn) → LOẠI

- Nền tảng: quadcopter DJI M100 với module Intelligent Energy 650 W. Profile tải lấy từ chuyến bay của một hexacopter Y6 1,9 kg chạy pin (260 s), lặp lại thành 42 phút.
- Chiến lược: RB (FC chạy công suất cố định; tác giả chỉ xét trường hợp thuận lợi nhất, "best situation", khi công suất định mức bằng công suất hover, Sec. 3.1), FSRB (chia tần số + luật theo SOC) và ECMS (hệ số tương đương λ theo SOC, Eq. 1–3, giải bằng fmincon).
- Kết quả: H₂ 22,047 / 22,004 / 21,385 g; ECMS giảm 3% (Table 4).
- **Không có mô hình lão hoá nào.** Câu "kéo dài tuổi thọ" chỉ là nhận định định tính.
- ⚠️ Mâu thuẫn số liệu:
  - Phần mô tả chiến lược RB (Sec. 3.1, Fig. 6 lấy từ hãng) ghi FC cấp liên tục 800 W, trong khi công suất liên tục tối đa của FC là 650 W (Table 3); còn trong mô phỏng RB, FC chạy cố định ở khoảng 585 W (đọc từ hình Fig. 13a, đã tính tổn hao bộ biến đổi).
  - Tải đỉnh 1319 W lấy từ một drone khác.
  - Điện áp FC 21,5 V nằm ngoài dải 25,2–29,6 V của datasheet.
  - Con số "+21,81 phút kỷ lục thế giới" chỉ là ngoại suy tuyến tính 3% × 12 h 7 min.
- Lý do loại: multirotor, không có lão hoá, chất lượng số liệu kém.

## [2] B19: Boukoberine, Zhou, Benbouzid 2019, *Applied Energy* 255:113823 (bản HAL, 56 trang, đã đọc toàn văn) → liên quan THẤP–TRUNG BÌNH

*Người viết chính tự đọc trọn phần chữ ngày 24/12/2026; ghi chú dưới đây khớp với bài.*

- Review rộng, chủ yếu mô tả. Khoảng 1/4 thân bài nói về phân loại và ứng dụng UAV. Trong 176 tài liệu tham khảo, chỉ khoảng 11 bài thực sự về EMS cho UAV.
- **Kiến trúc** (Sec. 3.3.1, Sec. 4, Table 11):
  - FC có hằng số thời gian cỡ giây; tải thay đổi nhanh gây thiếu nhiên liệu, ảnh hưởng tuổi thọ (trích [147]).
  - Kiểu passive có nhược điểm "Sources Reduced lifetime".
  - Không có phương pháp định cỡ.
- **EMS được tổng hợp** (Sec. 4, Table 13): rule-based (Lee 2014 [167]: FC giới hạn 50–180 W, SOC tối thiểu 45%), fuzzy (Zhang 2018 [164]) và một nghiên cứu DP (Bradley 2009 [174]). **Không** có ECMS, MPC hay RL.
- **Lão hoá**: gần như không đề cập. Không có mô hình lão hoá, không có SOH, không có EMS theo suy giảm. Trong phần nguồn lai và EMS, tuổi thọ chỉ được nhắc định tính: cho FC gánh tải ổn định thì kéo dài tuổi thọ FC (Sec. 3.3.3, trích [161]); PMS passive không giữ được SOC tối thiểu của pin nên ảnh hưởng tuổi thọ pin (Sec. 4, nói về [167]). Cửa sổ FC 50–180 W được nêu lý do là giữ FC ở "nominal conditions", SOC tối thiểu 45% là cho "safe operation" (Sec. 4.1), không phải để bảo vệ tuổi thọ.
- Kết luận (Sec. 5): EMS dành riêng cho UAV còn ít, ít được bay thử, năng lực tính toán trên khoang hạn chế. Tối ưu offline theo nhiệm vụ là một xu hướng.
- ⚠️ Lỗi bảng: Table 3 lặp [107]; Table 13 ghi nhầm [23]; Table 10 đảo ngược mật độ năng lượng và mật độ công suất của pin; nhiều lỗi đánh máy.
- **Cách dùng**: trích dẫn làm nền về kiến trúc FC/pin cho UAV, và làm ví dụ cho nhận định "tuổi thọ được nêu là mục tiêu nhưng chưa được giải quyết" ở thời điểm 2019. Một số tài liệu dẫn có thể cần sau: Gong & Verstraete 2017 IJHE (review FC cho UAV cánh bằng nhỏ), Lee et al. 2014 IEEE TAES.

## Q25: Quintana et al. 2025, *Energies* 18(12):3101 (CC BY)

- **Nền tảng** (Sec. 2.3, Table 1): Mugin EV-350, VTOL cánh bằng (4 rotor nâng + 1 pusher), MTOW 22 kg, sải cánh 3,5 m, bay hành trình 21 m/s.
- **Nguồn** (Sec. 2.1): 3×300 W PEMFC, mô hình hoá thành một nguồn 900 W (tối đa 873 W sau bộ biến đổi). LiPo 6S1P 22,8 V 32 Ah (729,6 Wh). Bình H₂ 5 L / 300 bar, chứa 104 g. Có hai kiến trúc: passive (DC/DC đặt ở pin) và active (DC/DC đặt ở FC).
- **Nhiệm vụ** (Fig. 5): khởi động 30 s → cất cánh → hover → chuyển tiếp 1 phút → bay hành trình 3 h → hạ cánh.
- **Mô hình lão hoá FC** (Sec. 2.5, Eq. 4–5, Table 2):
  - Vd = N_ss·v1 + T_low·v2 + N_change·v3 + T_eff·v4 + T_high·v5
  - v1 = 13,79 µV/chu kỳ (start-stop); v2 = 8,662 µV/h (công suất thấp); v3 = 0,0441 µV/ΔkW (chuyển tải); v4 = 4,881 µV/h (công suất trung bình); v5 = 10 µV/h (công suất cao).
  - Vùng công suất: thấp ≤ Pmax/3, trung bình ≤ 2Pmax/3, cao > 2Pmax/3.
  - RUL = ΔV/Vd với ΔV = 0,7 V.
  - Các hệ số lấy từ tài liệu (ref [36,42] trong bài), không đo.
- **Mô hình lão hoá pin** (Eq. 7–11, Table 3):
  - ΔQ = B(c)·exp(−Ea/RT)·Ah^z, với z = 0,55, Ea = 31700 − 370,3·c, T = 298,2 K.
  - B = 31,630 / 21,681 / 12,934 / 15,512 tại c-rate 0,5 / 2 / 6 / 10.
  - Hết tuổi thọ (EoL) khi mất 20% dung lượng.
- **EMS** (Sec. 2.7, Table 4): fuzzy, đầu vào là P_demand (5 mức) và SOC (3 mức), 15 luật. SOH **không** phải đầu vào.
- **Kết quả**:
  - Fuzzy có chi phí vận hành và lượng H₂ thấp nhất (Fig. 14, 16), nhưng FC suy giảm **cao nhất**. Passive suy giảm thấp nhất (Fig. 18).
  - SOH pin gần như không đổi sau 1 nhiệm vụ (Fig. 17a).
  - Tắt FC theo dốc 50% (tuyệt đối): RUL 6390,36 h so với 5628,37 h, tăng 13,54% (Table 6).
  - Thời gian bay tăng 50% so với bản chỉ dùng pin (mô phỏng).
- **Hạn chế** (Sec. 4): hàm thuộc chọn theo kinh nghiệm, mô hình lão hoá chưa kiểm chứng, chưa bay thử. Tác giả đề xuất giới hạn ramp FC, MPC/RL và lập kế hoạch theo nhiệm vụ.
- ⚠️ Phần mở đầu nêu một số con số (15–30%, 23%, 12–18%) lấy từ bài khác mà không rõ nguồn gốc. Câu "EMS dùng sức khoẻ nguồn" ở phần mở đầu không khớp với đầu vào thực tế của bộ fuzzy. **Không trích các con số đó.**

## M24: Mus et al. 2024, *J. Power Sources* 624:235571

- Review tập trung vào UAV cánh bằng dùng PEMFC open-cathode, làm mát bằng khí, dead-end/purge (Table 2: H3 Dynamics, Intelligent Energy, Spectronik).
- Ảnh hưởng môi trường (Table 3):
  - Mất 17% công suất cực đại ở độ cao 3239 m.
  - Mất 65% ở 8500 m (mô phỏng).
  - Mất tới 35% khi độ ẩm giảm.
- Suy giảm tại chỗ (Table 4):
  - Mất 50–60% công suất sau 48 h tiếp xúc NaCl.
  - Suy giảm tăng khoảng 30% khi độ ẩm thay đổi theo chu kỳ.
- Suy giảm theo profile tải (Sec. 3.5.3, theo Han et al.): 100–200 µV/h ở 55 °C; 200–650 µV/h ở 75 °C.
- Table 5: 14 nghiên cứu định cỡ FC/pin cho UAV cánh bằng (bản trước ghi nhầm là 13): 13 nghiên cứu không xét lão hoá hay môi trường, một nghiên cứu (Lapeña-Rey 2017) không đưa vào thiết kế nhưng khi bay thử ở 37 °C thấy stack 200 W chỉ phát được dưới 180 W.
- Dải nhiệt độ cho phép (Sec. 3.4, theo Spectronik): stack hở catốt 0–35 °C, stack kín catốt −10 tới 45 °C. Vì vậy kết quả dưới 0 °C của mô hình chỉ có nghĩa nếu fuel cell được giữ ấm.
- Đọc lại trọn bản tác giả gửi (39 trang) ngày 24/12/2026.
- Sec. 5, hướng tương lai số 3: health-aware EMS.

## L22: Lei et al. 2022, *Aerospace* 9(2):115

- **Nền tảng**: UAV cánh bằng, sải cánh 8,5 m, lớp công suất 700–1000 W.
- **Hệ nguồn**: PEMFC Horizon + pin 18650 10S4P 10 Ah, bus 50 V, mỗi nguồn có một DC/DC.
- **EMS**: rule-based 5 trạng thái, fuzzy Mamdani, và PSO-fuzzy (tối ưu 17 ngưỡng offline). Mục tiêu là H₂ tương đương, kèm phạt để giữ SOC trong khoảng 30–70% (Eq. 17–18).
- **Stress**: dùng độ lệch chuẩn thành phần cao tần (wavelet Haar) của công suất (Sec. 5.3).
- **Kết quả HIL** (Speedgoat, stack và pin thật, profile 30 phút; Table 4):
  - Rule: H₂ tương đương 21,01 g; σ_FC 5,233; σ_bat 6,070.
  - Fuzzy: 18,785 g; σ_FC 4,205; σ_bat 6,569.
  - PSO-fuzzy: 18,25 g; σ_FC 4,040; σ_bat 5,888.
- ⚠️ Công suất stack mâu thuẫn: phần text ghi 1,2 kW, Table 2 ghi 1000 W.

## P23: Pavot et al. 2023, IMAV 2023 pp. 142–147

- **Nền tảng**: UAV cánh bằng Stork, 25 kg, sải cánh 5 m, khoảng 500 W khi bay hành trình, đỉnh 2000 W.
- **Kiến trúc**: lai ba nguồn bán chủ động. FC và siêu tụ đi qua DC/DC (500 W), pin nối thẳng vào bus.
- **EMS**: lọc thông thấp với tần số cắt thích nghi theo SoC siêu tụ (Eq. 1–2).
- **Kiểm chứng**: dùng chu kỳ dòng của một chuyến bay thật (16 kg, 24 phút).
- **Kết quả**: G = 5 so với tần số cố định cho chỉ số biến thiên dòng FC 0,45 → 0,31 (−31%).
- ⚠️ Fig. 7 mâu thuẫn với phần text về G = 3 và G = 10. Text ghi +16% nhưng số liệu thực tế là +19%.
- Link hoạt động: https://intranet.icube.unistra.fr/fr/publications/17913/docs/IMAV2023_Adaptive%20frequency%20control%20strategy%20for%20the%20propulsion.pdf

## Z21: Zhang, Kolmanovsky, Amini 2021, *Energies* 14(5):1304

- UAV cánh bằng nhỏ 1,5 kg, mô hình bay dọc (Eq. 1–5).
- Hệ nguồn: PEMFC 12 cell + pin Li 8S. Điện trở FC phụ thuộc góc leo (Eq. 18).
- Stochastic drift counteraction: chuỗi Markov cho công suất và góc leo; value iteration để cực đại kỳ vọng thời gian đến khi vi phạm giới hạn SOC, H₂ hoặc P_FC. Giới hạn ramp FC 5% mỗi bước.
- Thời gian bay 9890 / 6019 / 8478 s với SOC₀ = 0,8 / 0,2 / 0,6 (Sec. 5.3). SOC hội tụ về khoảng 0,5 (hiện tượng "turnpike").
- Không có lão hoá: điện trở và dung lượng pin là hằng số. Bản đã đọc là manuscript.

## F16: Fletcher, Thring, Watkinson 2016, *IJHE* 41:21503 (CC BY)

- Xe Microcab H4, PEMFC 4,8 kW, pin chì-axit 2 kWh.
- **SDP**: hàm chi phí = H_FC·V_fuel + D_FC·V_FC + phạt điện áp pin (Eq. 17).
- **Mô hình suy giảm FC** (Eq. 12–15, Table 2), tính theo mỗi cell:
  - Công suất thấp 10,17 µV/h; công suất cao 11,74 µV/h.
  - Quá độ 0,0441 µV/ΔkW.
  - Start/stop 23,91 µV/chu kỳ.
  - Bản text trích xuất in đơn vị "mV", nhưng về mặt vật lý phải là µV.
- **Kết quả**: chi phí suy giảm −12,3%, tải quá độ −94%, nhiên liệu +3,5%, tuổi thọ 616 → 702 h (+14%). Khoảng 92% suy giảm đến từ start/stop.

## B24: Bankati 2024, luận án tiến sĩ UQTR / FEMTO-ST (chưa đọc kỹ chương I)

- **Hệ thống**: 4 stack Horizon 500 W + pin 72 V 20 Ah, chu kỳ WLTP thu nhỏ.
- **Phân bổ công suất**: lọc thông thấp 10 mHz chia giữa FC và pin. SOC giữ trong khoảng 40–60%.
- **Daisy-chain xoay vòng**: cứ 5 h xếp lại các stack theo RUL dự báo (dùng mạng BPNN).
- **Lão hoá FC**:
  - Calendar (Jouin 2015, Table 4).
  - Cycling (Dépature 2017, Eq. 19–21): δ = (δ0/3600)[1 + α/Pnom²·(P − Pnom)²], với δ0 = 4,4×10⁻⁵ và Δ_switch = 10⁻⁴.
- **Lão hoá pin** (IEEE VTS 2017, Eq. 14–16): Δbat = (1/Qmax)∫|f(SOC)·g(i)·i|dt, với f = 1 + 3,25(1 − SOC)².
- **Kết quả** (Table 8): tuổi thọ hệ thống 62,11 h so với 25 h khi chia đều tải.
- ⚠️ Xếp theo Pmax đo được cho kết quả gần như bằng xếp theo RUL dự báo, nên dự báo RUL không đem lại lợi ích rõ rệt. Lão hoá được tăng tốc khoảng 200 lần trong mô phỏng.

## A25: Abdollahi et al. 2025, arXiv:2511.11180

- Review PHM cho PEFC, chủ yếu trong ô tô.
- §4.3: phần lớn EMS FC/pin dùng mô hình suy giảm như ràng buộc cứng, không điều chỉnh động. Phần lớn phương pháp đa stack giả định tải không đổi.
- §5: EMS theo sức khoẻ cần xử lý lão hoá phụ thuộc lẫn nhau giữa FC và pin.

## C25: Çinar, Ignatyev, Zolotas 2025, *Aeronautical J.* 129:1468

- Chỉ 4 nghiên cứu kết hợp EMS với lập đường bay: Tian 2022 (IJHE), Yao 2023 (Energy), Tian 2024 (IJHE), Tian 2024 (AST). Tian 2024 (AST) là bài 30 [Ti24], đã đọc trọn 23/12/2026. Ba bài kia là bài 34 [Ti22], 35 [Ya23] và 36 [Ti23], đã đọc trọn 24/12/2026: không bài nào xét nguồn đã già.
- Chưa có nghiên cứu thực nghiệm nào về lập đường bay theo năng lượng cho UAV hydro (Table 6).

## K26: Kayaoğlu et al. 2026, *Materials* 19(12):2548. Dùng thận trọng

- Quadcopter 5,8 kg, PEMFC 500 W, LiPo 4S 8 Ah.
- **MPC** (Eq. 16): trọng số 1 / 0,25 / 0,08 / 0,15; tầm dự báo Np = 10; ramp FC 20 W/s.
- **Độ nhạy lão hoá** (Sec. 4.6): mức sụt điện áp là **giả thiết** (300 µV mỗi cell mỗi chuyến, hoặc dạng phi tuyến, giảm 3,2% sau 100 chuyến); thời gian bay từ 220–224 còn 215,6 phút, bài ghi còn hơn 97%. Bộ điều khiển không được báo mức già; không xét pin già, cất kho hay thay linh kiện. *(Tự đọc trọn ngày 24/12/2026, bản trên PubMed Central.)*
- ⚠️ Bảng 5 không cân bằng năng lượng. Tải đỉnh 704,5 W vượt quá khả năng FC + pin mà vẫn báo "không thiếu công suất". Đơn vị tốc độ lão hoá không rõ ràng.

## M24b: Montazeri, Kulkarni, Fink 2024, arXiv:2404.08497

- Mô hình điện hoá Daigle–Kulkarni. Suy giảm biểu diễn qua q_max và R0, lấy ngẫu nhiên cho mỗi chuyến bay.
- Dynaformer suy ra trạng thái sức khoẻ ngầm (PC1, PC2) từ 20 s dữ liệu đầu.
- DQN với state [PC1, PC2, V, x, y, i]. Action là điểm đến tiếp theo và độ cao. Phạt nặng khi chạm EOD (Eq. 1–3).

## C17: Chrétien et al. 2017, arXiv:1710.08812

- Pmax giảm tuyến tính theo thời gian sử dụng. Phân bổ tải giữa các stack theo RUL bằng tối ưu lồi (Mirror Prox).
- 3 stack ở tải 40%: thời gian vận hành 1745 h so với 1147 h (Fig. 5–6).

## W25: Wu et al. 2025, *Aerospace* 12(12):1097 (tổng quan)
- Đọc mục 1–3.3, thảo luận, kết luận và tài liệu 80–123 (tài liệu 1–79 chưa đọc).
- Bài UAV có lão hoá được dẫn: Ma 2023 IEEE TIE (bài 15), G23 (đã có), Yan 2025 IEEE TTE (bài 16), Cheng 2021 IJES (bài 17; đọc gốc cho thấy không có mô hình lão hoá).
- Kết luận chính: các EMS UAV hiện nay "health-unaware". Hàm mục tiêu đề xuất J = w1·H₂ + w2·Bat_deg + w3·FC_age nhưng không định nghĩa hai số hạng sau.

## [15] Ma et al. 2023, *IEEE TIE* 70(9):9046 (đã đọc toàn văn) → LOẠI
- MPC giảm tổn hao nội bộ FC (mô hình Nehrir–Wang, hệ số trong Table I) và pin (Eq. 18: P1·I² + P2·I/SOC² + P3, hai bộ hệ số riêng cho P_bat ≥ 0 và P_bat < 0, Table II) cộng H₂, kèm "quỹ đạo vận hành" FC dạng a·e^{bI} + c·e^{dI} đổi theo pha bay (Table IV).
- HIL bằng dSPACE; **FC nhiều khả năng được giả lập bằng nguồn dòng điều khiển**: bài chỉ viết nguồn dòng "có thể được dùng" để giả lập FC (Sec. V), ảnh bệ thử (Fig. 11) có nguồn dòng mà không thấy stack; bài không nói rõ kết quả đo bằng cấu hình nào. FC 50 cell 26 V/38,5 A, pin 24 V 10 Ah, 4 động cơ 200 W, profile 1000 s, đỉnh 800 W. Table VI ghi W = 5000 N, không khớp công suất 800 W.
- Lão hoá: không có mô hình. "Lặp profile 3600 lần để có điện áp sau 1000 h" theo [21] của họ, không cho phương trình. Kết quả mâu thuẫn: phần chữ (Sec. V-B) ghi 25,75 V (LOMPC) và 27,72 V (ECMS), nhưng đường vẽ Fig. 16d (trục 25,65–26 V) cho LOMPC ≈ 25,75 V, cao hơn ECMS ≈ 25,71 V (đọc từ hình); 27,72 V vượt cả điện áp danh định 26 V (Table V) nên nhiều khả năng là lỗi in. Table VII lại ngược với hình: sụt áp 0,28 V (LOMPC) > 0,25 V (ECMS) nhưng ghi "tối ưu 12%".
- "Stress" là thành phần tần số cao (wavelet) của công suất: 5,15 so với 12,43 (FC). Không quy đổi ra µV.
- Giới hạn khi đọc: theo đường vẽ Fig. 16d, LOMPC sụt áp ít hơn ECMS (≈ 0,25 V so với ≈ 0,29 V sau 1000 h, suy ra từ hình), nên các mâu thuẫn trên không phải bằng chứng LOMPC kém hơn; lý do loại là bài không cho phương trình hay tốc độ suy giảm và số liệu tuổi thọ không nhất quán.

## [16] Yan et al. 2025, *IEEE TTE* 11(1):337 (đã đọc toàn văn) → THẤP

*Người viết chính tự đọc trọn ngày 24/12/2026; ghi chú dưới đây khớp với bài.*
- Hexacopter, PEMFC Zonetron 1,26 kW hở catốt 24 cell, pin 6S. Trọng tâm là cấu trúc DC/DC chuyển được buck/boost/nối thẳng và chọn cỡ; EMS dựa luật chỉ có trong Fig. 11b.
- Mô hình suy giảm FC (Eq. 12–14, dẫn Chen 2015 và Quan 2021): 63,2 µV/kW·h (không có ở Chen), 13,79 µV/lần khởi-dừng (đúng), 0,0441 µV/ΔkW (không phải 0,4185 µV/chu kỳ của Chen). EoL 0,066 V/cell. Eq. 12 không có công suất dù đơn vị theo kW·h (sai thứ nguyên). Mẫu số Eq. 12–14 là U_cell_limit·N_cell = 0,066 V × 24, trong khi 13,79 µV của Chen là theo từng cell: chuẩn hoá không nhất quán, không phải sai thứ nguyên.
- "4,86%" tính từ các phương trình trên cho một profile 40 phút; phần thân (tr. 345) gọi là "tuổi thọ tăng", phần kết luận (tr. 346) gọi là "tốc độ suy giảm chậm hơn". Thử nghiệm trên bàn + Simulink, không bay, không HIL. Hai trường hợp so sánh dùng cùng một EMS (tr. 345), nên 4,86% (cũng như 6,58% H₂ và 14,58% điểm hiệu suất cao) là lợi ích của đổi cấu trúc và cỡ pin/bình H₂, không phải của EMS.
- Không có lão hoá pin, không có nhiệt, không tích luỹ qua nhiều chuyến. Một số chỗ không nhất quán: dung lượng pin ghi "W" thay vì Wh; 626,9 kJ là kết quả tối ưu, còn pack 177,6 Wh suy ra 639,4 kJ; 7170,56 kJ (tr. 341) bằng 1195,1 W × 100 phút, không nhân k = 1,2 của Eq. 4; 95,97 kJ cho 120 s (tr. 341) chỉ bằng 1599,5 W × 60 s.

## [17] Cheng et al. 2021, *IJES* 16:210919 (đã đọc toàn văn) → LOẠI

*Người viết chính tự đọc trọn ngày 24/12/2026; ghi chú dưới đây khớp với bài.*
- UAV cánh cố định, profile tải lấy từ Zhang 2018; PEMFC 1 kW (mô hình Jia 2009), pin mạch PNGV. So sánh mờ, PMP, PMP cải tiến, DP: H₂ tương đương (Table 2) 5,79 / 5,46 / 5,48 / 5,72 g.
- Không có mô hình lão hoá; "độ bền" là phạt L2 = β1·P_fc + β2·ΔP_fc² (β = 0,0003; 0,0005). Chỉ mô phỏng 1 chuyến.
- Điểm nghi vấn, chưa chắc là lỗi: DP kém hơn PMP (bài không giải thích; hàm chi phí khác nhau, và chỉ DP bị buộc SoC cuối = SoC đầu).
- Lỗi: Eq. 34 dùng max thay min; hằng số Nernst in là 1,299 (Eq. 2; nghi in nhầm của 1,229, nhưng 1,229 chưa có nguồn đã đọc và chưa đối chiếu tài liệu gốc [28] Jia 2009); kết luận nói 3 EMS nhưng so 4.
- Hạn chế: bài không định nghĩa cách quy đổi "H₂ tương đương" và SoC cuối khác nhau (đọc từ đồ thị Fig. 9: mờ ≈ 0,88; DP ≈ 0,80; PMP ≈ 0,65; PMP cải tiến ≈ 0,66), nên không kiểm chứng được bốn số H₂ trên là so sánh cùng điều kiện.

## Rostami et al. 2025, *Sci. Rep.* (loại)
- UAV cánh bằng FC/pin, EMS fuzzy + RL + Harris Hawk. Không có mô hình lão hoá. Eq. 29: E_demand = P_load(1 + 0,01·V_wind + 0,005·T + 0,002·H), hệ số "đặt trong code". Bài tự nhận profile công suất hằng hoặc tuyến tính, L/D hằng, không kiểm chứng bay thật.

## Nhóm liên quan thấp: S21, K26b, A24, G16, S25

Tóm tắt ý dùng được đã ghi trong bảng A3 của file tổng quan.

---

# Nguồn tham số mô hình (v0.2)

Mỗi bài dưới đây đã được đọc toàn văn, hoặc đọc toàn bộ các chương liên quan (có ghi rõ). Mã bài theo mục E của [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md). Giá trị đã dùng và cách dùng nằm trong [mo_hinh.md](mo_hinh.md).

## Khí động và hệ đẩy
- **NS12**:
  - e_theo = 1/(1 + f(λ − Δλ)·A), Eq. 17/38; f(λ) theo Eq. 36; Δλ ≈ 0,093 với cánh không vuốt, Eq. 37.
  - e = e_theo·k_e,F·k_e,D0·k_e,M (Eq. 39a); k_e,F = 1 − 2(d_F/b)² (Eq. 40); k_e,D0 = 0,804 cho máy bay hàng không chung (Table 3).
  - Dạng Kroo, Eq. 39b: e = 1/(Q + 0,38·C_D0·πA).
  - Raymer, Eq. 32: e = 1,78(1 − 0,045A^0,68) − 0,64, sai số trung bình 15%.
  - Áp cho AR = 12,25, độ vuốt cánh 0,45–1: Eq. 39a cho 0,73–0,78; Eq. 39b cho 0,55–0,68 khi C_D0 = 0,03–0,05; Eq. 32 cho 0,70.
  - Sai số trung bình so với e của các máy bay thật ở phụ lục A: dưới 4% với Eq. 39, 15% với Raymer. Không có UAV nào trong phụ lục; máy bay cánh quạt A = 9–11 có e = 0,75–0,80.
  - K = 0,38 rút từ DC-8 và DC-9 (theo Kroo), các tác giả cho biết khớp cả với máy bay cánh quạt và máy bay hàng không chung.
  - *Người viết chính đọc lại trọn 19 trang ngày 24/12/2026.*
- **We24:**
  - FliTePlat 5,5 kg, AR ≈ 7,9.
  - Table 2: hầm gió C_D0 = 0,0503, K = 0,0764; bay lượn tự động C_D0 = 0,0552.
  - §3.2: η_tot = 0,7.
  - §4: rotor dừng cộng thêm ΔC_D 0,01–0,03 tuỳ hướng cánh quạt.
- **Re22:**
  - beVTOne 10 kg, CFD.
  - Table 4.2: máy bay sạch C_D = 0,0158.
  - Table 4.3: thêm boom + rotor dừng (cánh quạt xuôi dòng) cho C_D = 0,0227 (+44%).
  - Table 4.5: cánh quạt vuông góc dòng cho +59%.
- **He19:** cộng dồn lực cản: C_f = 0,455/(log Re)^2,58, hệ số hình dạng theo Hoerner, Q_p ≈ 1,30 (Eq. 2.1.5, 2.2.3, 2.3.4–5, §5.3). Báo cáo sinh viên.
- **BS11:** η_max từ 0,28 (cánh quạt kém) đến 0,65 với cánh quạt 9–11″.
- **Da20:** cánh quạt 16×8: η_max ≈ 0,81 tại J = 0,53; 13×6,5: 0,74. *(Tự đọc trọn phần chữ và xem hình của hai cánh quạt này ngày 24/12/2026.)*
- **R16** *(tự đọc trọn ngày 24/12/2026)*:
  - FM tăng dần theo vòng quay ở cả năm loại cánh quạt, nên P ∝ T^1,5 chỉ là gần đúng.
  - FM = T^1,5/(√(2ρA)·P_mech).
  - Fig. 42: FM tới 0,72.
  - η motor+ESC: 72–78% (Fig. 35, 40).
  - Lực cản xuống do tay đỡ: 5–15%.
- **MP25** *(tự đọc trọn ngày 24/12/2026)*, bản đã bình duyệt của preprint MP24 (*Drones Auton. Veh.* 2025, 2:10002): cánh quạt đồng trục 26 và 29″, motor T-Motor U8 (hiệu chỉnh lại thành Kv80), ESC Alpha 60 A, pin 6S. Hiệu suất từ điện (đo ở nguồn vào, nên gồm cả ESC) sang cơ thấp ở vòng quay thấp rồi ổn định ở 0,87–0,89 (§3.6, Fig. 9). Cặp đồng trục mất 17–24% lực nâng so với hai cánh quạt riêng (§3.3); FM của cặp cao nhất 0,59–0,64 (§3.7).
- **RN22:** η_ESC = I_AC/K_ηI + ω/K_ηω + K_η0 (Table 1).
- **Da18** *(tự đọc trọn ngày 24/12/2026)* Table 2: autopilot + DAQ 5 W; TX1 10 W; camera 0,73 W; FLIR 3,3 W.

## Pin

### Mô hình nhiệt pin (đợt đọc 13/12/2026)
- **[Tat] Grepow / Tattu:** 3420 g, 218 × 121 × 63 mm, 10C, ≥ 150 chu kỳ, khoảng 240 Wh/kg; dòng HV sạc tới 4,35 V/cell. Không có điện trở trong, giới hạn nhiệt độ, đường V_OC. Các trang gensace, rcdrone, genstattu không mở được (429/403/404).
- **[St22] Steinhardt 2022** *(tự đọc trọn ngày 24/12/2026)***:** c_p toàn cell 795–1720 J/(kg·K) trên mọi dạng cell; trung vị pouch 1168 (12 phép đo), trụ 912, lăng trụ 1041; LCO pouch 1091 ± 45 (Table 6, No. 41). c_p tăng khoảng 0,2%/K; SOC làm đổi −4 đến +7%.
- **[Al18] Allafi 2018:** cell lăng trụ LFP 10 Ah trong buồng nhiệt. h = 8,09 W/(m²·K) khi mô hình hoá bức xạ riêng (ε = 0,70), 13,0 nếu gộp bức xạ vào h (§7.1). Có quạt: h ≈ 48, đỉnh 52 (§7.2, Fig. 7D). Mô hình một khối được kiểm chứng bằng đo đạc.
- **[Sp23] Spitthoff 2023:** cell pouch LCO Melasta 6,55 Ah. dU/dT ≈ −1,0 đến +0,3 mV/K theo SOC (Fig. 4). Ở đầu đời, nhiệt thuận nghịch (khoảng 2 kJ mỗi lần xả) lớn hơn nhiệt không thuận nghịch ở 1C; ở 2C chỉ khi 15–45 °C (Fig. 5). h buồng thông gió 18 (bài ghi nhầm đơn vị W/mK).
  - *Đọc lại trọn bài ngày 24/12/2026:* số chu kỳ tới khi còn 85% dung lượng (Fig. 14a, Table 2; đọc trên hình): sạc 1C 417 (5 °C), 1646 (15), 1177–1468 (25, bốn cell), 751 (35), 331 (45); sạc 2C 219, 1315, 907–941, 432–518; sạc 3C 745 (15), 797 (25), 432 (35). Điện trở trong lúc đó so với lúc mới (2,52 mΩ): ×1,28 (5 °C), ×1,97 (15), ×2,95 (25), ×4,0 (35). Dùng ở mo_hinh.md §6.3 để kiểm tra mô hình lão hoá pin.
- **[TAR24] Shcherban & Eremenko 2024:** kiểm định thống kê mô hình xả (ISO 5725). Pack LiPo 3S trong buồng 25 °C, bề mặt 22,6 → 36,7 °C trong 5 phút rồi giảm còn 34,7 °C ở phút 8 (Table 3, 9). Không có dòng điện, dung lượng, tham số nhiệt.
- **[Bi23] (đọc lại):** cell VTC6 18650, 22 cell, 21.392 chu kỳ; dừng khi < 2,5 V hoặc > 70 °C; nghỉ đến < 27 °C sau xả. Nhiệt độ chỉ có trong Fig. 7 và bộ dữ liệu (CC BY 4.0, doi:10.1184/R1/14226830). Có thể dùng bộ dữ liệu để **kiểm chứng định tính** mô hình nhiệt + lão hoá trên profile kiểu VTOL.

- **[Tr14] Troxler 2014 (bài 18):** cell LiPo pouch Kokam 4,8 Ah (còn 4,63 Ah, 2 năm tuổi), EIS 0,1 Hz–10 kHz, mạch L–R_s–(R_SEI‖C)–(R_ct‖CPE). R_s và R_ct đều giảm theo Arrhenius; R_ct ở −13 °C gấp khoảng 90 lần R_s và giảm 250 lần từ −13 đến 55 °C. Eq. 1: E_a(R_ct) = 65,47 kJ/mol, T_ref 298,15 K, R² = 0,999 (50% SOC). Fig. 9 (đọc hình): R_ct ≈ 250 / 6 / 1 mΩ ở −13 / 25 / 55 °C; R_s ≈ 2,83 / 1,60 / 1,33 mΩ. dU/dT tuyến tính theo T, từ khoảng −0,5 đến +0,1 mV/K theo OCV (Fig. 11), cùng chiều với [Sp23]. Gradient nhiệt làm cell hành xử như cell nóng hơn T trung bình. Hạn chế: chỉ đo không tải, một SOC cho E_a.
- **[Ma99] Maleki 1999 (bài 19):** cell Sony 18650 LCO/cacbon cứng 1,35 Ah. c_p toàn cell đo đoạn nhiệt 1,04 ± 0,03 J/(g·K) ở 3,75 V, 0,96 ± 0,02 ở 2,75 V (Table III), không đo theo nhiệt độ. Phương pháp làm nguội cho 0,80 (thấp khoảng 20%; số tham chiếu thép "4,65" in sai, phải là 0,46). k (flash xenon, k = α·ρ·c_p): chồng điện cực có điện phân 3,4 W/(m·K) xuyên lớp, khoảng 20–28 dọc lớp (Table IV; một số số trong bản trích bị dính thêm chữ số "1"). h = 13,45 là của hộp xốp nhiệt lượng kế, không dùng cho pack. Không có số liệu nhiệt phản ứng. Hạn chế của k = 3,4: chỉ α được đo (nhiệt độ phòng, một bộ PE/Sp/NE dày khoảng 0,4 mm, không có vỏ cell và mặt tiếp xúc giữa các cell), còn ρ và c_p tính từ số liệu thành phần của tài liệu khác; khi không có điện phân, k chỉ 1,90–2,36 (flash) và 0,33–0,66 (đo trực tiếp, tác giả ngờ bị mất nhiệt).

### Lão hoá pin trên UAV
- **R26 Robin 2026:** GEE + rừng ngẫu nhiên trên dữ liệu [Bi23]. Dung lượng giảm 2,468 điểm % mỗi 100 chu kỳ nhiệm vụ, cong mạnh. 20/21 cell bị giới hạn bởi điện trở trước dung lượng. Eq. 22 (DoD, C-rate sạc, Arrhenius) **không công bố hệ số**. Phần lớn bài là lập lịch đội pin, không phải mô hình vật lý.

- **CA15:**
  - Cell 15 Ah NMC-LMO/graphite; nhiệt độ 30 và 45 °C dùng để fit, số liệu 10 °C bị loại; SOC_min 25–45%; sạc tới 5C.
  - Eq. 10–12: z = 0,48, E_a = 22406 J/mol; a_C như trong mo_hinh. Eq. 8 (chỉ fit theo Ratio) dùng 145 thay cho 137.
  - Eq. 20–23: E_a,R = 51800 J/mol; tăng điện trở tuyến tính theo Ah.
  - Tốc độ sạc không có ý nghĩa thống kê với dung lượng (§3.1).
- **[Di19b] Diao, Saxena, Pecht 2019 (bài 37)** *(tự đọc trọn ngày 24/12/2026, xem cả 8 hình)*, *J. Power Sources* 435:226830: bài gốc của bộ dữ liệu [DOE].
  - 192 cell LCO/graphite dạng túi, 3,36 Ah, 3,0–4,4 V, dòng liên tục lớn nhất 2C; 24 điều kiện × 8 cell: 10, 25, 45, 60 °C; xả 0,7C, 1C, 2C; sạc ngắt khi dòng còn C/5 hoặc C/40 (C/40 là khuyến nghị của hãng). Sạc hai bậc: 1,5C tới 4,2 V rồi 1C tới 4,4 V.
  - **Dòng xả không ảnh hưởng** tới mức mất dung lượng theo chu kỳ, từ 10 tới 45 °C và tới 2C (§4); ở 60 °C, 2C thì nhanh hơn hẳn. Khớp với phép khớp của mình (mũ −0,06).
  - **Sạc tới dòng nhỏ hơn thì già nhanh hơn, nhưng ít:** C/40 so với C/5 ở chu kỳ 500 mất thêm 2,13 điểm % (10 °C) và 2,76 điểm % (25 °C); tác giả kết luận ảnh hưởng này là rất nhỏ ở hai nhiệt độ đó, và chỉ lớn khi nóng (§5). Tính lại từ bảng rút gọn của mình cho đúng 2,76 ở 25 °C, còn ở 10 °C chỉ được 1,73.
  - Điểm gãy: 60 °C khoảng chu kỳ 250 (C/5), 45 °C khoảng 550 (C/40); 10 và 25 °C chưa gãy khi dừng thử, nhưng tác giả cho rằng rồi cũng gãy (§3).
  - Mô hình hai số hạng luỹ thừa (Eq. 6, Table 3), ngoại suy ra mức mất 20% ở 25 °C sau khoảng 1030 chu kỳ khi sạc tới C/40 (đọc Fig. 7a). Ở 10, 45 và 60 °C là khoảng 1210, 615 và 150 chu kỳ. **Chỗ lệch trong bài:** Table 3 ghi số mũ b₁ = 0,774, nhưng Fig. 7(b) và chính số đo ứng với khoảng 0,71; K₂, b₂ trong bảng cũng không cho lại Fig. 7(c).
  - **Cell cùng loại dùng điện giải polymer gel** (18 cell, khoảng một tháng): ở 25 °C già như cell thường; ở 45 °C (250 chu kỳ) và 60 °C (150–200 chu kỳ, đã mất 25–31%) già nhanh hơn nhưng **chưa có điểm gãy** (Fig. 8). Nên chưa chắc pin LiPo nào cũng gãy; bằng chứng nặng nhất là phép thử 60 °C.
  - Không chọn dưới 10 °C vì sợ mạ lithium khi sạc lạnh (§2).
- **CR06:**
  - Cell PL-383562, 850 mAh.
  - Eq. 2–7 cho v_OC, R_series, R_TS, C_TS, R_TL, C_TL; sai số ≤ 21 mV.
  - Tham số gần như không đổi trong khoảng SOC 20–100%.
- **DN23** *(tự đọc trọn ngày 24/12/2026)*: pack LiPo 4S1P Multistar 10 Ah. Xung xả 400 s ở 2, 4, 6, 8 A, tức chỉ tới 0,8C (Table 1); R = ΔU/ΔI lúc ngắt dòng = 20,48 / 21,24 / 20,46 / 20,51 mΩ, trung bình 20,7 (Table 2), tác giả coi là không đổi theo dòng. Quy về 6S 32 Ah: 20,7 × 6/4 × 10/32 = **9,7 mΩ** (🟡). Không xét nhiệt độ và tuổi pin (§7).
- **Sa25:** pack 6S 16 Ah. R_i dao động ≤ 9%. Khuyến nghị "Model 2.1": OCV(SOC) + R hằng số. Bài không cho số.
- **Ho24** *(tự đọc trọn 46 trang ngày 24/12/2026)*: hai UAV tám cánh quạt của NASA bay thật, pack LiPo 6S2P. R_s = 0,015 Ω (mô hình mạch, Table 6), R0 = 1,727·10⁻² Ω (mô hình điện hoá, Table 8), khớp từ xả C/50, xả 1C và xả theo tải bay.
  - **Đính chính ghi chú cũ:** q_max = 1,5644·10⁵ C (43 Ah) là tổng lithium trong mô hình điện hoá, **không phải dung lượng**. SOC = q_n/(0,6·q_max) (Eq. 8, A.31), nên dung lượng nhiều nhất là 26 Ah; khớp lại đường xả chậm (Fig. 16) thì khoảng 23 Ah (🟡 tính tay). Quy về 32 Ah: 17,3 × (22…26)/32 = **12–14 mΩ**, không phải 23.
  - Tác giả nới R0 lên để mô hình khỏi mất ổn định (§7.1, §9.3), nên số này có thể hơi cao.
  - Ước lượng năng lượng còn lại khi bay thật sai khoảng ±10 tới ±15% (§10), sai hơn nữa khi pin cạn qua đoạn gãy của đường xả. Ngày dưới 21 °C, mô hình không xét nhiệt độ đoán điện áp cao hơn thực tế (§8.1).
  - Table 5 in ba dòng cùng nhãn R_sp0.
- **Ku18** (đọc trọn 9 trang ngày 23/12/2026): UAV cánh bằng Edge 540 (tỉ lệ 33%, hai động cơ, pack LiPo), NASA. SOC 30% là mức lúc **bắt đầu** trình tự hạ cánh, chọn sao cho còn đủ ít nhất hai lần bay lại mà không quá dòng, quá nhiệt; dựa trên thử dưới đất và phán đoán của bộ phận an toàn bay (tr. 2). Yêu cầu: báo trước 2 phút, sai số SOC dưới 5% ở ít nhất 90% số lần thử, thử ít nhất 20 lần (tr. 7). Khi pin đổi theo tuổi chỉ cập nhật q_max và R_s (tr. 4). Bài hứa phân tích khoảng 10 chuyến bay nhưng phần kết quả (mục VII, VIII) để trống, nên không có số về độ chính xác. Hạn chế khi dùng: Edge 540 không hạ cánh thẳng đứng
- **ZZL19:** R0 tăng khi nhiệt độ giảm; R0 phẳng khi SOC > 20%; OCV ít phụ thuộc nhiệt độ. Chỉ có hình.
- **TD09:** V = E0 − R·i − K·Q/(Q − it)·(it + i*) + A·exp(−B·it); tham số rút từ 3 điểm trên datasheet (Eq. 6–8).
- **Sm17:** Q = min(Q_Li, Q_neg, Q_pos), Eq. 1–18; cần hàm U₋(SOC). Văn bản trích xuất bị vỡ phương trình, khi dùng phải đối chiếu PDF.
- **Sx20** Ch. 3 Eq. 3.2: NDC = 100 − 3,25·SOC_mean·(1 + 3,25ΔSOC − 2,25ΔSOC²)·(EFC/100)^0,453.
- **Bi23:**
  - Cell VTC-6, 22 cell, 21392 chu kỳ; tuổi thọ 275–2348 chu kỳ.
  - DoD là biến dự báo tốt nhất (Pearson −0,821).
  - DCIR tăng tuyến tính hoặc hơi siêu tuyến tính.
  - Text và Table 2 ghi lệch nhau về cell VAH11/VAH12.

## PEMFC
- **De24** *(chưa tự đọc; từ 24/12/2026 mô hình không còn dựa vào luận văn này)*:
  - §3.3.1–3.3.5: số liệu Pei 2008 theo %, quy sang µV tại 0,7 V/cell: 13,72 µV/chu kỳ; 8,82 µV/h; 0,415 µV/chu kỳ; 10,29 µV/h.
  - Chen 2015 (cùng dữ liệu xe buýt, 10 kW, 100 cell): 13,79 / 8,662 / 0,419 / 10.
  - Fletcher 0,0441 µV/ΔkW: "không giải thích cách tìm ra".
  - Table 3.1: tốc độ khuyến nghị; tải không đổi 1–6 µV/h.
  - §3.4: Pei/Chen tách từng chế độ bằng cách bù trừ các chế độ khác, nên độ chính xác chưa rõ.
- **Wa19:**
  - Eq. 7: T_f = ΔP/[k_p(P1n1 + P2n2 + P3t1 + P4t2)], ΔP = 10%, k_p = 1,72.
  - Chia P1 cho 120 kW, vì chu kỳ của Pei lên tới 60 kW rồi về. 60 kW là công suất cả hệ FC trên xe buýt ([8] Fig. 1), gồm 5 stack ([8] §3.3), suy ra khoảng 12 kW mỗi stack, nên không mâu thuẫn với định mức 10 kW mỗi stack mà De24 ghi. Nhưng P1 được đo trên một stack trong phòng thí nghiệm, nên chia cho 120 kW là không đúng đối tượng.
  - Start-stop có purge: 0,0000234 %/chu kỳ ≈ 0,16 µV ([8] §4, Fig. 12). Wa19 in 0,000234 % và 0,16 µV, hai số không khớp nhau (0,000234 % của 0,7 V là 1,6 µV), nên dùng số của [8] *(đối chiếu lại 24/12/2026)*.
  - Công suất cao: V < 0,7 V.
- **Hu20** *(tự đọc trọn ngày 24/12/2026, bản ở kho Chalmers)*: xe buýt, 100 kW, 1000 cell, stack luôn bật.
  - §II.C, Table II: 10,00 µV/h khi P ≥ 80% **công suất định mức**; 8,662 µV/h khi P < 20% **định mức**; 0,04185 µV/kW khi đổi tải. Vùng giữa không có số nào.
  - Hết tuổi thọ: điện áp ở dòng định mức sụt 10% (dẫn [7]). Eq. 19: Σ|ΔP|/(1000·n_fcs).
  - Pin LFP theo Wang 2011. MPC tầm 3–9 s.
- **Sh25** *(tự đọc trọn ngày 24/12/2026, bản CC BY trên arXiv 2310.13208)*: xe buýt 8 stack × 70 kW, điều khiển riêng từng stack.
  - Table 3: đổi tải 1,79 µV/kW, bật/tắt 13,79 µV, chạy không tải 8,66 µV/h, tải cao 10 µV/h, **ghi nguồn là [7]**; nhưng 1,79 µV/kW không có trong [7].
  - Ngưỡng 0,2 và 0,8 **công suất lớn nhất của hệ** (§2.3, dẫn Zhou 2021). Hết tuổi thọ: sụt 10% điện áp định mức. Coi stack đang tắt là không già, trái với số đo cất kho [Zh14], [Pa21].
- **Al17** §2: Chen: 8,662 / 10 / 0,4185 / 13,79.
- **Do24** *(tự đọc trọn ngày 24/12/2026, bản HTML trên MDPI; công thức hiện dạng hình nên chỉ đọc phần chữ quanh công thức)*:
  - §2.1: công suất phụ của H-500 là 36,5 W ở 23 °C tới 52 W ở 65 °C, tức 7–10% định mức; hệ số dùng nhiên liệu 0,9–0,95.
  - §6: mô hình khớp trên một đường phân cực duy nhất có khả năng dự đoán hạn chế.
  - Eq. 25: Larminie–Dicks.
  - Table 3: Aerostack 300 W: E0 30,48, A 0,4947, Ri 0,5002, m 1,972·10⁻⁴, n 0,5002.
  - Table 2: Amphlett cho H-500/1000/2000.
  - Eq. 3: P_net.
  - §2: H-12 tốn tới 5 W ký sinh; purge 30 s (H-100) và 10 s (H-1000).
  - §2.6 tóm tắt At17. Eq. 10 (ISA) sai đơn vị.
- **DBF26** *(tự đọc trọn ngày 24/12/2026, bản HTML trên MDPI; công thức chỉ đọc được phần chữ)*:
  - 1 kW, 50 cell.
  - Eq. 1–9: Nernst + Tafel với I0 ∝ p_O2.
  - Eq. 16: P_fan(n)·ρ/ρ_SL; ước tính khoảng 7 W ở 2330 vòng/phút, 33 W ở 6000 vòng/phút.
  - **H₂ mất do xả khí và ngắn mạch** (§5, Fig. 19; Table 6 chỉ là chu kỳ xả): mô phỏng chuyến 25 phút cho +4,8% khi chỉ xả khí, +5,6% khi thêm ngắn mạch. Tác giả ghi rõ chưa kiểm chứng đủ vì lưu lượng kế bị trôi (§4.1, §6). Bài dẫn Bradley 2007: stack 500 W chỉ dùng được 26–90% H₂ tuỳ dòng.
  - Quạt ăn 62% công suất thô ở 0,4 A nhưng chỉ 8% ở 3 A (§4.1).
  - Độ cao (§5): nếu quạt chỉ điều khiển theo dòng thì càng lên cao stack càng mát và điện áp **tăng**; nếu giữ nhiệt độ stack thì điện áp giảm. Phần này **chưa kiểm chứng thực nghiệm** (§6).
- **Om21** *(tự đọc trọn ngày 24/12/2026)*: stack Horizon H-500XP hở catốt, 30 cell, đỉnh 600 W, hai quạt. Công suất phụ 36,5 W khi **stack** ở 23 °C tới 52 W ở 65 °C (§2.2). Hiệu suất cả hệ đo được cao nhất 48,6%, quanh 50% công suất định mức (Fig. 14). Mô hình ổn định, coi van xả đóng nên không tính H₂ xả.
- **SG14** *(chưa tự đọc; từ 24/12/2026 mô hình không còn dẫn bài này)*: H-100: khoảng 280 h với khoảng 60 lần start/stop không kiểm soát thì hết tuổi thọ; ăn mòn carbon cathode ở các cell đầu.
- **At17** *(tự đọc trọn ngày 24/12/2026)*:
  - Một cell đơn 10,9 cm², dạng màng mỏng dán lên thân máy bay, không có tấm ép; đo trong hầm gió đặt trong buồng khí hậu. Không suy thẳng cho stack có quạt được.
  - Fig. 4: 2,73 W ở 5 °C, 1,30 W ở 55 °C.
  - Fig. 6: RH 22 → 90% làm P_max tăng 1,79 → 2,26 W.
  - Fig. 8: vận tốc gió 0 → 15,4 m/s làm P_max tăng 1,35 → 1,98 W.
  - Fig. 10: lên 3239 m giảm 17%.
  - Fig. 12: nhân trục dòng với p₀/p (1,11; 1,24; 1,43) thì các đường gần như trùng nhau, phần lệch còn lại theo nhiệt độ. Khi thử độ cao, nhiệt độ hạ theo khí quyển chuẩn (25 → 5 °C) và độ ẩm không giữ được, nên không tách riêng được ảnh hưởng của áp suất.

## Môi trường
- **US76** Part 1 *(tự đọc mục 1.0 tới 1.3.5, tr. 1–16, ngày 24/12/2026)*:
  - Hằng số (Table 2): g₀ = 9,80665; p₀ = 101325 Pa; T₀ = 288,15 K; r₀ = 6356766 m; R* = 8,31432·10³; M₀ = 28,9644. Table 2 in 10⁻³ cho R*, là lỗi in.
  - Table 4: L = −6,5 K/km.
  - Phương trình: Eq. 18, 23, 33a, 42.
- **MIL** §3.7 *(tự đọc trọn mục 3.7 ngày 24/12/2026, trong tài liệu hướng dẫn chính thức AFWAL-TR-81-3109, DTIC ADA119421, có in nguyên văn yêu cầu)*:
  - Phổ Dryden và von Kármán (§3.7.1).
  - Tầng thấp: §3.7.3, Fig. 9–11. Trên bản scan, đường thẳng ghi nhãn "Lv" thực ra là L_w = h.
  - Gió nền log, z₀ = 0,15 ft (hạ cánh) hoặc 2 ft (§3.7.3.2).
  - Gió giật chỉ tác động qua lực khí động (§3.7.5).
- **Ma18** *(tự đọc trọn ngày 24/12/2026)*:
  - Eq. 9: bộ lọc McFarland.
  - ZOH; FOH mất tới 7% phương sai (§V.A).
  - Giữ V/L trong bộ lọc.
  - Quy ước của MIL-HDBK-1797: L_u = 2L_v = 2L_w.
  - **§IV.D** (chú thích cuối bài ghi nhầm III.D): đưa gió thẳng vào mô hình chất điểm thì chỉ đúng với bước sóng dọc ≥ 60c̄ (máy bay gọn) hoặc ≥ 120 l_T (có đuôi), ứng với sai số đáp ứng khoảng 10%; thêm gradient gió thì ngắn hơn được 10 lần. Đã thử ở mo_hinh §8.4.
  - Eq. 3 in "L_v" trong Φw, là lỗi đánh máy.
- **BM** *(chưa tự đọc; từ 24/12/2026 mô hình không còn dẫn tài liệu này)*:
  - Eq. 2.8–2.11: tam giác gió.
  - Eq. 9.8: động học có gió.
  - Eq. 9.29: chất điểm động lực.
  - §4.4: Dryden, Table 4.1.
  - Bản thảo 2025 "chưa soát kỹ", nên khi trích dẫn chính thức phải đối chiếu số mục với sách 2012.

# Đợt đọc 21/12/2026: lão hoá đúng linh kiện, giá (rà lại 22/12/2026)

**Rà soát 22/12/2026:** đợt này ban đầu có một số bài do tác tử phụ đọc giúp hoặc mới đọc một phần. Theo nguyên tắc *đọc hiểu toàn văn mới được dùng*, các bài chưa tự đọc trọn đã được **gỡ khỏi repo**: Werner 2020 và 2021, Juarez-Robles 2020 (sau đó đã đọc trọn ngày 23/12/2026, xem [JR20]), Nelson 2018, Liu 2024, Birkl 2017, Do 2026, Knights 2011, Alcicek 2014, Abbou 2015, Matsuura 2013, Macauley 2018, Borup 2020, Edge 2021, Pameté 2023, Bills 2020, báo cáo HEET-08. Không bài nào trong số này cấp hệ số cho mô hình. Muốn dùng lại thì phải đọc trọn trước.

### [Di19] Diao, Saxena, Han, Pecht 2019, *Energies* 12(15):2910, doi:10.3390/en12152910 (CC BY)
- Cell graphite/LiCoO₂ dạng túi 3,36 Ah, **3,0–4,4 V** (cell thiết kế cho điện áp cao, gần LiHV nhất trong các nguồn mở), xả 0,7C, 10/25/45/60 °C (bộ dữ liệu mở CALCE, 192 cell).
- Table 1, điểm gãy (knee): 10 °C chu kỳ 1134; 25 °C 974; 45 °C 595; 60 °C 56. "The knee points at both 45 and 60 °C occurred before the discharge capacity reached 80%".
- Không có hệ số mô hình; mô hình có hệ số nằm trong Diao, Saxena, Pecht 2019, *J. Power Sources* 435:226830 (trả phí, xem danh sách cần tải).

### Thông tin của hãng về pack Tattu 32 Ah HV
- grepow.com (công ty mẹ Tattu), trang sản phẩm 6S 32 Ah 22,8 V 10C HV: "At least 150 times cycle life" (kiểm lại 21/12/2026). tattuworld.com theo kết quả tra ghi ">500 Cycles" (không mở lại được do trang chặn). Cả hai không ghi điều kiện thử → để siêu tham số 150–500 chu kỳ.

### [Be24] Becker et al. 2024, *Appl. Energy* 363:123048, doi:10.1016/j.apenergy.2024.123048 (CC BY) — đọc trọn 22/12/2026
- Stack Intelligent Energy AC64 hở catốt, 2 kW, 72 cell, có tuần hoàn H₂, purge mỗi 30 s. Stack đã qua sử dụng và cất lâu; bài không ghi số giờ trước đó.
- Tắt quạt cho thiếu O₂ ba lần (tổng khoảng 100 s): điện áp ở 35 A tăng lên 47,79 V, 10 phút sau còn 43,56 V, tính ra thêm khoảng 6,2% điện năng với cùng lượng H₂. Điện áp trước khi làm không nhất quán trong bài (41,35; 41,37 và 41,85 V ở các chỗ khác nhau).
- Chạy 3 A trong hơn 35 phút làm mất phần lớn lợi ích đó (màng khô, oxit Pt). Khuyến nghị: đặt dòng tối thiểu, tránh điện áp hở mạch; hệ nhiều stack thì tắt hẳn bớt stack khi tải thấp, đổi lại đáp ứng chậm hơn.
- Vòng luẩn quẩn của stack hở catốt: dòng tăng, nhiệt tăng, quạt thổi mạnh hơn, màng khô hơn, trở tăng.
- Bài không có tốc độ suy giảm lâu dài.

### [Tg20] Trogadas et al. 2020, *Sustainable Energy Fuels*, doi:10.1039/D0SE00943A (open access)
- Một cell 10 cm² **cathode kín** (không phải hở catốt), giữ OCV ở 35 °C, 100% RH, 144 h, có và không có xung ngắn mạch kiểu Horizon (100 ms mỗi 10 s).
- Kết luận: ngắn mạch làm mất ECSA 46% (so với 18%), suy giảm điện áp **93 so với 17 µV/h** (bản trích văn bản mất ký hiệu µ; bài so với mục tiêu ô tô 10 µV/h nên đơn vị là µV/h). Mật độ dòng ở 0,6 V giảm 42% so với 29%.
- Ý nghĩa: chế độ ngắn mạch định kỳ mà stack Horizon dùng để tăng công suất **làm già nhanh hơn**; mô hình hiện chưa tính.

## Siêu tụ (Maxwell BC, 2,7 V)

### Datasheet Maxwell BC Series, doc. 1017105.4 (bản Mouser)
- BCAP0310 P270 T10: 2,70 V; 310 F (tối thiểu ban đầu); ESR DC tối đa 2,2 mΩ; dòng rò 0,45 mA sau 72 h; 25 A_RMS ở ΔT = 15 °C; dòng tối đa tuyệt đối 250 A; 60 g; R_ca 10,9 °C/W; C_th 60 J/°C.
- Tuổi thọ: 1500 h ở 2,7 V và 65 °C; dự báo 10 năm ở 25 °C; 500.000 chu kỳ ở 25 °C. Hết tuổi thọ: −20% điện dung hoặc +100% ESR.
- Mã BCAP0310 P270 T10 nhiều khả năng **đã ngừng sản xuất** (không còn trên DigiKey/findchips); mã tương đương đang bán: BCAP0350 P270 S18.

### [Kv15] Kovaltchouk, Multon, Ben Ahmed, Aubry, Venet 2015, *IEEE Trans. Ind. Appl.* 51(3):2405, doi:10.1109/TIA.2014.2369817 (HAL hal-01160366)
- Luật Eyring cho lưu kho/thả nổi: tuổi thọ giảm một nửa khi +θ₀ hoặc +V₀. Fit trên 23 thử nghiệm (Table II): **θ₀ = 7,7 K, V₀ = 89 mV, T_ref = 1470 h**.
- Table I so các bộ số: RWTH 10 K / 100 mV / 1500 h; PSI 10 K / 95 mV / 1450 h; Ampère 8,6 K / 87 mV / 1500 h; dòng Maxwell để trống θ₀, V₀.
- Eq. 4–5: C = C₀(0,95 − 0,15·SoA); ESR⁻¹ = ESR₀⁻¹(1 − 0,3·SoA); fit trên 4 thí nghiệm.
- Cell thử: Maxwell 350 F, 2600 F, 3000 F. **Sửa nguồn trong `sieu_tu_edlc.md` (PR #2):** 10 K / 100 mV là của RWTH chứ không phải Maxwell; Eq. 4–5 là của Kovaltchouk 2015 chứ không phải "Venet 2015".

### [Kr14] Kreczanik, Venet, Hijazi, Clerc 2014, *IEEE Trans. Ind. Electron.* 61(9):4895, doi:10.1109/TIE.2013.2293695 (HAL hal-00947824) — đọc trọn 22/12/2026
- Năm bộ, mỗi bộ 4 cell 3000 F nối tiếp, sạc xả công suất không đổi 2000–2600 W giữa 1,35 và 2,7 V/cell, dòng hiệu dụng 122–197 A.
- Luật lão hoá: tuổi thọ giảm một nửa mỗi +10 °C, mỗi +0,2 V (hai hệ số này lấy từ **datasheet Maxwell**, không phải tác giả đo) và mỗi +30 A hiệu dụng (tác giả khớp từ 5 bộ).
- Sạc xả làm già nhanh gấp hàng chục tới hàng trăm lần so với chỉ tính điện áp và nhiệt độ. Dự báo có dòng hiệu dụng lệch tới 4 lần (bộ 5: dự báo 33,1 ngày, đo 8,2 ngày).

### Lưu ý thiết kế
- 10 cell nối tiếp trên bus 6S (25,2 V) là 2,52 V/cell, thấp hơn định mức 0,18 V. V₀ là siêu tham số: 89 mV ([Kv15]) đến 200 mV (datasheet Maxwell, qua [Kr14]).

# Đợt đọc 22/12/2026: dữ liệu đo thật cho lão hoá

### [Di18] Diao, Xing, Saxena, Pecht 2018, *Appl. Sci.* 8:1786 (open access) — đọc toàn văn
- Thử cell LCO/graphite dạng túi 3,36 Ah, 3,0–4,4 V ở 10, 25, 45, 60 °C (8 cell mỗi mức, xả 1C, cắt sạc C/5).
- Logarit của mức mất dung lượng không tuyến tính theo 1/T; năng lượng kích hoạt đổi theo số chu kỳ. Các tác giả khuyên không giả định trước mô hình Arrhenius, và chỉ dùng trong khoảng nhiệt độ đã thử.
- Hệ quả: mo_hinh §6.3 nội suy hệ số chu kỳ theo từng nhiệt độ.

### [HNEI10] HEET-10 Final Technical Report — báo cáo tổng hợp nhiều đề tài; đọc trọn chương thử dài hạn stack UAV (tr. 31–41)
- Hai stack 36 cell của UAV Ion Tiger (NRL), anode kín có purge, khí catốt làm ẩm khoảng 75%, **làm mát bằng nước** 55 °C: khác stack hở catốt của mình.
- Bám tải (dữ liệu bay 24 h lặp lại, 0,05–593 W, trung bình 311 W): 307 h. Chạy đều 370–375 W: 300 h.
- Đường phân cực đầu và cuối trùng nhau trong sai số ở cả hai. Trở kháng ở dòng thấp tăng ở stack bám tải (xúc tác suy giảm), stack chạy đều ít hơn hẳn. Stack bám tải có cell 1 yếu, điện áp dưới 0,3 V quanh giờ 290–310.
- Báo cáo không cho tốc độ suy giảm bằng số.

### [HNEI09] HEET-09 Final Technical Report — báo cáo tổng hợp nhiều đề tài; đọc trọn chương 1.1.2 (hệ lai một phần, tr. 41–51)
- Hệ lai một phần: khi tải trên 475 W thì pin và FC cùng gánh; khi tải dưới 355 W thì FC sạc lại pin. Hệ này bay lâu hơn khoảng 10% so với không lai và 30% so với lai hoàn toàn (FC chạy đều), ngoại suy từ thử 20 phút.
- Stack không lai đã suy giảm sau hơn 150 h nên không đáp ứng nổi công suất đỉnh; hệ lai một phần vẫn hoàn thành nhiệm vụ. **Đây là bằng chứng thực nghiệm trên UAV cho câu hỏi chính của đề tài:** khi FC già, để pin gánh đỉnh thì vẫn bay được.

### [Hahn] Hahn, Barbieri, Sauter, Kötz (PSI) — đọc toàn văn (1 trang)
- Đo dòng rò của BCAP0350 ở 2,5–3,0 V, −40 đến 60 °C: tăng 1,7–2,4 lần mỗi 10 °C, 1,5–2 lần mỗi 0,1 V.
- Ước lượng tuổi thọ trên 100 năm ở 2,5 V / 25 °C và khoảng 10 năm ở 2,5 V / 65 °C: lạc quan hơn nhiều so với [Kv15] (vì suy từ dòng rò, không chạy tới lúc hỏng). Vì vậy chỉ lấy hệ số tăng tốc, không lấy tuổi thọ.

# Đợt đọc 22/12/2026 (chiều): bài 20–24

Cả năm bài đọc từ đầu đến hết phần kết luận, kèm xem trực tiếp hình cần lấy số.

### 20 [Vi20] Vichard et al. 2020, *Energy Convers. Manag.* 212:112813
- Hệ H2SYS AIRCELL 1 kW, hở catốt, anode kín, tự làm ẩm bằng xung ngắn mạch, 50 A, 62 °C. Chu trình: chạy 4 h ở định mức, nghỉ 2 h. Tổng 5165 h, khoảng 1300 lần bật/tắt.
- Kết quả: 11 µV/cell/h và mất 9% hiệu suất trước giờ 5000; 13 µV/cell/h và khoảng 10% ở cuối (trung bình cả phép thử, đã gồm 1000 h ở 30 °C và 1765 h ở khoảng 10 °C, Table 1). Một lần **ngắt khẩn cấp** gần giờ 5000 gây tụt điện áp rõ và đổi hẳn điện dung lớp kép.
- Table 2 (điện áp hệ, V theo giờ): 20 °C −5,2·10⁻⁴; 30 °C −9,12·10⁻⁴; về 20 °C −0,255·10⁻⁴; khoảng 10 °C +0,73·10⁻⁴; 20 °C −4,9·10⁻⁴; khoảng 10 °C +1,74·10⁻⁴.
- Tác giả giải thích bằng độ ẩm màng: trời nóng thì quạt thổi mạnh, màng khô. Họ gọi phần suy giảm do nóng là hồi phục được, và tốc độ ở cùng 20 °C còn tuỳ nhiệt độ trước đó tăng hay giảm; bài không cho biết phần không hồi phục. Khoảng 5–12 °C là tốt nhất.
- Hạn chế: một hệ; không đo trên 30 °C, hãng chỉ cho phép môi trường 5–35 °C; công suất không đổi trong mỗi lần chạy nên không nói được về dao động tải; bài không ghi số cell; không tách phần già khi chạy và khi nghỉ (nghỉ 2 h sau mỗi lần chạy, một lần dừng sáu tuần giữa giai đoạn 4 và 5); phần suy giảm hồi phục và không hồi phục lẫn nhau. Nhiệt độ môi trường còn dịch ngay điểm làm việc (quạt do hệ tự cấp điện), mà phép thử bắt đầu ở 20 °C và kết thúc ở khoảng 10 °C, nên 13 µV/cell/h không phải tốc độ già không hồi phục thuần tuý của stack.

### 21 [Pa21] Pahon et al. 2021, *J. Power Sources* 488:229436
- Hai stack Ballard FCgen-1020ACS, 13 cell, hở catốt. Stack 1 để trong phòng 20 °C, độ ẩm 50% hai năm. Stack 2 chịu chu kỳ −30 đến −2 °C.
- Công suất ở 65 A: stack 1 từ 529 còn 467 W (−12%); stack 2 mất 20%, nhanh nhất trong 4 tháng đầu.
- Một phần mất mát hồi được sau vài lần chạy; số của stack 1 đo sau ba lần chạy phục hồi.
- Hạn chế: mỗi điều kiện một stack; stack 1 chỉ đo đầu và cuối; tác giả thừa nhận chưa tách được ảnh hưởng của nhiệt độ và của số giờ chạy đo.

### 22 [Lu20] Luo et al. 2020, *Int. J. Energy Res.* 44:4784
- Stack làm mát bằng không khí 40 cell, 68,5 cm², định mức 20 A, anode kín. Đã chạy 74,6 h, trên 107 lần bật/tắt, bị quá tải, đổi tải liên tục và thiếu khí.
- Công suất cực đại 674 còn 407 W (−39,6%); điện áp ở 20 A 25,071 còn 20,355 V. Màng thủng, rò H₂ 4,4 L/phút, cell 16 đảo cực, cell 39 gần 0 V.
- Hạn chế: bài chỉ cho cận dưới của lịch sử vận hành (hơn 4480 phút chạy, hơn 107 lần bật/tắt), không cho số ngày nghỉ và số lần đổi tải; khi so với mô hình, mình giả thiết 0 ngày cất và 107 lần đổi tải, nên 1,0–2,3 mV/cell là cận dưới của mô hình và tỉ số đo/mô hình là cận trên.
- Dùng làm ví dụ vận hành sai, **không** dùng làm tốc độ suy giảm bình thường. Bài chạy với không khí trung bình 29 °C, độ ẩm 70%, còn dòng so sánh với mô hình tính ở 20 °C (chưa nhân f_T ≈ 1,68); nếu nhân thì mô hình cho khoảng 1,7–3,8 mV/cell (tính tay, chưa chạy lại), vẫn thấp hơn số đo 118 mV khoảng 30–70 lần.

### 23 [Yo24] Yoo, Park 2024, *J. Power Sources* 624:235580
- Stack Horizon FCS-C12, 13 cell, 12 W, 7 cm², hở catốt. Mỗi chu kỳ: cấp H₂ 30 s, chạy, tắt 2 phút không purge N₂, đầu ra để hở.
- Chạy dòng không đổi 5 phút (CC): tăng 32% sau 200 lần (hoạt hoá), giảm hơn 40% sau 1800 lần. Đổi tải kiểu drone (LC, 36 lần mỗi chu kỳ): giảm hơn 40% sau 1000 lần.
- Cell đầu và cuối, và nửa MEA phía ra của H₂, hỏng nặng nhất; nguyên nhân là ăn mòn carbon do mặt tiếp xúc H₂/không khí khi bật/tắt, cộng với hạt Pt lớn lên do đổi tải.
- Số µV mỗi lần bật/tắt (82–123 với CC, 95 với LC) là **tự tính** từ Fig. 1 ở khoảng 0,18 A/cm², không phải số trong bài.
- Tính lại 23/12/2026: "36 load change" khớp với 36 chu kỳ đủ hai mức (83 h cho 1000 lần), nên hại do đổi tải khoảng 1,8 µV mỗi chu kỳ, 1,4–3 µV cho một chu kỳ đầy đủ (mo_hinh §6.1). Fig. S1, S2 nằm trong phụ lục chưa đọc nên chưa chốt tuyệt đối.

### 24 [Ko10] Kötz, Ruch, Cericola 2010, *J. Power Sources* 195:923
- BCAP0350 (đời định mức 2,5 V), giữ điện áp không đổi. Thời gian tới khi mất 20% điện dung (Fig. 9): 2,5 V/70 °C khoảng 2500 h (phần chữ ghi khoảng 1600 h); 2,5 V/85 °C khoảng 400 h; 3,0 V/70 °C khoảng 150 h; 3,3 V/30 °C khoảng 180 h. Điểm 2,5 V/30 °C là tác giả ngoại suy.
- Quy tắc của bài: già nhanh gấp đôi mỗi 0,1 V hoặc mỗi 10 °C. Điện dung luôn chạm ngưỡng trước điện trở. Hỏng cuối cùng là bung van an toàn, không chập mạch.
- Dòng rò **không** phải thước đo tin cậy của lão hoá, nên hệ số suy từ dòng rò của [Hahn] chỉ để tham khảo.

# Đợt đọc 22/12/2026 (tối): gió

### [CW19] Cole, Wickenheiser 2019, arXiv:1905.09954 (CC BY) — đọc trọn
- Tổng quan mô hình gió cho mô phỏng UAV: nhiều bài UAV chỉ dùng gió hằng, sóng sin hoặc nhiễu trắng, không giống gió thật.
- Trên đất liền: Dryden và von Kármán là chuẩn (MIL-F-8785C, MIL-HDBK-1797). Bài dẫn Patel et al. và Watkins & Vino: vẫn hợp lý cho UAV nhỏ bay thấp, chỉ thấp hơn đo một chút ở tần số thấp. (Hai bài gốc này chưa đọc.)
- Gió giật rời rạc không có trong Dryden: số liệu trang trại gió Hà Lan cho khoảng 13,5 lần giật trên 2 m/s mỗi giờ. Mô phỏng của mình chưa thêm phần này riêng, nhưng gió đo thật đã chứa sẵn.

### [Ba20] Bailey et al. 2020, *ESSD* 12:1759 — đọc trọn bản thảo mở (essd-2020-84)
- Bốn UAV cánh bằng BLUECAT5 (khung Skywalker X8, Pixhawk, 20 m/s), đầu đo 5 lỗ 400 Hz, đáp ứng khoảng 100 Hz. Thung lũng San Luis, 14–19/7/2018, tới 900 m.
- So với tháp: gió đo cao hơn 10–20%, đã hiệu chỉnh trong dữ liệu công bố. Gió không tin được khi cất, hạ cánh, vòng gấp.

### [Cl22] Cleary et al. 2022, *ESSD* 14:2129 — đọc trọn
- UAV cánh bằng RAAVEN (sải 2,3 m, PixHawk2, 60–70 km/h), 12 chuyến, 25,4 h, 21–26/5/2021, bờ hồ Michigan; giữ độ cao 50, 100, 150, 250, 400 m.
- Có cờ chất lượng gió và cờ trạng thái bay (bay bằng, vòng, leo). Chọn ngày gió nhẹ có gió hồ, nên không đại diện cho gió mạnh.

# Đợt đọc 22/12/2026 (bài 25, 26): fuel cell khi cất kho

### 25 [Zh14] Zhan et al. 2014, *Int. J. Hydrogen Energy* 39:12849 — đọc trọn
- Stack Horizon H-300, 63 cell, khoảng 18 cm², tự làm ẩm, hở catốt. Mua 2/2008, đo 3/3/2008, để trong phòng 24 ± 1 °C, độ ẩm 65 ± 2% tới 17/9/2012 (39.840 h), rồi đo lại.
- Table 1, tốc độ sụt theo dòng 0–7 A: 98, 126, 198, 198, 228, 296, 459, 871 µV/h; sau phục hồi 68, 48, 110, 123, 168, 193, 228, 419.
- **Lỗi đơn vị trong bài:** tóm tắt gọi 309 µV/h là tốc độ "mỗi cell", nhưng nó tính từ điện áp stack (Fig. 4). Mỗi cell chỉ khoảng 4,9 µV/h. Vì vậy so sánh của bài với mục tiêu DOE (2–10 µV/h mỗi cell) cũng không đúng. Kiểm chéo bằng Fig. 6: ở khoảng 3,1 A cell từ khoảng 0,80 còn 0,68 V, khớp 125 mV tính từ Table 1.
- Điện trở stack 2,98 → 6,44 Ω, sau phục hồi 4,82 Ω. Tác giả cho rằng nguyên nhân chính là màng khô đi (suy luận, chưa có phép đo ex situ).
- Phục hồi 17/9–31/10/2012 bằng xung 20 kHz chồng lên dòng 50 Hz: khoảng 45% phần sụt hồi lại. Không có đối chứng chạy lại mà không xung.
- Hạn chế: một stack, chỉ đo đầu và cuối, nhiệt độ khi đo 24–55 °C không cố định.

### 26 [Zh25] Zhao et al. 2025, *Int. J. Energy Res.* 2025:3246950 (CC BY) — đọc trọn
- Stack 12 cell, 290 cm², 3 kW, làm mát nước, 70 °C; 1000 chu kỳ 1 h kiểu xe buýt, mỗi ngày 8–10 h rồi tắt và nghỉ.
- Ở 0,8 A/cm²: 0,691 → 0,671 V sau 1000 chu kỳ (−2,9%), phần lớn mất trong 200–300 chu kỳ đầu, sau đó gần như ổn định. Điện áp hồi sau mỗi đêm nghỉ (Fig. 8).
- Tác giả đoán do nước ứ thoát ra khi nghỉ; không có phép đo trực tiếp. Không tách phần già khi nghỉ.
- Ý nghĩa: thử liên tục có thể đánh giá sai tuổi thọ của hệ chạy ngắt quãng như UAV. Khác loại stack nên chỉ dùng định tính.

# Đợt đọc 22/12/2026: chiến lược đổi theo tuổi và số lần thay (xe buýt, tàu hoả)

### [Wa19] Wang, Moura, Advani, Prasad 2019, *Int. J. Hydrogen Energy* 44:8479 — đọc trọn (bản của phòng thí nghiệm eCAL, Berkeley)
- Xe buýt, FC 150 kW, pin 11 kWh. FC già theo mất diện tích xúc tác (ECSA), quy các hệ số Pei 2008 sang ECSA; pin theo Wang 2011. Hết đời khi sụt 10% điện áp ở 0,5 A/cm².
- Quy hoạch động, hàm chi phí H₂ + suy giảm. Trọng số suy giảm FC 0,01 → 1 kéo tuổi thọ FC từ 1842 lên 4086 h, chi phí chạy giảm 25%, pin già nhanh hơn. FC chạy gần như đều quanh điểm hiệu suất cao.
- **Càng già càng chuyển về bám tải**, vì tốc độ mất ECSA chậm dần. Tính lại chính sách theo mốc 100–4000 h.
- Chỉ mô phỏng. Không xét già khi cất kho, không xét còn đủ công suất hay không. Giá theo mục tiêu DOE (40 USD/kW).

### [Ag25] Agati et al. 2025, *Energies* 18:5457 (CC BY) — đọc trọn
- Tàu hoả lai FC + pin LFP, ba tuyến ở Ý, 20 năm, EMS theo luật. FC già theo bốn điều kiện (họ Pei/Zhao, k = 1,72); pin có phần theo thời gian và theo chu kỳ, hết đời ở 80%.
- Tuyến phẳng: thay FC 5 lần, pin 3 lần; tuyến đồi và núi: thay FC 23 và 20 lần, vì đổi tải nhiều. Chi phí thay chiếm phần lớn, chi phí năng lượng dưới 0,5 €/km.
- Pin quá nhỏ làm FC bật/tắt nhiều, già nhanh hơn. Ngưỡng thay cố định, không tối ưu; EMS không đổi theo tuổi.
- Dùng để đối chiếu: cùng kết luận đổi tải và chi phí thay FC là phần quyết định.

# Đợt đọc 22/12/2026: ba bài EMS cho UAV năm 2026 (kiểm tra tính mới)

### 27 [Yu26] Yue et al. 2026, *Energy and AI* 26:100944 (CC BY-NC-ND) — đọc trọn
- FC 3 kW làm mát khí + pin 24 V 2,5 Ah; một chuyến khoảng 600 s (treo, leo, hành trình, hạ). MPC 5 bước + TD3 chỉnh ±300 W.
- Hao mòn FC theo hệ số Pei (bỏ bật/tắt), pin theo Wang 2011 ở 40 °C cố định; đổi hết ra H₂ tương đương. Tổng 37,6 g so với 40,2 (MPC) và 52,9 (ECMS).
- Không cập nhật mức già, không có gió đo thật, một hồ sơ bay duy nhất cho cả huấn luyện và đánh giá (tác giả tự nêu).
- Lưu ý: giới hạn pin ±1200 W trên pin 2,5 Ah là khoảng 20C; bài không bàn.

### 28 [De26] Deng et al. 2026, *Green Energy and Intelligent Transportation* (bản trước khi in) — đọc trọn; **cùng bài với số 5**, ghi chú ở đây đầy đủ hơn
- UAV bốn cánh quạt, tải hành trình khoảng 8 kW (Sec. 4.1 ghi leo khoảng 10 kW, nhưng Fig. 4(d) chỉ lên khoảng 8 kW), đỉnh ngắn khoảng 12 kW chỉ có ở bản thử có nhiễu; FC 9 kW + pin 48 V 40 Ah + siêu tụ, chuyến 360 s. Tách tải thành ba dải tần (0,06 và 0,35 Hz): FC, pin, siêu tụ; SAC chỉnh ±10%.
- "Suy giảm FC" là **chỉ số phạt** (đổi công suất và tải cao), tác giả nói rõ không phải mô hình lão hoá. Không có hao mòn pin, siêu tụ.
- So với DP, ECMS, MPC, SAC. Tác giả nói kết quả gần DP, nhưng theo Fig. 8(b) (không nhiễu, đọc từ hình) H₂ khoảng 20,5 g so với khoảng 33 g của DP-Fine và 35,5 g của DP-Coarse, tức thấp hơn khoảng 40% (suy ra từ hình). Phần lớn hình có đơn vị vật lý (W, g) hoặc SOC, chỉ Fig. 13 chuẩn hoá; không có bảng số kết quả.
- **Gần "FC êm" nhất về ý tưởng chia tần số.** Vì vậy bản thân việc chia tần số không phải đóng góp của đề tài.
- Lưu ý: H₂ trong các hình chưa hiệu chỉnh theo năng lượng pin và siêu tụ đã dùng (cuối chuyến không nhiễu, đọc từ Fig. 9: SOC pin khoảng 0,57 so với 0,62 của DP; năng lượng siêu tụ chuẩn hoá khoảng 0,19 so với 0,66–0,71), nên không so trực tiếp được với DP; tác giả cũng ghi DP ở đây không phải cận dưới lý thuyết của từng chỉ tiêu (Sec. 4.2.3).

### 29 [Pa26] Pang et al. 2026, *IEEE MESA 2026*, tr. 21–26 — đọc trọn
- Tối ưu lồng nhau cỡ FC, pin và cách chia tải (DP), rồi MPC thời gian thực. Có xét lạnh −15 °C: để pin gánh lúc đầu tới khi FC ấm, giảm chi phí suy giảm FC 64%, tổng 26%.
- **Có kịch bản "đổi tải + nguồn già"** (Table 3): tổng chi phí MPC 72,75, theo luật 100,55, DP bù bằng pin 43,43 USD (nhưng SOC cuối bằng 0). Bài không nêu mức già là bao nhiêu.
- Chỗ không khớp trong bài: lời văn nói MPC giảm hơn một phần ba tổng chi phí so với kịch bản chỉ đổi tải, nhưng Table 3 cho thấy tăng từ 65,66 lên 72,75.
- Không xét: còn bay được không, mức pin chừa lại, già khi cất kho, khi nào thay.

## Nguồn thêm ngày 23/12/2026 (v1.0)

### [Me25] Clark, Guldahl, Tolchard (SINTEF) 2025, dữ liệu "Melasta SLPBA842124HV (ICP42/127/10) Lithium-Polymer Battery", Zenodo, doi:10.5281/zenodo.15553919 (CC BY 4.0)
- Bộ dữ liệu, không phải bài báo: một file parquet, một cell ICP4212710-1; đọc hết phần mô tả và toàn bộ số đo.
- Cell LCO–graphite dạng túi, 3,8 V danh định, 6500 mAh; sạc tới 4,35 V (đọc từ dữ liệu). Xả ở năm mức dòng 0,65 / 6,5 / 13 / 33 / 59 A, buồng khoảng 26 °C.
- **Dùng:** đường OCV (từ đường xả 0,1C) và điện trở 10 s theo dòng: 5,75 / 5,69 / 5,43 / 5,07 mΩ ở 1 / 2 / 5 / 9C (rút bằng `scripts/rut_dien_ap_pin.py lihv`).
- **Hạn chế:** một cell, còn mới, một nhiệt độ. Ở 9C cell nóng từ 26 lên 53 °C nên điện trở đo ở dòng lớn đã gồm phần ấm lên.

### [HP25] Khan et al. 2025, "High-power lithium-ion battery characterization dataset for stochastic battery modeling", *Scientific Data* 12:1506, [doi:10.1038/s41597-025-05725-y](https://doi.org/10.1038/s41597-025-05725-y) — đọc trọn (bản toàn văn trên PubMed Central)
- Theo PubMed: 12 cell Molicel INR-21700-P42A (NMC, graphite–silic, 4,2 Ah), còn mới; xả hằng C/20–C/3, xung 12 s từ C/2 tới 8C ở nhiều mức sạc, EIS; 5, 25, 40 °C.
- **Dùng làm bằng chứng cho dạng Butler–Volmer:** điện trở xung giảm khi dòng tăng và cao nhất ở 5 °C (Fig. 7). Không lấy số vì khác hoá học và khác kiểu cell.
- Lưu ý của tác giả: khoảng 20% phép đo EIS ở "5 °C" thật ra ở 8–10 °C; điện trở xung tính từ hai mẫu cách nhau 0,01 s nên nhạy với thiết bị.

### [Vic] Victron Energy, datasheet Orion XS 12/12-50A, XS 1400, XS 12/12-70A — đọc trọn
- XS 1400: hệ 12 và 24 V, 1400 W liên tục tới 40 °C, hiệu suất tối đa 98,5%, 0,520 kg, IP65. Chỉ một chiều. Dùng làm mức khối lượng và đầu trên của hiệu suất DC/DC cho siêu tụ.

### [Tu09] Tulpule, Marano, Rizzoni 2009, "Effects of Different PHEV Control Strategies on Vehicle Performance", *American Control Conference*, tr. 3950–3955, doi:10.1109/ACC.2009.5160595 — đọc trọn
- Xe hybrid sạc ngoài, so hai cách: dùng hết pin trước rồi giữ mức (EV mode), và trải đều (blended). Cách trải đều cho SOC tham chiếu **giảm tuyến tính theo quãng đường** (Eq. 12), ECMS bám theo; chỉ cần biết trước độ dài chuyến.
- Trải đều tiết kiệm nhiên liệu hơn; tác giả nói mức hơn này còn nhỏ vì đường SOC chưa tối ưu (tr. 3954), và chưa so với quy hoạch động.
- **Dùng:** nguồn cho ý trải đều phần pin tới cuối chuyến. Đây là ý đã có, không phải đóng góp của đề tài.

### [DS20] Doff-Sotta, Cannon, Bacic 2020, "Optimal energy management for hybrid electric aircraft", *IFAC-PapersOnLine* (doi:10.1016/j.ifacol.2020.12.1672; bản mở arXiv:2004.02582) — đọc trọn bản arXiv
- Máy bay 100 chỗ lai tuabin khí + pin, điều khiển dự báo có dạng lồi, 1 giờ bay. Lời giải tối ưu giữ **công suất điện gần như không đổi suốt chuyến** vì khối lượng đổi ít (dưới 5%).
- Tốn ít nhiên liệu hơn cách dùng hết pin trước **3,2%** (1799 so với 1858 kg).
- **Dùng:** cho thấy trải đều pin gần tối ưu cũng đã biết ở máy bay hybrid. Bài không có fuel cell, không có lão hoá, bỏ qua gió.

# Đợt đọc 23/12/2026 (bài 30–33): tính mới, hại do đổi tải, điện trở pin khi già

### 30 [Ti24] Tian, Liu, Zhang, Shao, Ge 2024, *Aerosp. Sci. Technol.* 146:108938 — đọc trọn (11 trang)
- UAV cánh bằng lai fuel cell + pin 25 kg, sải 6,15 m, cánh 2,76 m². Table 1: **C_D0 = 0,05, hiệu suất hệ đẩy 0,6** (không nêu nguồn). Pin 22,2 V 6 Ah, 0,04 Ω; SOC đầu 95%; bộ DC/DC 0,9 (Table 2).
- Chiến lược phân tầng: tầng ngoài tối ưu lồi trước cho cả nhiệm vụ, cho ra **đường SOC tham chiếu** và công suất cần; tầng trong là MPC bám theo, tầm dự báo do mạng nơ-ron mờ chỉnh. Mục tiêu: H₂ cộng H₂ quy đổi từ pin.
- **Đường SOC tham chiếu giảm gần như đều** từ 95% xuống 61,4% (Fig. 4a). Nhiệm vụ khoảng 8 km, 11 phút.
- **Tầng ngoài tối ưu luôn cả đường bay và tốc độ:** biến trạng thái gồm vị trí, tốc độ, góc đường bay, SOC; biến điều khiển gồm lực đẩy và công suất fuel cell; tốc độ được chọn trong 10–15 m/s (§3.2, Eq. 21). Lời giải bay công suất thấp giữa các điểm đích, tăng công suất khi tới gần điểm đích. Nguồn coi như mới.
- Mô phỏng: H₂ 5,2 g so với 6,5 (MPC phi tuyến) và 7,4 g (luật mờ; chữ trong bài in 8,4 g, không khớp Table 3, Fig. 8 và mức tiết kiệm 29,7% của chính bài). Nhưng SOC cuối khác nhau (62,5 / 68,6 / 72,6%), nên một phần mức tiết kiệm là do dùng pin nhiều hơn; bài không quy đổi. Thử phần cứng trong vòng lặp dùng nguồn điện giả lập, không có stack hay pin thật.
- **Không có:** lão hoá (chữ "quản lý sức khoẻ pin" chỉ là giới hạn SOC), gió, mức pin chừa cho hạ cánh, đo mức già, thay linh kiện. OCV và điện trở pin coi là không đổi trong lớp tối ưu (mô phỏng dùng mô hình pin của Simscape).
- **Dùng:** (1) trải đều phần pin trên UAV cánh bằng fuel cell + pin đã có người làm, không phải đóng góp của đề tài; (2) tối ưu tốc độ bay cùng công suất fuel cell trên UAV cánh bằng cũng đã có, khi nguồn còn mới; (3) cặp C_D0 = 0,05 và hiệu suất 0,6 gần với cặp danh nghĩa ở mo_hinh §3 (0,049 và 0,60); chỉ là đối chiếu, vì bài không nêu cách xác định.

### 31 [Ph19] Pahon, Jemei, Yousfi Steiner, Hissel 2019, *IEEE VPPC*, doi:10.1109/VPPC46532.2019.8952418 — đọc trọn (4 trang)
- Ba stack 5 cell, 100 cm², làm mát bằng chất lỏng (bài chỉ ghi "coolant"), 60–65 °C. Mỗi kiểu tải chỉ một stack. Mỗi chu kỳ gồm các mức thấp / vừa / cao và **một lần về không tải** (Fig. 1, 5).
  - Kiểu 1: 0,15 / 0,25 / 0,35 A/cm², **1 chu kỳ mỗi ngày**, 2155 h; 14,3 µV/cell/h ở 0,25 A/cm², tính trên 1537 h chạy ở 65 °C.
  - Kiểu 2: cùng mức tải, **10 chu kỳ mỗi ngày**, 1630 h: cell 1–3 trung bình 28,8 µV/h; cell 4 và 5 (gần cửa vào khí và chất làm mát) 109 và 132 µV/h; cả năm cell 65,5.
  - Kiểu 3: biên độ gấp đôi (0,3 / 0,5 / 0,7), 10 chu kỳ mỗi ngày, 570 h: ở 0,3 A/cm² cell 1–3 chỉ 0–21 µV/h, cell 4–5 là 75–116; ở 0,7 A/cm² cell 4–5 tới 459 µV/h.
- Kết luận của tác giả: số chu kỳ nhiều gấp 10 làm tốc độ già **tăng gấp đôi** (chỉ tính cell 1–3); tăng biên độ không làm hại thêm (chỉ so ở dòng thấp; ở 0,5–0,7 A/cm² thì kiểu 3 già nhanh hơn).
- **Tự tính (🟡):** một chu kỳ đi qua tổng 1,1 A/cm², bằng 0,83 chu kỳ đầy đủ (0 ↔ 0,66 A/cm² danh định). Phần già thêm 14,5 µV/h của cell 1–3 do 9 chu kỳ thêm mỗi ngày, tức **khoảng 39 µV mỗi chu kỳ, 46 µV mỗi chu kỳ đầy đủ**, gấp 110 lần hệ số của [7]. Tính cả năm cell thì gấp 280–390 lần.
- **Hạn chế, nên chỉ cho biết cỡ độ lớn:**
  - Mỗi kiểu một stack; chênh lệch giữa các cell trong cùng stack (5 lần ở kiểu 2, 40–80 lần ở kiểu 3) lớn hơn chênh lệch giữa các kiểu tải.
  - Áp cùng phép trừ cho kiểu 3 thì phần hại do chu kỳ bằng 0 hoặc âm.
  - Phần già thêm gồm cả hại do 9 lần về không tải; độ ẩm khí đo được cũng khác nhau (khoảng 80% ở kiểu 1, 96% ở kiểu 2).
  - Chu kỳ rất chậm (2,4 h), khác xa dao động do gió giật; khác loại stack.

### 32 [Gu24] Guo, Tian, Gong và cs. 2024, *Int. J. Hydrogen Energy* 57:601–615 — đọc trọn (15 trang)
- Stack hở catốt làm mát bằng quạt, **40 cell** (cùng số cell với stack của ta), 51 cm², 860 W ở 40 A, anode kín có xả định kỳ, 75 cặp nhiệt điện, phòng 16–25 °C.
- **Tăng tải đột ngột** 10→40 A: điện áp tụt thấp hơn mức ổn định 5,09 V (Fig. 8a: khoảng 18 V so với 23 V, tức 22%), 20→40 A: 2,71 V, 30→40 A: 1,18 V. Thời gian về mức ổn định đọc ở Fig. 10: khoảng 62 / 38 / 30 s khi tăng, 92 / 79 / 67 s khi giảm (tóm tắt ghi thời gian đáp ứng dài nhất 11,23 s, không nêu định nghĩa, không khớp với hình). Nhiệt độ stack cần 100–200 s mới ổn định.
- **Ngập nước khi tăng tải lúc stack còn mát:** 20→40 A khi quạt chạy 60%, khoảng 1–1,5 phút sau bậc tải một cell tụt dưới 0,2 V, xả nước lâu thì phục hồi. Hạ quạt còn 40% trước bậc tải thì các thử chính thức chạy hết, nhưng 20→40 A vẫn ngập và dao động ở giây 150–210. Không phải cứ nguội và bậc lớn là tệ hơn: 10→40 A bắt đầu ở 27 °C lại chạy êm hơn 20→40 A. Quạt 100% làm stack ngập nước ngay ở 10 A; quạt 40% ở 30 A thì quá 60 °C. Tác giả dừng thử khi có cell dưới 0,4 V hoặc tâm stack quá 60 °C.
- Cùng dòng, lúc giảm tải điện áp cao hơn lúc tăng tải (1,5 V ở 8 A, khoảng 2 V ở 2 A) vì màng ẩm hơn. **Cùng 40 A mà điện áp khác nhau tuỳ cách thử:** 21,3 V sau 10 phút ở 40 A (Fig. 9a), 21,5 V (§2.3), 22,0 V (§3.1), 22,6–23,0 V (Fig. 8a), tới 23,4 V ở phút đầu sau bậc 10→40 A. Tức ±3,7% giữa các mức ổn định, ±4,7% nếu đọc ở phút 1–2.
- **Dùng:** (1) đối chiếu giới hạn đổi công suất 3,3% định mức mỗi giây (30 s cho cả dải): bằng hoặc ngắn hơn tới 3 lần thời gian điện áp ổn định ở đây; bài chỉ thử bậc nhảy nên không cho biết tốc độ nào là an toàn; (2) khi đo công suất lớn nhất trước chuyến phải làm ấm stack trước, giữ tải 1–2 phút, theo dõi điện áp từng cell; (3) sai số của phép đo đó: ±5% (trước ngày 23/12/2026 dùng ±3,6%).
- **Hạn chế:** không đo lão hoá; một stack, 860 W, lớn gần 3 lần stack 300 W của ta; tải điện tử áp bậc nhảy.

### 33 [Wg13] Waag, Käbitz, Sauer 2013, *Appl. Energy* 102:885–897 — đọc trọn (13 trang)
- Ba cell Kokam SLPB 40 Ah, catốt NMC (bài không nêu anốt): **A** mới (42,5 Ah); **B** còn 40,0 trên 42,4 Ah, 200 chu kỳ và 18 tháng cất ở 25–50 °C; **C** còn 38,0 Ah, 1900 chu kỳ và 18 tháng cất. EIS ở −10…40 °C; xung 10 s từ 0,25C tới 4,25C ở 0, 10, 25 °C, SOC 10–90% theo Table 1 (chú giải Fig. 19, 20 lại ghi có 100%). Điện trở xung của bài là phần sụt áp kéo thẳng từ giây 5–10 về đầu xung, chia cho dòng: **không gồm khuếch tán** (§2.1).
- **Điện trở tăng nhanh hơn dung lượng mất rất nhiều** (🟡 tự tính, 25 °C, EIS ở SOC 70%, so với cell A mới): cell B mất 5,7% dung lượng, điện trở gấp 1,7; cell C mất 10,4%, điện trở gấp 3,4. Đo bằng xung ở SOC 50% thì cell C gấp 3,1 ở 0,75C và 2,7 ở 4,25C. Riêng phần chuyển điện tích của cell C gấp 5,7.
- Nhiệt độ: phần chuyển điện tích tăng 2,4–2,7 lần khi lạnh đi 10 °C, năng lượng kích hoạt 50–60 kJ/mol theo tác giả (tự khớp trên −10…25 °C được 56–68). Dạng phụ thuộc nhiệt độ gần như không đổi khi cell già.
- Dòng: điện trở giảm khi dòng tăng, rõ khi lạnh (0 °C: 6,6 mΩ ở 0,25C còn 3,7 mΩ ở 4,25C); cell già có hiện tượng này cả ở 25 °C.
- Mức sạc: thấp nhất ở SOC 30–90% (mới) và 50–70% (già). Phần chuyển điện tích so với SOC 50% (🟡 tự tính, ba cell, −10 và 25 °C): +18% ở SOC 30%, +41% ở 20%, +75% ở 10%. **Cell già còn tăng ở SOC cao:** +37% (25 °C) và +86% (−10 °C) ở SOC 100%.
- Nghỉ từ 8 tới 40 giờ (25 °C, SOC 50%) làm điện trở tăng 5% (mới) và 10% (già) (§3.2); nghỉ dưới 8 giờ thì bài không đo.
- **Dùng:** kiểm dạng công thức sụt áp (mo_hinh §5.3, `ket_qua/khop_dien_ap_pin.txt` mục D), với R_ct và E_ct khớp lại cho từng cell:
  - lệch RMS 2–5% với n = 4–5, so với 14–15% với n = 2 của v1.0;
  - chỉ biết điện trở ở 0,25C rồi đoán ở dòng lớn nhất, 0–10 °C: n = 4 còn thiếu 4–8% (mới) và 7–17% (già); n = 2 thiếu 21–35%;
  - n danh nghĩa chọn một phần theo chính bài này, nên đây không phải kiểm chứng độc lập cho n.
  - Ngoài ra: khoảng của E_ct, E_s; hệ số tăng theo SOC; đầu trên của luật tăng điện trở; sai số ±10% khi đo điện trở trước bay (giả thiết cho lúc nghỉ dưới 8 giờ).
- Số đo lấy từ hình vector trong PDF bằng `scripts/rut_dien_tro_wg13.py`, sai số đọc dưới 1–1,5%.
- **Hạn chế:** NMC chứ không phải LCO điện áp cao; mỗi mức già chỉ một cell, và bài không cho điện trở lúc mới của B và C nên tỉ số trên gồm cả chênh lệch giữa các cell; lịch sử già gồm cả cất ở 50 °C; hạ cánh kéo dài 25–35 s nên còn thêm phần khuếch tán mà bài này không cho biết.

### [Ja25] Jang, Choi, Choi, Kim 2025, *Energies* 18:3262, doi:10.3390/en18133262 (CC BY) — đọc trọn trên trang MDPI, gồm cả 14 bảng
- Tính tay (không thử nghiệm) một bộ trao đổi nhiệt ống chùm dùng nhiệt thải của fuel cell để sấy **không khí nạp vào chính fuel cell** tới −5 °C, trên UAV cỡ MQ-9 bay ở 15.000–30.000 ft. Fuel cell 369 kW làm mát bằng nước, nhiệt thải 388 kW (Table 4), cần 8–58 kW để sấy khí (Table 6).
- So với sấy bằng điện thì đỡ tốn 5% công suất ở 20.000–25.000 ft và tới 15,7% ở 30.000 ft.
- Tác giả nhận xét việc dùng lại nhiệt thải fuel cell trong hàng không còn ít.
- **Dùng:** cho thấy ý dùng nhiệt thải fuel cell trên UAV đã có, nhưng cho fuel cell, **không phải cho pin**. Không lấy số.

### [JR20] Juarez-Robles, Vyas, Fear, Jeevarajan, Mukherjee 2020, *J. Electrochem. Soc.* 167:090547, doi:10.1149/1945-7111/ab9569 (CC BY-NC-ND) — đọc trọn trên trang IOP
- Cell túi thương mại graphite/LCO 5 Ah, thiết kế cho 4,2 V; sạc xả 1C ở nhiệt độ phòng với điện áp sạc 4,2 tới 4,8 V, tới khi còn 4 Ah.
- Sạc 4,2 V: 290 chu kỳ mất 21,7% dung lượng; điện trở (trung bình 10 xung 100 ms ở 1C) tăng từ 28,7 lên 35,8 mΩ, tức **+24,7%, khoảng 1,1% cho mỗi 1% dung lượng mất**. Sạc 4,8 V: từ 17,8 lên 44,4 mΩ sau 13 chu kỳ.
- Tuổi thọ giảm khi điện áp sạc tăng: 290 / 209 / 198 / 134 chu kỳ ở 4,2 / 4,3 / 4,4 / 4,5 V (Table I).
- **Dùng:** thêm một số đo trên đúng hoá học LCO cho thấy quan hệ điện trở – dung lượng rất khác nhau giữa các cell và cách đo. Không mở rộng khoảng trong mô hình: xung 100 ms chỉ thấy phần thuần trở và một phần chuyển điện tích, và 28,7 mΩ cho cell 5 Ah là lớn bất thường (có thể gồm cả điện trở tiếp xúc), nên 1,1% là cận dưới.
- **Hạn chế:** mỗi mức điện áp một cell; các mức trên 4,2 V là sạc quá so với thiết kế của cell, khác cell LiHV thiết kế cho 4,35 V.

# Đợt đọc 24/12/2026 (bài 34–36): đã có ai đổi tốc độ bay khi nguồn đã già chưa

**Trả lời ngắn:** chưa, trong ba bài này. Cả ba coi nguồn còn mới. Hai bài cùng nhóm với [Ti24] phối hợp chuyển động bay với chia công suất; bài còn lại có tính hao mòn nhưng chỉ là chi phí trong một chuyến ngắn, và đặt tuổi thọ fuel cell là một hằng số.

### 34 [Ti22] Tian, Liu, Zhang, Yang 2022, *Int. J. Hydrogen Energy* 47:39239–39254 — đọc trọn (16 trang)
- UAV cánh bằng kiểu Aerosonde 13,5 kg, sải 2,9 m, lai pin mặt trời + fuel cell + pin (22,2 V 6 Ah, 0,04 Ω). Hiệu suất cánh quạt 0,75 và động cơ 0,80 (Table 3), tức 0,60 cho cả hai; bài không nói tới bộ điều tốc và không nêu nguồn.
- Hai tầng MPC phi tuyến: tầng trên bám **quỹ đạo cho trước** sao cho tận dụng pin mặt trời; tầng dưới chia công suất để H₂ quy đổi nhỏ nhất. Luật mờ chỉnh tầm dự báo theo mức cơ động và hệ số quy đổi theo SOC.
- Kết quả là **dùng pin trước, fuel cell sau:** ở quỹ đạo xoắn, pin gánh hết phần tải mà pin mặt trời không đủ, tới khi SOC còn 61% (khoảng giây 420), rồi fuel cell mới phát khoảng 400 W (Fig. 6e, f). Tốc độ gần như không đổi, 25 m/s, do quỹ đạo quy định (Fig. 6c). Nhiệm vụ khoảng 640 s.
- So với luật mờ máy trạng thái: bớt 13,3% H₂ (xoắn) và 56,9% (tứ giác). Nhưng SOC cuối khác nhau (61 so với 68%; 61 so với 77%) và bài không quy đổi. 🟡 Tính tay cho quỹ đạo xoắn: pin xả thêm 9,3 Wh, còn lượng H₂ bớt được chỉ đáng khoảng 4,5 Wh điện (hiệu suất fuel cell suy từ Fig. 6 khoảng 24%, đã gồm xả khí). Vậy kết quả đó chưa chứng tỏ là tiết kiệm năng lượng.
- Chỗ lệch trong bài: chữ ghi chu kỳ quỹ đạo xoắn 100 s nhưng hình cho 300 s (300 s mới khớp với 25 m/s); phần bàn luận nói chiều tác dụng của hệ số quy đổi ngược với phần phương pháp.
- **Không có:** lão hoá; gió giật và ảnh hưởng của nhiệt độ lên fuel cell (tác giả ghi rõ là bỏ qua); chọn tốc độ; mức chừa pin cho hạ cánh; thay linh kiện. Chỉ mô phỏng.
- **Dùng:** ví dụ về cách "dùng pin trước, fuel cell sau" trên UAV cánh bằng, ngược với cách trải đều; đối chiếu hiệu suất 0,60.

### 35 [Ya23] Yao, Wang, Zhou, Li, Liu, Li 2023, *Energy* 262:125405 — đọc trọn (14 trang)
- UAV **bốn cánh quạt** 6 kg, fuel cell 500 W, pin 14,8 V 1,2 Ah. Chuyến mô phỏng khoảng 190 s, bay vòng bán kính 1–3 m vừa đi vừa nhấp nhô (Fig. 6, 7). Chữ "trajectory" trong bài là **đường SOC**, không phải đường bay.
- Tầng trên tìm đường SOC có chi phí nhỏ nhất: H₂ (cả phần quy đổi từ pin), chi phí vận hành fuel cell, **hao mòn fuel cell và hao mòn pin** (Eq. 17). Nhưng **tuổi thọ fuel cell được đặt là một hằng số**, vì theo tác giả còn thiếu nghiên cứu về tuổi thọ fuel cell trên UAV; tức hao mòn fuel cell không phụ thuộc cách chạy. Tuổi thọ pin đếm theo độ sâu xả (Eq. 18). Bài không cho các giá và tuổi thọ đã dùng. Tầng dưới là MPC 5 bước, mỗi bước 0,1 s.
- Dự báo tải bằng mô hình xám ghép Markov, sai số trung bình 0,75%. H₂ quy đổi 1,136 g so với 1,178 g (ECMS) và 1,180 g (luật mờ), tức bớt 3,5–3,8%; kém bản biết trước tải 0,6%. Thử phần cứng trong vòng lặp ở tỉ lệ khoảng 1/17 (fuel cell tới 30 W, pin 7,4 V 350 mAh): kém bản biết trước tải 1,8%.
- **Không có:** nguồn đã già, đổi theo mức già, gió, tốc độ bay, mức chừa pin, thay linh kiện.
- **Dùng:** thêm một bài đưa hao mòn vào hàm chi phí trong một chuyến; và một nhận xét độc lập rằng tuổi thọ fuel cell trên UAV còn ít được nghiên cứu.

### 36 [Ti23] Tian, Liu, Zhang, Shao, Ge, *Int. J. Hydrogen Energy* 50 (2024):1110–1121, lên mạng 10/11/2023 — đọc trọn (12 trang)
- Cùng nhóm và cùng máy bay 25 kg với [Ti24], thêm 120 cell pin mặt trời. C_D0 = 0,05, hiệu suất hệ đẩy 0,6 (Table 1, không nêu nguồn). Pin 22,2 V 6 Ah.
- Tầng ngoài, tính trước khi bay, tối ưu lồi **đường bay, tốc độ (15–25 m/s) và thời gian bay** để phần năng lượng còn phải cấp (tải trừ pin mặt trời) nhỏ nhất, từ điểm đầu tới điểm đích cách khoảng 14 km, tránh hai vật cản. Tầng trong chia công suất bằng MPC bậc hai lồi, bám SOC 60%.
- **Lời giải bay chậm gần hết mức cho phép:** 948 s cho quãng đường khoảng 14,3 km (🟡 đo trên Fig. 8b), trung bình khoảng 15 m/s, đúng giới hạn dưới đặt cho bài toán; công suất gần như không đổi, khoảng 705 W (Fig. 8d). Nguồn coi như mới.
- H₂ 108,5 L so với 111,6 L (MPC phi tuyến) và 127,1 L (luật mờ); SOC cuối 64,4 / 65,8 / 71,7%, phần mô phỏng không quy đổi. 🟡 Tính tay: khoảng 70–85% mức bớt H₂ đó tương đương phần pin xả thêm. Phần trăm in trong bài (3,1 và 16,3%) hơi lệch so với tính lại từ chính số của bài theo cách chia bài nêu (2,9 và 17,1%). Có thử phần cứng trong vòng lặp, tải và pin mặt trời giả lập.
- **Không có:** lão hoá, gió, mức chừa pin cho hạ cánh, đo mức già, thay linh kiện.
- **Dùng:** (1) tối ưu cả đường bay lẫn tốc độ trên UAV cánh bằng có fuel cell đã có từ [Ti23], khi nguồn còn mới; (2) với nhiệm vụ tính theo quãng đường, lời giải ít năng lượng nhất cũng bay gần tốc độ thấp nhất cho phép, cùng hướng với mo_hinh §8.5.

**Điều rút ra chung cho bài báo:** ba bài của nhóm này ([Ti22], [Ti23], [Ti24]) đều so H₂ khi SOC cuối khác nhau. Muốn so công bằng thì phải so ở cùng SOC cuối hoặc quy đổi phần pin dùng lệch, như mo_hinh §8.4.

# Đợt đọc lại 24/12/2026 (tối): bảng "Các nghiên cứu gần nhất đã làm tới đâu"

Người viết chính đọc lại từng bài trong bảng ở [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D: Q25, [1], [4], [5], [7], [15], [16], [27], [29], [30], [34], [35], [36], K26, M24b, Wa19, Ag25, HNEI09 (chương 1.1.2) và đọc trọn thêm S21. Sau đó ba lượt đọc độc lập chấm lại mà không biết kết quả trước. Những điều sửa hoặc rõ hơn:

- **[Ag25]:** câu "không khả thi" trong bài dành cho cấu hình có pin cạn trong một hành trình với cỡ nguồn danh định, tức nguồn còn mới. Bài **không** xét nguồn đã già còn chạy được không; bảng cũ ghi "có" là sai. Phần già theo thời gian chỉ có ở pin (Eq. 30).
- **[Wa19]:** chiến lược được tính lại theo tuổi, nhưng bài chỉ nói cập nhật đường đặc tính của fuel cell; không nói dung lượng pin đã mất có được đưa vào hay không. Vì vậy chấm một phần.
- **[Pa26]:** hệ đã già bay hết chuyến trong mô phỏng, và khi bù bằng pin thì SOC cuối về 0 (0,17 trước khi già, Table 3), nhưng bài không bàn tới. Không nêu bộ điều khiển nhận thông tin già nào.
- **Q25:** §2.5 nhắc có số đo sau năm tháng để không, nhưng không có đường, số hay số hạng nào cho phần đó; mở đầu nói chiến lược dùng "sức khoẻ nguồn", còn bộ mờ thật chỉ nhận tải và SOC (Table 4).
- **[15] Ma 2023:** điện áp fuel cell sau 1000 giờ chỉ là ước lượng sau; "27,72 V" trong chữ có vẻ in nhầm vì hình cho khoảng 25,71 V.
- **HNEI09:** báo cáo ra tháng 5/2016. Chương này không nói Ion Tiger là loại máy bay gì.
- **M24b** *(xem lại bản arXiv ngày 25/12/2026)*: bộ dự báo (Dynaformer) suy ra mức già từ 20 giây đầu rồi **dự báo đường điện áp của cả chuyến** (§2.2); bộ điều khiển chọn điểm đến và độ cao, và bị phạt nặng nếu điện áp xuống dưới ngưỡng hết điện trước khi tới nơi. Bài có bản tạp chí: *Reliab. Eng. Syst. Saf.* 259 (2025) 110897, doi:10.1016/j.ress.2025.110897; bản đó chưa đọc, bài báo đang trích bản arXiv đã đọc trọn.
- **Ku18:** dung lượng và điện trở của từng pack được nhận dạng lại trước các chuyến bay thử (tr. 4) để dự đoán thời gian bay còn lại; mức chừa 30% thì giữ cố định.
- **R26:** ngày 24–25/12 trang của nhà xuất bản báo lỗi nên chưa mở lại được toàn văn. Câu trong bài báo chỉ dùng những gì vừa có trong ghi chú cũ vừa có trong tóm tắt của bài: 22 cell chạy theo chu trình tải kiểu hàng không, đánh giá sức khoẻ pin bằng cả dung lượng lẫn điện trở, ở lần đo cuối 20/21 cell bị giới hạn bởi điện trở. Bài chưa được chấm theo năm tiêu chí nên không có trong bảng.
- **Q25:** phần mở đầu của bài viết rằng chiến lược dùng dữ liệu về sức khoẻ của nguồn; bộ điều khiển mờ thật chỉ nhận công suất yêu cầu và SOC. Bài báo của mình nêu rõ điều này khi nói "chỉ [Pa26] thử một trường hợp nguồn đã già".

### [S21] Sharma, Atkins 2021, arXiv:2103.01883 — người viết chính đọc trọn (10 trang) ngày 24/12/2026
- UAV sáu cánh quạt, hai pack LiPo 3S mắc song song, có công tắc chọn dùng pack 1, pack 2 hoặc cả hai. Tham số pin (OCV, R0 5,5–6 mΩ mỗi cell, 3,03 Ah) đo trên một pack 3S 3000 mAh ở 1C.
- Mức già cho trước, ba hạng: khoẻ, trung bình (dung lượng × 0,8 **hoặc** R0 × 2), yếu (cả hai) (Table II, IV). Không mô hình pin già thêm.
- Chính sách MDP tính riêng cho từng tổ hợp sức khoẻ và nhiệt độ (trên hay dưới 50 °F), rồi tra bảng khi bay (Fig. 9). Chuyển động và gió Dryden mô phỏng Monte Carlo.
- **Kết quả liên quan:** một pack khoẻ, một pack yếu mà cứ dùng cả hai thì không bay hết chuyến; cả hai pack đều yếu thì hỏng chắc. Tác giả kết luận phải có bộ lập kế hoạch đổi nhiệm vụ khi pin không đủ (§VII).
- Không có: fuel cell, già khi cất kho, lúc thay pin (chỉ dẫn ngưỡng 20% của ASTM F3005). Chỉ mô phỏng.

# Đợt đọc 29/12/2026: stack thật của Mugin EV-350

### [QH24] Quintana Hernández 2024, luận văn thạc sĩ, Universidad de Sevilla (tiếng Tây Ban Nha, 167 trang PDF) — đọc trọn
- Cùng tác giả và cùng máy bay với Q25. Bạn Quốc Anh tìm ra tài liệu này.
- **Stack là Spectronik Protium-300**, 40 cell, 300 W (Table 6.1, trang 54 của PDF). Mức H₂ 0,3143 g/phút ở 300 W (Eq. 8.3) trùng với Q25.
- Hai cấu hình thử: một stack + hai pack 32 Ah, hoặc hai stack + một pack (chương 11). Q25 dùng ba stack + một pack.
- Khối lượng (Table 6.1–6.3, 6.6): stack 0,77 kg, bộ điều khiển FLY 3.1 0,11 kg, bình 1,85 kg, bộ điều áp 0,27 kg, pack Tattu 32 Ah **3,58 kg** (trang của Grepow ghi 3,42), bộ quản lý pin 0,50 kg, DC/DC Cerebral-55 1,46 kg, khung 6,2 kg (Q25 ghi 6,7). Hướng dẫn của hãng trong phụ lục lại ghi stack 0,93 kg và bộ điều khiển 0,24 kg (FLY 3.0).
- Công suất theo chế độ bay (Table 6.5, trang 59 của PDF): cất cánh tối đa 4230 W, **chuyển tiếp 5264 W**, hạ cánh 3450 W, hành trình tối đa 800 W, ở 46–50 V. Không ghi thời gian giữ và nguồn của số liệu; luận văn ghi rõ chưa bay thử (§6.7). Mô hình ở đây lấy cất cánh khoảng 4,0 kW và hạ cánh 2,9 kW theo Q25, thấp hơn bảng này.
- Mô hình lão hoá giống Q25 (cùng hệ số). Stack để không trên 6 tháng bị sụt, chạy bình thường thì hồi lại (Fig. 8.7), không cho số.

### [Pro300] Spectronik Protium-300 User Guide V5.0 (8/2022), trong phụ lục [QH24] — đọc trọn
- 300 W (12,5 A ở 24 V), 24–36 V, hiệu suất 48% theo LHV, môi trường 1–40 °C, ngắt ở 65 °C và ở **22 V** (§2.1). Hai quạt 12 V vừa làm mát vừa cấp không khí.
- **Không được kéo điện áp dưới 24 V hoặc lấy quá 300 W** (§3.3). Tăng tải không quá 25 W/s khi điều khiển công suất, 1 A/s khi điều khiển dòng.
- Cứ 15–30 s stack tự ngắt khoảng 100 ms để giữ ẩm màng; nguồn đệm phải gánh được toàn bộ tải trong lúc đó (§3.3).
- Không dùng thì nên chạy lại mỗi tháng một giờ ở 24 V (§5.1).

### 53 [Zh24b] Zhao, Wang, Wu 2024, *Renew. Sustain. Energy Rev.* 197:114408 — đọc trọn (27 trang, 30/12/2026)
- Phần đầu là thống kê 407 bài về fuel cell hở catốt làm mát bằng không khí; phần sau (mục 6) là **thí nghiệm cất kho** của chính nhóm tác giả trên một cell 50 cm² và một stack 6 cell.
- Cách thử: đưa buồng tới nhiệt độ cần thử, giữ **24 giờ** không chạy (độ ẩm 26%), về 25 °C rồi đo. Một số phép thử ẩm nóng kéo dài 5 ngày.
- Một cell, ở 0,8 A/cm² (§6.3, Hình 22a): cất ở −40, 0 và 30 °C thì điện áp gần như không đổi (dưới 0,01 V); 50 °C giảm 0,05 V; 60 °C giảm 0,06 V; 75 °C giảm 0,19 V.
- Chạy lại thì hồi: sau khi cất 50, 60, 75 °C cần 30 phút, 1 giờ, 3 giờ. Tác giả giải thích là màng mất nước rồi được nước sinh ra bù lại.
- Stack 6 cell cất 75 °C: chạy lại 5 giờ vẫn thấp hơn ban đầu 0,5 V; cất −40 °C gần như không đổi. Cất ở độ ẩm 0% thì giảm rõ, chạy ngắn là hồi.
- **Dùng được gì:** chỉ cho biết 24 giờ ở 30 °C không gây hại tức thời và từ 50 °C trở lên thì có. **Không cho tốc độ già sau nhiều tháng**, nên không đủ để lấy hệ số nhiệt độ cho v_ngày (§6.1). Số đo dài hạn vẫn chỉ có ở 20 °C [21, 2021] và 24 °C [25, 2014].
- Mâu thuẫn cần lưu ý: Bảng 6 ghi độ ẩm 2% cho phép thử 75 °C, trong khi các mức khác là 26%; có thể là lỗi in. Chú thích Hình 22 ghi stack năm cell, phần chữ ghi sáu cell.
