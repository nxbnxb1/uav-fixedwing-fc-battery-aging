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
  - Tải quá độ 0,4815 µV/(kW/s); start-stop 13,79 µV; idling 8,622 µV/h; công suất cao 10,00 µV/h.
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
  - Chi phí chuyến bay: DP 0,4534; ECMS 0,5526; SDRL 0,4718 (SDRL đạt 96,1% so với DP).
  - SDRL so với ECMS: chi phí H₂ −15,3%, chi phí suy giảm FC −18,5%, tổng chi phí −14,6%. Chi phí suy giảm pin lại **tăng** (0,0095 → 0,0181).
  - Tỷ lệ điểm làm việc FC nằm trong vùng bình thường: DP 99,5%, SDRL 93,05%, ECMS 65,7%.
  - Stress σ: DP 0,107, SDRL 0,129, ECMS 0,140.
  - Không vi phạm ràng buộc SoC trong cả huấn luyện lẫn triển khai (Fig. 9).
- **Hạn chế**:
  - Chỉ mô phỏng. Dữ liệu không được chia sẻ.
  - Nhiệm vụ chỉ dài 300 s, nên chi phí lão hoá là chi phí **trong một chuyến**.
  - **SOH không có trong state**, nên chính sách không thích nghi khi FC hoặc pin đã lão hoá tích luỹ. Đây chính là khoảng trống mà đề tài có thể nhắm vào.
- ⚠️ **Cảnh báo**:
  - (1) Abstract ghi "giảm 15,3% suy giảm FC", nhưng Table 4 cho thấy 15,3% là mức giảm chi phí H₂; suy giảm FC giảm 18,5%.
  - (2) Eq. 5 gọi ΔV là "phần trăm" nhưng hệ số lại có đơn vị µV.
  - (3) Hệ số của Gao **khác Q25**: tải quá độ 0,4815 µV/(kW/s) so với 0,0441 µV/ΔkW; idling 8,622 so với 8,662 µV/h; Ea 307,3 so với 370,3. Cần đọc **Chen 2015** và **Wang 2011** gốc để biết bên nào đúng trước khi dùng các hệ số này.
- **Liên quan: CAO.** Đây là bài duy nhất đã đọc có UAV cánh bằng + FC + pin, với chi phí lão hoá của **cả hai** nguồn nằm trong hàm mục tiêu của EMS.

## [9] Pei, Chang, Tang 2008, *IJHE* 33:3829 (đã đọc toàn văn)
- **Eq. 3:** T_f = ΔP / [k_p(P′₁n₁ + P′₂n₂ + P′₃t₁ + P′₄t₂)]. ΔP = 10%: cell giảm 10% điện áp tại dòng giới hạn (dòng ứng với 0,7 V/cell lúc mới), §3.2.
- **Xe buýt pin nhiên liệu:** 43000 km; 5 stack, mỗi stack 100 cell × 280 cm² (Chen 2015 ghi 274 cm²). Hết tuổi thọ sau khoảng 1100 h.
- **Phổ tải của xe:** 56 lần chuyển tải/h, start-stop 0,99/h, idle 13 min/h, công suất cao 14 min/h (§3.1). Bài in nhầm "n1 = 0,99"; phải là n₂.
- **k_p = 1,72** (§3.2): tỉ số giữa suy giảm khi xe chạy thực tế và khi chạy cùng chu trình trong phòng thí nghiệm (0,00534 %/h).
- **Start-stop** (§3.3.1): khởi động → idle 1 phút ở 10 mA/cm² → dừng → purge H₂ bằng N₂ → chờ điện áp về 0. Kết quả **0,00196 %/chu kỳ**.
- **Idle** (§3.3.2): 10 mA/cm², ≤ 0,9 V/cell, ≤ 60 °C, tỉ lượng không khí 2,5, H₂ 1,2. Kết quả **0,00126 %/h** sau khi trừ ảnh hưởng start-stop.
- **Chuyển tải** (§3.3.3): idle ↔ công suất định mức, 2000 chu kỳ/ngày. Đo được 0,0000606 %/chu kỳ, còn **0,0000593 %/chu kỳ** sau khi trừ ảnh hưởng idle và start-stop.
- **Công suất cao** (§3.3.4): công suất định mức ở điện áp giới hạn. Đo được 0,00199%, còn **0,00147 %/h** sau hiệu chỉnh.
- **Kiểm chứng:** tính ra T_f ≈ 1000 h, so với 1100 h thực tế (§3.4). Đóng góp vào suy giảm: chuyển tải 56%, start-stop khoảng 1/3 (Fig. 10).
- **Xả điện áp hở mạch nhanh sau khi dừng:** start-stop chỉ còn 0,0000234 %/chu kỳ, tuổi thọ khoảng 1500 h (§4, Fig. 12). Không xả thì điện áp hở mạch còn > 0,8 V/cell khoảng 5 phút (Fig. 11).

## [8] Chen, Pei, Song 2015, *Applied Energy* 142:154 (đã đọc toàn văn)
- **Stack** (§2): 10 kW, 100 A, 100 cell × 274 cm², 60 °C, áp suất khí quyển; dùng trên xe buýt Olympic 2008.
- **Table 1** (µV mỗi cell): start-stop 13,79/chu kỳ; idling 8,662/h; chuyển tải **0,4185/chu kỳ**; công suất cao 10,00/h; cả chu trình lái 42,16/h.
- **Eq. 3:** phổ tải × Table 1 = 41,44 µV/h, lệch 1,7% so với đo. Kiểm tra lại cho kết quả đúng, nên đơn vị "mỗi chu kỳ" là chắc chắn.
- **Eq. 5:** T_f = ΔV/[k·(n̄₁V′₁ + t̄₁U′₁ + n̄₂V′₂ + t̄₂U′₂)], k ≈ 1,72. Eq. 7–8 là dạng tổng quát cho mọi ứng dụng, với điều kiện suy giảm tuyến tính.
- **Table 2:** hai xe buýt, tuổi thọ dự báo 2600 h và 1900 h. EoL = giảm 10% điện áp tại dòng định mức.
- **§3:** dự báo tuổi thọ còn lại trực tuyến (Eq. 9–23). Cập nhật k hằng tuần và các tốc độ suy giảm mỗi 4 tuần theo điện áp đo. **Có thể dùng làm khung ước lượng SOH_fc trong EMS.**
- **§4:** tuổi thọ kinh tế (Eq. 24–40). Table 4: 50 $/kW, 88 kW, k = 1,5, 6 µV/h; kết quả 5581 h.
- **Lỗi trong bài:** Table 4 dùng k = 1,5 thay vì 1,72; Eq. 17 bị chèn lệch trang; §4.1 trỏ sai số phương trình.
- **Không có** giá trị 0,4815 µV/(kW/s) hay 8,622 µV/h. Hai giá trị này trong G23 Table 1 là lỗi chép.

## [10] Wang J. et al. 2011, *J. Power Sources* 196:3942 (đã đọc toàn văn)
- **Cell:** A123 26650 LiFePO₄/graphite, 2,2 Ah, hạ định mức xuống 2 Ah.
- **Ma trận thử:** −30…60 °C, DOD 10–90%, xả C/2…10C.
- Ở C/2, DOD gần như không ảnh hưởng khi vẽ theo thời gian (Fig. 3–4).
- **Eq. 5 (C/2):** Q_loss = 30330·exp(−31500/(8,314T))·Ah^0,552. **Table 1:** mô hình riêng cho từng C-rate.
- **Eq. 7, mô hình tổng quát:** Q_loss = B·exp[(−31700 + 370,3·C)/(RT)]·Ah^0,55.
- **Table 3:** B = 31630 (C/2), 21681 (2C), 12934 (6C), 15512 (10C). Ah = số chu kỳ × DOD × 2, tức chỉ tính throughput xả.
- **Nhiệt độ:** fit ở 15–60 °C; số liệu 0 °C bị loại (§3.1). Ở C-rate cao, dùng nhiệt độ bề mặt cell (Table 2).
- **Kết luận:** Q25 ghi 370,3 là đúng; G23 ghi 307,3 là sai. Tác giả cho rằng mô hình áp được cho Li-ion khác "nếu cơ chế lão hoá tương tự" (§4).

## [6] Deng et al. 2026, *GEIT* 100465, bản pre-proof (đã đọc toàn văn) → liên quan TRUNG BÌNH
- **Nền tảng:** UAV **quadrotor**, không ghi khối lượng. Ba nguồn: PEMFC 9 kW + pin 48 V 40 Ah + siêu tụ, mỗi nguồn có DC/DC riêng (Table A1).
- **Nhiệm vụ:** profile tổng hợp 360 s; bản thử có nhiễu, gió giật và bước tải khẩn cấp.
- **EMS:** chia tần số bằng hai bộ lọc EMA có tần số cắt thích nghi theo SOC (Eq. 26–32) + baseline luật vật lý cho FC (Eq. 33–44) + SAC hiệu chỉnh ±10% (Eq. 46–48).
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

## [7] Boukoberine, Donateo, Benbouzid 2022, *IEEE TEC* 37(3):2080 (đã đọc toàn văn; các bảng là ảnh) → liên quan THẤP
- **Nền tảng:** multirotor DJI M100 + module FC Intelligent Energy 650 W. Profile tải lấy từ chuyến bay của hexacopter Y6, lặp 5 lần (khoảng 1000 s).
- **EMS:** chia tần số + luật (FSRB). Tham số tối ưu offline bằng thuật toán di truyền đa mục tiêu: H₂ và độ lệch SOC theo các chế độ CS/CD/CI (Eq. 5).
- **Lão hoá:** **không** mô hình hoá cho cả FC lẫn pin.
- **Kết quả:** chiến lược CS tốn 10,76 g H₂ so với 11,35 g của RB-EMS (−5,2%; bài ghi 5,1%). Phép so sánh không công bằng vì RB-EMS sạc pin từ 70% lên 79%.
- **Lỗi:**
  - FC "cấp 800 W" trong khi định mức 650 W.
  - Eq. 7 thiếu khối lượng mol và hệ số 2 trong công thức H₂.
  - Con số tiết kiệm €1450 dùng số liệu của Ballard, không phải của module đang thử.

## [5] Yue, Jemei, Gouriveau, Zerhouni 2018, IEEE VPPC (đã đọc toàn văn) → TRUNG BÌNH
- **Nền tảng:** xe điện Tazzari Zero, 698 kg. FC 16 kW làm bộ kéo dài tầm hoạt động; pin LiFePO₄ 80 V 40 Ah nằm trên bus là nguồn chính (Table I). Chỉ mô phỏng, chu trình WLTC Class 2.
- **Dự báo RUL:** particle filter với mô hình hai hàm mũ (Eq. 3; hệ số a, b, c, d không công bố), huấn luyện trên dữ liệu một cell của NASA. EoL pin = mất 30% dung lượng; EoL FC = suy giảm 10% (chỉ định nghĩa, không dùng).
- **EMS:** mờ Mamdani, đầu vào P_dem, SOC, RUL_bat (0–1500 h); 36 luật (Table II). RUL ngắn thì tăng dòng FC thêm một bậc. RUL chỉ đưa vào **một lần**, tại giờ thứ 200. Sức khoẻ FC không vào EMS.
- **Mô hình hao mòn pin dùng để đánh giá** (Eq. 5–7): Ah có trọng số, F(SOC) = 1 + 3,25(1 − SOC)², G(i) = 1 + 0,45 hoặc 0,55·|i|/i_nom.
- **Kết quả:** hao mòn pin giảm 4,75% (Fig. 10). Không có số liệu H₂ hay lão hoá FC.
- **Lỗi:**
  - Sai số RUL ghi 6,8% không khớp số liệu (tính lại được 7,5–11,9%).
  - Tên tập mờ giữa Fig. 7 và Table II không khớp nhau.
  - Dữ liệu dự báo (một cell NASA) không khớp với pack thật trên xe.
- **Ý tưởng dùng được:** đưa SOH (chuẩn hoá 0–1) của **cả hai** nguồn vào EMS và cập nhật sau mỗi nhiệm vụ.

## [11] de Hoog et al. 2017, *Applied Energy* 200:47 (đã đọc toàn văn) → không dùng làm mô hình chính
- **Cell:** pouch NMC/graphite EIG 20 Ah, 3,65 V, tối đa 5C (Table 1). 146 cell, 36 điều kiện chu kỳ và 30 cell lưu kho, khoảng 2,5 năm thử.
- **Phần chu kỳ** (Eq. 1): mặt đa thức RCD(FEC, DoD) ở 25/35/45 °C. **Không công bố hệ số.** Ảnh hưởng của SOC trung bình chỉ đo ở 35 °C. Bỏ qua C-rate vì chênh lệch nhỏ trong khoảng C/3–2C (Table 4: độ dốc 0,0090 / 0,0089 / 0,0102).
- **Phần lưu kho** (Eq. 4–5, Table 5): f = a·t^b·SOC^c + d·t·SOC. In ra không tái tạo được: không ghi đơn vị, và d3 viết là "001928".
- **Cách cộng:** lão hoá tổng = chu kỳ + lưu kho (cộng chồng). Không có mô hình tăng điện trở.
- **Kiểm chứng:** với chu trình WLTC "normal", dự báo 6,36% so với đo 3,32% sau 17 tháng (lệch khoảng 2 lần, Table 7).
- **Lỗi khác:** cột "RMSE" không khớp số liệu; Eq. 1 không có số hạng chéo; khoảng hợp lệ ghi khác nhau giữa abstract và thân bài.

## [12] Götten et al. 2021, *CEAS Aeronaut. J.* 12:589 (đã đọc toàn văn, CC BY)
- **Phương pháp:** CFD URANS (StarCCM+, k-ω SST, chảy rối hoàn toàn) cho 10 UAV giám sát cánh bằng, 25–630 kg, dựng lại hình học bằng OpenVSP. Cánh dùng NACA 0015 ở góc 0°, nên chỉ có lực cản ở lực nâng bằng 0; hiệu chỉnh sang NACA 4415 bằng ×1,08 cho cánh. Không mô hình hoá hệ đẩy.
- **Eq. 1:** C_D,min = C_feq·S_wet/S_ref.
- **Table 3:** C_D0 = 0,030–0,062; C_feq trung bình 0,01084 (0,01115 sau hiệu chỉnh). UAV 1 (25 kg, S = 1 m², S_wet = 4 m²): C_D0 = 0,0516 / 0,0528.
- **Fig. 11, tỉ trọng lực cản trung bình:** càng 28%, turret 19%, cánh 27%, thân 17%, đuôi 5%. Lực cản áp suất chiếm 57–73%.
- **Kiểm chứng:** so với hầm gió Pioneer, sai lệch trong 5% đến khoảng 8° góc tấn.
- **Lỗi:** C_feq trung bình in thành 0,1084; hiệu chỉnh của UAV 5 là +7,5% trong khi bài ghi < 3%; tỉ trọng 53% trong text không khớp 49% trong Fig. 11.
- **Không có** cấu hình VTOL, không có e, không có η.

## [13] Mus et al. 2025, *J. Power Sources* 660:238467 (đã đọc toàn văn)
- **Stack:** H3 Dynamics HES A250: 250 W net ở 8,9 A, 37 cell, open-cathode, một quạt vừa cấp O₂ vừa làm mát. Purge kèm ngắn mạch 50–100 ms mỗi 10 s.
- **Điều kiện thử:** buồng khí hậu, 6 điều kiện từ 0 đến 35 °C, RH 9–81%. Không thay đổi áp suất.
- **Eq. 3, quạt:** P_fan = 0,41453 + 28,2302·PWM^2,391 W (R² = 0,9945).
- **Table 3:** ở 35 °C, khô (RH 9%) kém ẩm (RH 75%) 1,36 W tại 1 A và 13,03 W tại 9 A (4,1–5,3%).
- **Table 5:** chênh lệch công suất thô lớn nhất 15,69 W (6,2%) tại 9 A.
- **Fig. 7a:** quạt < 2 W ở ≤ 25 °C; ở 35 °C và 9 A tốn 12–15,2 W.
- **Fig. 8:** nhiệt độ stack 40–45 °C ở tải cao.
- **Không có** công thức hiệu chỉnh theo môi trường và không nghiên cứu lão hoá.
- **Lỗi nhỏ:** Table 4 hàng 5 A ghi 62,3% nhưng đúng là 62,7%; dòng định mức ghi 8,9 A và 9 A ở hai chỗ.

## [14] Pratt, Brouwer, Samuelsen 2007, *J. Propulsion & Power* 23(2):437 (đã đọc toàn văn)
- **Stack:** DCH Enable, thụ động (không quạt), 23 cell × 13 cm², dòng rất thấp (khoảng 24–60 mA/cm²).
- **Điều kiện thử:** buồng chân không 10–101 kPa, thiết kế thí nghiệm + ANOVA.
- **Eq. 1, 3–7:** p_O2 = x_O2·P; Nernst; Butler–Volmer với i₀ ∝ p_O2^y, y = 1.
- **Kết quả tại 50 Ω:**
  - Giảm áp 101 → 70 kPa: −0,035 V/cell (bài in nhầm "0,35").
  - Giảm áp 101 → 23 kPa: −0,13 V/cell.
  - Áp thấp kèm lưu lượng khí thấp: −0,28 V/cell.
- Nhiệt độ và RH không có ý nghĩa thống kê trong khoảng thử.
- **Lỗi:** dữ liệu thô Table 3 không nhất quán (R ≠ V/I; dòng ghi "039"); điểm áp suất cuối ghi khác nhau (25,3 / 23,3 / 23,8 kPa).
- Bài dẫn lại số liệu cấp hệ thống của Plug Power và Ballard; đó không phải số đo của chính bài.

## [15] Zhou, Ravey, Péra 2021, *Energy Convers. Manag.* 229:113721 (đã đọc toàn văn, bản tải lần 2)
- **Nền tảng:** xe sedan (ADVISOR), PEMFC 30 kW, 300 cell; pin A123 ANR26650M1, 97S10P, 7,4 kWh. EMS dạng MPC + DP với dự báo tốc độ bằng chuỗi Markov học trực tuyến (OL-MC); bước 1 s, H_p = 10 s.
- **Lão hoá FC** (Eq. 5, Table 2): start-stop 13,79 µV/chu kỳ; công suất cao 10,00 µV/h; công suất thấp 8,66 µV/h (ba giá trị này dẫn [8]); chuyển tải **0,0441 µV/ΔkW** (dẫn F16).
  - Ngưỡng vùng: thấp ≤ 0,2·P_max, cao ≥ 0,8·P_max.
  - **Không có** hệ số công suất trung bình 4,881 µV/h, cũng không có ngưỡng P_max/3 mà Q25 dẫn tới bài này.
- **Eq. 21:** chi phí chuyển tải = α_shift·Σ|ΔP_FC|·ΔT/(1000·N_FC), N_FC = 300 cell. Tức ΔP được quy về **kW trên mỗi cell**.
- **Table 5:** U_EoL = 60000 µV (60 mV/cell, dẫn Hua 2020). Eq. 35: D_FC = ΔU_permitted/(k·ΔU_rate), lấy k = 1.
- **Lão hoá pin:** dùng mô hình Wang 2011 (Eq. 9–10, Table 4: B = 31630 / 21681 / 12934 / 15512).
  - Eq. 11–13: SoH = 1 − ∫|i_cell|dt/(2·N_EoL·Q_cell). Hệ số 2 là do tính cả dòng sạc lẫn xả, nhất quán với Ah chỉ tính phần xả của Wang.
  - EoL pin = mất 20% dung lượng.
- **Kết quả** (WLTP Class 3, Fig. 9):
  - Độ giảm điện áp FC: DP 14,06 µV; MPC tối thiểu chi phí 15,82 µV; MPC tối thiểu H₂ 16,51 µV; luật 17,55 µV (text ghi 17,26).
  - H₂: 0,1709 / 0,1825 / 0,1848 / 0,2287 kg.
  - Trung bình 5 chu trình: chi phí giảm 14,17% so với luật, 2,23% so với MPC tối thiểu H₂; tuổi thọ FC 1638 h, dài hơn chiến lược luật 8,48%.
- **Start-stop chiếm phần lớn chi phí** (Fig. 10, 12). Khuyến nghị giữ FC luôn bật, công suất tối thiểu khoảng 100 W.
- **Lỗi:**
  - Độ giảm điện áp của chiến lược luật ghi 17,26 µV trong text nhưng 17,55 µV trong Fig. 9.
  - Mục (6) của kết luận viết "non-horizontal road" trong khi mô hình là đường bằng.
  - Các dấu trừ trong Eq. 10, 13 bị mất khi trích xuất text.

## [3] Boukoberine, Zia, Benbouzid, Zhou, Donateo 2021, *Energy Conv. Manag.* 236:113987 (bản HAL, đã đọc toàn văn) → LOẠI

- Nền tảng: quadcopter DJI M100 với module Intelligent Energy 650 W. Profile tải lấy từ chuyến bay của một hexacopter Y6 1,9 kg chạy pin (260 s), lặp lại thành 42 phút.
- Chiến lược: RB (FC chạy công suất cố định), FSRB (chia tần số + luật theo SOC) và ECMS (hệ số tương đương λ theo SOC, Eq. 1–3, giải bằng fmincon).
- Kết quả: H₂ 22,047 / 22,004 / 21,385 g; ECMS giảm 3% (Table 4).
- **Không có mô hình lão hoá nào.** Câu "kéo dài tuổi thọ" chỉ là nhận định định tính.
- ⚠️ Mâu thuẫn số liệu:
  - RB cho FC chạy 800 W, trong khi công suất liên tục tối đa của FC là 650 W (Table 3).
  - Tải đỉnh 1319 W lấy từ một drone khác.
  - Điện áp FC 21,5 V nằm ngoài dải 25,2–29,6 V của datasheet.
  - Con số "+21,81 phút kỷ lục thế giới" chỉ là ngoại suy tuyến tính 3% × 12 h 7 min.
- Lý do loại: multirotor, không có lão hoá, chất lượng số liệu kém.

## [2] B19: Boukoberine, Zhou, Benbouzid 2019, *Applied Energy* 255:113823 (bản HAL, 56 trang, đã đọc toàn văn) → liên quan THẤP–TRUNG BÌNH

- Review rộng, chủ yếu mô tả. Khoảng 1/4 thân bài nói về phân loại và ứng dụng UAV. Trong 176 tài liệu tham khảo, chỉ khoảng 11 bài thực sự về EMS cho UAV.
- **Kiến trúc** (Sec. 3.3.1, Sec. 4, Table 11):
  - FC có hằng số thời gian cỡ giây; tải thay đổi nhanh gây thiếu nhiên liệu, ảnh hưởng tuổi thọ (trích [147]).
  - Kiểu passive có nhược điểm "Sources Reduced lifetime".
  - Không có phương pháp định cỡ.
- **EMS được tổng hợp** (Sec. 4, Table 13): rule-based (Lee 2014 [167]: FC giới hạn 50–180 W, SOC tối thiểu 45%), fuzzy (Zhang 2018 [164]) và một nghiên cứu DP (Bradley 2009 [174]). **Không** có ECMS, MPC hay RL.
- **Lão hoá**: gần như không đề cập. Không có mô hình lão hoá, không có SOH, không có EMS theo suy giảm. Tuổi thọ chỉ được bảo vệ gián tiếp qua ngưỡng SOC và cửa sổ công suất FC.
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
- Table 5: 13 nghiên cứu định cỡ FC/pin cho UAV cánh bằng, không nghiên cứu nào xét lão hoá hay môi trường.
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

- Chỉ 4 nghiên cứu kết hợp EMS với lập đường bay: Tian 2022 (IJHE), Yao 2023 (Energy), Tian 2024 (IJHE), Tian 2024 (AST). Các bài này **chưa đọc**; nếu cần sẽ nhờ tải.
- Chưa có nghiên cứu thực nghiệm nào về lập đường bay theo năng lượng cho UAV hydro (Table 6).

## K26: Kayaoğlu et al. 2026, *Materials* 19(12):2548. Dùng thận trọng

- Quadcopter 5,8 kg, PEMFC 500 W, LiPo 4S 8 Ah.
- **MPC** (Eq. 16): trọng số 1 / 0,25 / 0,08 / 0,15; tầm dự báo Np = 10; ramp FC 20 W/s.
- **Độ nhạy lão hoá** (Sec. 4.6): sau 100 chu kỳ, điện áp giảm 3,2%, thời gian bay còn hơn 97% so với ban đầu.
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
- Bài UAV có lão hoá được dẫn: Ma 2023 IEEE TIE (bài 16), G23 (đã có), Yan 2025 IEEE TTE (bài 17), Cheng 2021 IJES (có thể là bài 18).
- Kết luận chính: các EMS UAV hiện nay "health-unaware". Hàm mục tiêu đề xuất J = w1·H₂ + w2·Bat_deg + w3·FC_age nhưng không định nghĩa hai số hạng sau.

## [16] Ma et al. 2023, *IEEE TIE* 70(9):9046 (đã đọc toàn văn) → LOẠI
- MPC giảm tổn hao nội bộ FC (mô hình Nehrir–Wang, hệ số trong Table I) và pin (Eq. 18, đa thức theo I và SOC²) cộng H₂, kèm "quỹ đạo vận hành" FC dạng a·e^{bI} + c·e^{dI} đổi theo pha bay (Table IV).
- HIL bằng dSPACE; **FC được giả lập bằng nguồn dòng điều khiển**. FC 50 cell 26 V/38,5 A, pin 24 V 10 Ah, 4 động cơ 200 W, profile 1000 s, đỉnh 800 W. Table VI ghi W = 5000 N, không khớp công suất 800 W.
- Lão hoá: không có mô hình. "Lặp profile 3600 lần để có điện áp sau 1000 h" theo [21] của họ, không cho phương trình. Kết quả mâu thuẫn: Fig. 16d 25,75 V (LOMPC) < 27,72 V (ECMS); Table VII sụt áp 0,28 V (LOMPC) > 0,25 V (ECMS) nhưng ghi "tối ưu 12%".
- "Stress" là thành phần tần số cao (wavelet) của công suất: 5,15 so với 12,43 (FC). Không quy đổi ra µV.

## [17] Yan et al. 2025, *IEEE TTE* 11(1):337 (đã đọc toàn văn) → THẤP
- Hexacopter, PEMFC Zonetron 1,26 kW hở catốt 24 cell, pin 6S. Trọng tâm là cấu trúc DC/DC chuyển được buck/boost/nối thẳng và chọn cỡ; EMS dựa luật chỉ có trong Fig. 11b.
- Mô hình suy giảm FC (Eq. 12–14, dẫn Chen 2015 và Quan 2021): 63,2 µV/kW·h (không có ở Chen), 13,79 µV/lần khởi-dừng (đúng), 0,0441 µV/ΔkW (không phải 0,4185 µV/chu kỳ của Chen). EoL 0,066 V/cell. Eq. 12 không có công suất dù đơn vị theo kW·h; chia điện áp cell cho N_cell là sai thứ nguyên.
- "4,86%" tính từ các phương trình trên cho một profile 40 phút; phần kết luận gọi là "tuổi thọ tăng", phần thân gọi là "tốc độ suy giảm chậm hơn". Thử nghiệm trên bàn + Simulink, không bay, không HIL.
- Không có lão hoá pin, không có nhiệt, không tích luỹ qua nhiều chuyến. Một số lỗi số học (177,6 Wh ≠ 626,9 kJ; dung lượng pin ghi "W").

## [18] Cheng et al. 2021, *IJES* 16:210919 (đã đọc toàn văn) → LOẠI
- UAV cánh cố định, profile tải lấy từ Zhang 2018; PEMFC 1 kW (mô hình Jia 2009), pin mạch PNGV. So sánh mờ, PMP, PMP cải tiến, DP: H₂ 5,79 / 5,46 / 5,48 / 5,72 g.
- Không có mô hình lão hoá; "độ bền" là phạt L2 = β1·P_fc + β2·ΔP_fc² (β = 0,0003; 0,0005). Chỉ mô phỏng 1 chuyến.
- Lỗi: DP kém hơn PMP (do khác hàm chi phí); Eq. 34 dùng max thay min; hằng số Nernst 1,299 (đúng là 1,229); kết luận nói 3 EMS nhưng so 4.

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
  - Áp cho AR = 12,25: Eq. 39a cho 0,75–0,77; Eq. 39b cho 0,56–0,67 khi C_D0 = 0,03–0,05; Eq. 32 cho 0,70.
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
- **Da20:** cánh quạt 16×8: η_max ≈ 0,81 tại J = 0,53; 13×6,5: 0,74.
- **R16:**
  - FM = T^1,5/(√(2ρA)·P_mech).
  - Fig. 42: FM tới 0,72.
  - η motor+ESC: 72–78% (Fig. 35, 40).
  - Lực cản xuống do tay đỡ: 5–15%.
- **MP24:** η motor+ESC ổn định ở 0,87–0,89 tại vòng quay cao (§3.6). Preprint, chưa bình duyệt.
- **RN22:** η_ESC = I_AC/K_ηI + ω/K_ηω + K_η0 (Table 1).
- **Da18** Table 2: autopilot + DAQ 5 W; TX1 10 W; camera 0,73 W; FLIR 3,3 W.

## Pin

### Mô hình nhiệt pin (đợt đọc 13/12/2026)
- **[Tat] Grepow / Tattu:** 3420 g, 218 × 121 × 63 mm, 10C, ≥ 150 chu kỳ, khoảng 240 Wh/kg; dòng HV sạc tới 4,35 V/cell. Không có điện trở trong, giới hạn nhiệt độ, đường V_OC. Các trang gensace, rcdrone, genstattu không mở được (429/403/404).
- **[St22] Steinhardt 2022 (§2–2.4):** c_p toàn cell 795–1720 J/(kg·K) trên mọi dạng cell; trung vị pouch 1168 (12 phép đo), trụ 912, lăng trụ 1041; LCO pouch 1091 ± 45 (Table 6, No. 41). c_p tăng khoảng 0,2%/K; SOC làm đổi −4 đến +7%.
- **[Al18] Allafi 2018:** cell lăng trụ LFP 10 Ah trong buồng nhiệt. h = 8,09 W/(m²·K) khi mô hình hoá bức xạ riêng (ε = 0,70), 13,0 nếu gộp bức xạ vào h (§7.1). Có quạt: h ≈ 48, đỉnh 52 (§7.2, Fig. 7D). Mô hình một khối được kiểm chứng bằng đo đạc.
- **[Sp23] Spitthoff 2023:** cell pouch LCO Melasta 6,55 Ah. dU/dT ≈ −1,0 đến +0,3 mV/K theo SOC (Fig. 4). Ở đầu đời, nhiệt thuận nghịch (khoảng 2 kJ mỗi lần xả) lớn hơn nhiệt không thuận nghịch ở 1C; ở 2C chỉ khi 15–45 °C (Fig. 5). h buồng thông gió 18 (bài ghi nhầm đơn vị W/mK).
- **[Bx20] Bills 2020 (arXiv v2, bản HTML):** Eq. 5 dT/dt = [I²R + I·(∂U/∂T)/(nF) − hA(T − T_amb)]/(m·c_p). Số hạng entropy in ra thiếu thừa số T và chia nF không đúng thứ nguyên; dạng chuẩn là I·T·∂U/∂T. hA gộp thành một tham số, fit bằng simulated annealing; sai số nhiệt độ lớn nhất < 8 °C (Table 1). Phụ lục có giá trị tham số chưa đọc. Lão hoá: SEI + mạ lithium + mất vật liệu hoạt động + tăng R tuyến tính theo |I| (Eq. 8a–d), cộng mạng nơ-ron hiệu chỉnh.
- **[TAR24] Shcherban & Eremenko 2024:** kiểm định thống kê mô hình xả (ISO 5725). Pack LiPo 3S trong buồng 25 °C, bề mặt 22,6 → 36,7 °C trong 5 phút rồi giảm còn 34,7 °C ở phút 8 (Table 3, 9). Không có dòng điện, dung lượng, tham số nhiệt.
- **[Bi23] (đọc lại):** cell VTC6 18650, 22 cell, 21.392 chu kỳ; dừng khi < 2,5 V hoặc > 70 °C; nghỉ đến < 27 °C sau xả. Nhiệt độ chỉ có trong Fig. 7 và bộ dữ liệu (CC BY 4.0, doi:10.1184/R1/14226830). Có thể dùng bộ dữ liệu để **kiểm chứng định tính** mô hình nhiệt + lão hoá trên profile kiểu VTOL.

- **[Tr14] Troxler 2014 (bài 19):** cell LiPo pouch Kokam 4,8 Ah (còn 4,63 Ah, 2 năm tuổi), EIS 0,1 Hz–10 kHz, mạch L–R_s–(R_SEI‖C)–(R_ct‖CPE). R_s và R_ct đều giảm theo Arrhenius; R_ct ở −13 °C gấp khoảng 90 lần R_s và giảm 250 lần từ −13 đến 55 °C. Eq. 1: E_a(R_ct) = 65,47 kJ/mol, T_ref 298,15 K, R² = 0,999 (50% SOC). Fig. 9 (đọc hình): R_ct ≈ 250 / 6 / 1 mΩ ở −13 / 25 / 55 °C; R_s ≈ 2,83 / 1,60 / 1,33 mΩ. dU/dT tuyến tính theo T, từ khoảng −0,5 đến +0,1 mV/K theo OCV (Fig. 11), cùng chiều với [Sp23]. Gradient nhiệt làm cell hành xử như cell nóng hơn T trung bình. Hạn chế: chỉ đo không tải, một SOC cho E_a.
- **[Ma99] Maleki 1999 (bài 20):** cell Sony 18650 LCO/cacbon cứng 1,35 Ah. c_p toàn cell đo đoạn nhiệt 1,04 ± 0,03 J/(g·K) ở 3,75 V, 0,96 ± 0,02 ở 2,75 V (Table III), không đo theo nhiệt độ. Phương pháp làm nguội cho 0,80 (thấp khoảng 20%; số tham chiếu thép "4,65" in sai, phải là 0,46). k (flash xenon, k = α·ρ·c_p): chồng điện cực có điện phân 3,4 W/(m·K) xuyên lớp, khoảng 20–28 dọc lớp (Table IV; một số số trong bản trích bị dính thêm chữ số "1"). h = 13,45 là của hộp xốp nhiệt lượng kế, không dùng cho pack. Không có số liệu nhiệt phản ứng.

### Lão hoá pin trên UAV
- **R26 Robin 2026:** GEE + rừng ngẫu nhiên trên dữ liệu [Bi23]. Dung lượng giảm 2,468 điểm % mỗi 100 chu kỳ nhiệm vụ, cong mạnh. 20/21 cell bị giới hạn bởi điện trở trước dung lượng. Eq. 22 (DoD, C-rate sạc, Arrhenius) **không công bố hệ số**. Phần lớn bài là lập lịch đội pin, không phải mô hình vật lý.

- **CA15:**
  - Cell 15 Ah NMC-LMO/graphite; nhiệt độ 30 và 45 °C dùng để fit, số liệu 10 °C bị loại; SOC_min 25–45%; sạc tới 5C.
  - Eq. 10–12: z = 0,48, E_a = 22406 J/mol; a_C như trong mo_hinh. Eq. 8 (chỉ fit theo Ratio) dùng 145 thay cho 137.
  - Eq. 20–23: E_a,R = 51800 J/mol; tăng điện trở tuyến tính theo Ah.
  - Tốc độ sạc không có ý nghĩa thống kê với dung lượng (§3.1).
- **CR06:**
  - Cell PL-383562, 850 mAh.
  - Eq. 2–7 cho v_OC, R_series, R_TS, C_TS, R_TL, C_TL; sai số ≤ 21 mV.
  - Tham số gần như không đổi trong khoảng SOC 20–100%.
- **DN23:** pack 4S 10 Ah: R = 20,48 / 21,24 / 20,46 / 20,51 mΩ, trung bình 20,68 mΩ (Table 2).
- **Sa25:** pack 6S 16 Ah. R_i dao động ≤ 9%. Khuyến nghị "Model 2.1": OCV(SOC) + R hằng số. Bài không cho số.
- **Ho24:** pack 6S2P: R_s = 0,015 Ω (Table 6); R0 = 1,727·10⁻² Ω (Table 8); q_max = 1,5644·10⁵ C ≈ 43 Ah. Table 5 có lỗi nhãn.
- **Ku18:** ngưỡng hạ cánh SOC 30%; khi lão hoá chỉ cập nhật q_max và R_s.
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
- **De24:**
  - §3.3.1–3.3.5: số liệu Pei 2008 theo %, quy sang µV tại 0,7 V/cell: 13,72 µV/chu kỳ; 8,82 µV/h; 0,415 µV/chu kỳ; 10,29 µV/h.
  - Chen 2015 (cùng dữ liệu xe buýt, 10 kW, 100 cell): 13,79 / 8,662 / 0,419 / 10.
  - Fletcher 0,0441 µV/ΔkW: "không giải thích cách tìm ra".
  - Table 3.1: tốc độ khuyến nghị; tải không đổi 1–6 µV/h.
  - §3.4: Pei/Chen tách từng chế độ bằng cách bù trừ các chế độ khác, nên độ chính xác chưa rõ.
- **Wa19:**
  - Eq. 7: T_f = ΔP/[k_p(P1n1 + P2n2 + P3t1 + P4t2)], ΔP = 10%, k_p = 1,72.
  - Chia P1 cho 120 kW, vì chu kỳ của Pei lên tới 60 kW rồi về. Mâu thuẫn với định mức 10 kW mà De24 ghi.
  - Start-stop có purge: 0,000234 %/chu kỳ ≈ 0,16 µV.
  - Công suất cao: V < 0,7 V.
- **Hu20** Table II: 10 µV/h (P ≥ 80%); 8,662 µV/h (P < 20%); 0,04185 µV/kW. Eq. 19: Σ|ΔP|/(1000·n_fcs).
- **Sh25** Table III: chuyển tải 1,79 µV/kW (không ghi nguồn); ngưỡng 0,2 / 0,8 (Eq. 13–16); EoL 10%.
- **Al17** §2: Chen: 8,662 / 10 / 0,4185 / 13,79.
- **Do24:**
  - Eq. 25: Larminie–Dicks.
  - Table 3: Aerostack 300 W: E0 30,48, A 0,4947, Ri 0,5002, m 1,972·10⁻⁴, n 0,5002.
  - Table 2: Amphlett cho H-500/1000/2000.
  - Eq. 3: P_net.
  - §2: H-12 tốn tới 5 W ký sinh; purge 30 s (H-100) và 10 s (H-1000).
  - §2.6 tóm tắt At17. Eq. 10 (ISA) sai đơn vị.
- **DBF26:**
  - 1 kW, 50 cell.
  - Eq. 1–9: Nernst + Tafel với I0 ∝ p_O2.
  - Eq. 16: P_fan(n)·ρ/ρ_SL; ước tính khoảng 7 W ở 2330 vòng/phút, 33 W ở 6000 vòng/phút.
  - Table 6: purge làm tăng 5,6% H₂.
  - §6: ảnh hưởng độ cao **chưa kiểm chứng thực nghiệm**.
- **Om21** §2.2: H-500XP: P_aux 36,5 W ở 296 K đến 52 W ở 338 K.
- **SG14:** H-100: khoảng 280 h với khoảng 60 lần start/stop không kiểm soát thì hết tuổi thọ; ăn mòn carbon cathode ở các cell đầu.
- **At17:**
  - Một cell 10,9 cm².
  - Fig. 4: 2,73 W ở 5 °C, 1,30 W ở 55 °C.
  - Fig. 6: RH 22 → 90% làm P_max tăng 1,79 → 2,26 W.
  - Fig. 8: vận tốc gió 0 → 15,4 m/s làm P_max tăng 1,35 → 1,98 W.
  - Fig. 10: lên 3239 m giảm 17%.
  - Fig. 12: nhân trục dòng với p₀/p thì các đường gần như trùng nhau.

## Môi trường
- **US76** Part 1:
  - Hằng số (Table 2): g₀ = 9,80665; p₀ = 101325 Pa; T₀ = 288,15 K; r₀ = 6356766 m; R* = 8,31432·10³; M₀ = 28,9644. Table 2 in 10⁻³ cho R*, là lỗi in.
  - Table 4: L = −6,5 K/km.
  - Phương trình: Eq. 18, 23, 33a, 42.
- **MIL** §3.7:
  - Phổ Dryden và von Kármán (§3.7.1).
  - Tầng thấp: §3.7.3, Fig. 9–11. Trên bản scan, đường thẳng ghi nhãn "Lv" thực ra là L_w = h.
  - Gió nền log, z₀ = 0,15 ft (hạ cánh) hoặc 2 ft (§3.7.3.2).
  - Gió giật chỉ tác động qua lực khí động (§3.7.5).
- **Ma18:**
  - Eq. 9: bộ lọc McFarland.
  - ZOH; FOH mất tới 7% phương sai (§V.A).
  - Giữ V/L trong bộ lọc.
  - Quy ước của MIL-HDBK-1797: L_u = 2L_v = 2L_w.
  - §III.D: λ ≥ 60c̄.
  - Eq. 3 in "L_v" trong Φw, là lỗi đánh máy.
- **BM:**
  - Eq. 2.8–2.11: tam giác gió.
  - Eq. 9.8: động học có gió.
  - Eq. 9.29: chất điểm động lực.
  - §4.4: Dryden, Table 4.1.
  - Bản thảo 2025 "chưa soát kỹ", nên khi trích dẫn chính thức phải đối chiếu số mục với sách 2012.

# Đợt đọc 21/12/2026: lão hoá đúng linh kiện, cơ chế lão hoá, giá

Mục tiêu (issue #1): tìm mô hình lão hoá cho **đúng ba linh kiện hiện tại**, đủ ba thứ: toán, nghiên cứu thực nghiệm trên đúng loại, kết quả thực nghiệm. Chỉ ghi bài đã đọc toàn văn. "Kiểm lại: có" nghĩa là số then chốt đã được đối chiếu lại trực tiếp trên bản gốc. "Kiểm lại: chưa" nghĩa là bài đã được đọc toàn văn trong đợt tìm (có tác tử phụ đọc giúp) nhưng chưa tự đối chiếu lại: **chưa đưa số nào của các bài này vào mô hình** cho đến khi kiểm lại.

## Pin: graphite / LiCoO₂ dạng túi (gần nhất với Tattu 6S HV)

Kết luận chung: **không có bài mở nào** cho mô hình có hệ số đầy đủ (mất dung lượng + tăng điện trở, cả chu kỳ lẫn lưu kho) trên đúng cell LCO điện áp cao 4,35 V dạng túi. Dưới đây là những gì gần nhất.

### [We21] Werner, Paarmann, Wetzel 2021, *Batteries* 7(2):28, doi:10.3390/batteries7020028 (CC BY) — kiểm lại: có
- Cell Kokam dạng túi, graphite | LiCoO₂ + NCA, 3,2 Ah, 2,7–4,2 V (§2.1). **Không phải LiHV** (cắt 4,2 V).
- Lưu kho (calendar) ở SoC 20–100% và 40/50/60 °C, tới khoảng 100 tuần.
- Mô hình (Eq. 4, fit "4D"): C(t), R(t) = 1 + α(e^(−βt) − 1) + γt; hệ số phụ thuộc SoC (đa thức) và nhiệt độ (Arrhenius). Hệ số ở Table 3 (dung lượng C/20) và Table 4 (R_ohm, R_pol).
- E_a (Table 6): dung lượng 36,04 / 39,40 kJ/mol; R_ohm 48,68 / 62,46; R_pol 34,78 / 57,61 (phần mũ / phần tuyến tính).
- Kết quả: ở 100% SoC lão hoá tăng mạnh; giữ CV ở 100% SoC và 60 °C làm cell "total collapse" trong 6 tuần (§3).
- Table 5 có cả hệ số khi fit lại mô hình Schmalstieg trên cùng cell, nên dùng được để so hai dạng mô hình.
- Hạn chế: chỉ thử 40–60 °C (UAV ở kho thường 15–30 °C, phải ngoại suy); chưa rõ đơn vị t trong Eq. 4 (Table 8 dùng tuần); cần tái lập Fig. 4 trước khi dùng.

### [JR20] Juarez-Robles et al. 2020, *J. Electrochem. Soc.* 167:090547, doi:10.1149/1945-7111/ab9569 (open access) — kiểm lại: có
- Cell graphite/LCO dạng túi 5 Ah thương mại, chu kỳ 1C/1C ở nhiệt độ phòng, đổi điện áp cắt trên 4,2–4,8 V.
- Table (số chu kỳ đến khi dung lượng còn khoảng 3,9–4,0 Ah): 4,2 V → 290 chu kỳ (mất 21,7% so với ban đầu); 4,3 V → 209 (27,2%); 4,4 V → 198 (32,0%); 4,5 V → 134 (39,9%); 4,6–4,8 V → 12–29.
- Điện trở ở 4,2 V tăng 28,7 → 35,8 mΩ (+24,7%) sau 285 chu kỳ.
- Hạn chế: cell định mức 4,2 V bị sạc quá, không phải cell thiết kế cho 4,35 V; không có mô hình.

### [Di19] Diao, Saxena, Han, Pecht 2019, *Energies* 12(15):2910, doi:10.3390/en12152910 (CC BY) — kiểm lại: có
- Cell graphite/LiCoO₂ dạng túi 3,36 Ah, **3,0–4,4 V** (cell thiết kế cho điện áp cao, gần LiHV nhất trong các nguồn mở), xả 0,7C, 10/25/45/60 °C (bộ dữ liệu mở CALCE, 192 cell).
- Table 1, điểm gãy (knee): 10 °C chu kỳ 1134; 25 °C 974; 45 °C 595; 60 °C 56. "The knee points at both 45 and 60 °C occurred before the discharge capacity reached 80%".
- Không có hệ số mô hình; mô hình có hệ số nằm trong Diao, Saxena, Pecht 2019, *J. Power Sources* 435:226830 (trả phí, xem danh sách cần tải).

### [Ne18] Nelson, Harlow, Dahn 2018, *J. Electrochem. Soc.* 165:A456, doi:10.1149/2.0041803jes (CC BY) — kiểm lại: chưa
- Cell LCO thương mại định mức 4,2 / 4,35 / 4,4 V; 40 °C, giữ 24 h ở đỉnh sạc mỗi chu kỳ: cell 4,35 và 4,4 V mất dung lượng nặng và hỏng điện cực dương. Chỉ định tính.
- Ý nghĩa cho UAV: giữ pack LiHV đầy lâu (chờ cất cánh, lưu kho đầy) là bất lợi.

### Ghi nhận khác (đọc toàn văn, dùng hạn chế; kiểm lại: chưa, trừ khi ghi khác)
- **Werner et al. 2020, *Batteries* 6(1):12–13** (cùng cell Kokam, chu kỳ 3C/3C, 100% DoD, 0–50 °C, khoảng 4400 chu kỳ tương đương). Nhiệt độ tối ưu 24,6–35,1 °C tuỳ đại lượng (Part II). **Chưa dùng**: đơn vị của Eq. 4–5 không rõ, thay số ra mức lão hoá mỗi chu kỳ cao vô lý; cần đối chiếu Fig. 7.
- **Liu et al. 2024, *RSC Adv.* 14:4274** (cell LCO 63 mAh, nhiều khả năng dạng nút; lưu kho 45 °C): mất dung lượng lớn nhất ở 75% SOC, trở tăng nhiều nhất ở 100%. Chỉ là bằng chứng phụ.
- **Birkl et al. 2017, *J. Power Sources* 341:373**: cell Kokam LCO+NCO dạng túi (bộ dữ liệu Oxford, 4,2 V); định nghĩa các chế độ lão hoá LLI, LAM_NE, LAM_PE.
- **Barcellona 2015** (LiPo 10 Ah): số liệu không tự nhất quán → không dùng.
- Không tìm được nghiên cứu có kiểm soát nào về điện áp lưu kho của LiPo RC/UAV; khuyến nghị 3,7–3,85 V/cell chỉ có trên blog người bán.

### Thông tin của hãng về pack Tattu 32 Ah HV
- grepow.com (công ty mẹ Tattu), trang sản phẩm 6S 32 Ah 22,8 V 10C HV: "At least 150 times cycle life" (kiểm lại 21/12/2026). tattuworld.com theo kết quả tra ghi ">500 Cycles" (không mở lại được do trang chặn). Cả hai không ghi điều kiện thử → để siêu tham số 150–500 chu kỳ.

## Fuel cell: stack hở catốt nhỏ (gần nhất với 3 × 300 W)

Kết luận chung: **chưa có bài nào đọc được toàn văn cho tốc độ suy giảm (µV/h, µV/chu kỳ) của stack hở catốt nhỏ.** Hệ số Pei/Chen (stack 10 kW làm mát nước) vẫn chưa có bản thay thế. Hai nguồn nhiều khả năng có số thật là Vichard 2020 và Yoo 2022 (xem danh sách cần tải, bài 21 và 23).

### Becker et al. 2024, *Appl. Energy* 363:123048, doi:10.1016/j.apenergy.2024.123048 (CC BY) — kiểm lại: có
- Stack Intelligent Energy AC64 hở catốt, 2 kW, 72 cell; purge mỗi 30 s, có tuần hoàn H₂ anode. Stack đã qua sử dụng, **không ghi số giờ trước đó**.
- Làm thiếu O₂ khoảng 100 s (tắt quạt): điện áp ở 35 A tăng lên 47,79 V, sau 10 phút còn 43,56 V. Giá trị trước khi làm **không nhất quán trong bài**: tóm tắt ghi 41,37 V, phần kết quả ghi 41,85 V (và 41,37 V là số đo ở 30 A). Tức là **một phần suy giảm hồi phục được** (oxit Pt, màng khô).
- Không có mô hình tốc độ suy giảm.

### Trogadas et al. 2020, *Sustainable Energy Fuels*, doi:10.1039/D0SE00943A (open access) — kiểm lại: có
- Một cell 10 cm² **cathode kín** (không phải hở catốt), giữ OCV ở 35 °C, 100% RH, 144 h, có và không có xung ngắn mạch kiểu Horizon (100 ms mỗi 10 s).
- Kết luận: ngắn mạch làm mất ECSA 46% (so với 18%), suy giảm điện áp **93 so với 17 µV/h** (bản trích văn bản mất ký hiệu µ; bài so với mục tiêu ô tô 10 µV/h nên đơn vị là µV/h). Mật độ dòng ở 0,6 V giảm 42% so với 29%.
- Ý nghĩa: chế độ ngắn mạch định kỳ mà stack Horizon dùng để tăng công suất **làm già nhanh hơn**; mô hình hiện chưa tính.

### Do, Vi, Doan 2026, *IJRED* 15(4):693, doi:10.61435/ijred.2026.62153 (open access) — kiểm lại: có
- Stack Horizon 100 W, 20 cell, anode kín, purge 0,1 s. Khoảng purge tốt nhất 540 / 360 / 280 / 60 s ở 1 / 3 / 5 / 8 A. Chỉ là sụt áp hồi phục được giữa hai lần purge, không có lão hoá dài hạn.

### Knights et al. (Ballard) 2011, *ECS Trans.* 41(1), OSTI 1084386 — kiểm lại: có (chỉ phần chữ, không đọc được số trên hình)
- Stack làm mát bằng không khí 27 cell, khoảng 7000 h trong hai thử nghiệm hệ thống: thêm thời gian chạy không tải/OCV thì bớt số lần khởi động và giảm tốc độ sụt áp, nhưng màng bắt đầu rò quanh 4000 h. Số liệu chỉ có trên hình.

### Ý nghĩa chung cho chiến lược vận hành (suy ra từ các bài trên, chưa định lượng)
- Tránh chạy không tải ở OCV hoặc dòng rất thấp; nhưng giữ máy chạy lại đánh đổi với số lần bật/tắt (ăn mòn carbon).
- Với 3 stack, tắt bớt một stack khi tải thấp là một lựa chọn có trong tài liệu ([Becker 2024]).
- Mô hình lão hoá nên tách phần **hồi phục được** (vài %, hồi trong vài phút) khỏi phần **không hồi phục**.
- Điện áp trung bình stack che mất hỏng cục bộ: [Ab15] (tăng 220 mV cục bộ chỉ thấy 30 mV ở điện áp cell) và [SG14] (chỉ cell đầu stack hỏng). Tiêu chí hết tuổi thọ theo điện áp trung bình có thể đến muộn hơn thực tế.

## Siêu tụ (Maxwell BC, 2,7 V)

### Datasheet Maxwell BC Series, doc. 1017105.4 (bản Mouser) — kiểm lại: có
- BCAP0310 P270 T10: 2,70 V; 310 F (tối thiểu ban đầu); ESR DC tối đa 2,2 mΩ; dòng rò 0,45 mA sau 72 h; 25 A_RMS ở ΔT = 15 °C; dòng tối đa tuyệt đối 250 A; 60 g; R_ca 10,9 °C/W; C_th 60 J/°C.
- Tuổi thọ: 1500 h ở 2,7 V và 65 °C; dự báo 10 năm ở 25 °C; 500.000 chu kỳ ở 25 °C. Hết tuổi thọ: −20% điện dung hoặc +100% ESR.
- Mã BCAP0310 P270 T10 nhiều khả năng **đã ngừng sản xuất** (không còn trên DigiKey/findchips); mã tương đương đang bán: BCAP0350 P270 S18.

### [Kv15] Kovaltchouk, Multon, Ben Ahmed, Aubry, Venet 2015, *IEEE Trans. Ind. Appl.* 51(3):2405, doi:10.1109/TIA.2014.2369817 (HAL hal-01160366) — kiểm lại: có
- Luật Eyring cho lưu kho/thả nổi: tuổi thọ giảm một nửa khi +θ₀ hoặc +V₀. Fit trên 23 thử nghiệm (Table II): **θ₀ = 7,7 K, V₀ = 89 mV, T_ref = 1470 h**.
- Table I so các bộ số: RWTH 10 K / 100 mV / 1500 h; PSI 10 K / 95 mV / 1450 h; Ampère 8,6 K / 87 mV / 1500 h; dòng Maxwell để trống θ₀, V₀.
- Eq. 4–5: C = C₀(0,95 − 0,15·SoA); ESR⁻¹ = ESR₀⁻¹(1 − 0,3·SoA); fit trên 4 thí nghiệm.
- Cell thử: Maxwell 350 F, 2600 F, 3000 F. **Sửa nguồn trong `sieu_tu_edlc.md` (PR #2):** 10 K / 100 mV là của RWTH chứ không phải Maxwell; Eq. 4–5 là của Kovaltchouk 2015 chứ không phải "Venet 2015".

### [Kr14] Kreczanik, Venet, Hijazi, Clerc 2014, *IEEE Trans. Ind. Electron.* 61(9):4895, doi:10.1109/TIE.2013.2293695 (HAL hal-00947824) — kiểm lại: một phần
- Luật động có dòng hiệu dụng: τ = τ₀·exp(−θ/θ₀′ − v/v₀′ − I_rms/I₀′), θ₀′ = 10/ln2, v₀′ = 0,2/ln2, I₀′ = 30/ln2 (Eq. 8, 20).
- Fit trên cell 2,7 V **3000 F** (R₀ = 0,27 mΩ), không phải BCAP0310. Độ chính xác vừa phải (Table IV: một pack dự báo 33,1 ngày, thực tế 8,2 ngày).

### Alcicek 2014, luận án TS, UTBM (tel-01417591) — đọc toàn văn, kiểm lại: có (phần chu kỳ)
- Dữ liệu lão hoá duy nhất tìm được trên cell Maxwell **310 F**, nhưng là thế hệ 2,5 V: thả nổi 65/70 °C ở 2,5/2,3/1,9 V; chu kỳ 62 A, 2,5 ↔ 1,25 V, khoảng 70 °C: sau 358.486 chu kỳ điện dung −14%, ESR ở 10 mHz +56% theo bảng (phần chữ ghi "khoảng 58%", là số của lần đo trước đó, 330.623 chu kỳ).

### Lưu ý thiết kế
- 10 cell nối tiếp trên bus 6S (25,2 V) → 2,52 V/cell, thấp hơn định mức 0,18 V. Theo V₀ = 89 mV ([Kv15]) tuổi thọ gấp khoảng 4 lần; theo 0,2 V/lần gấp đôi ([Kr14]) chỉ khoảng 1,9 lần → để V₀ là siêu tham số 89–200 mV.
- Không tìm được nghiên cứu lão hoá siêu tụ dưới rung động hay áp suất thấp. Hướng dẫn của Maxwell chỉ cảnh báo tab hàn có thể gãy do rung vuông góc trục tab.

## Cơ chế lão hoá (bài tổng quan đã đọc toàn văn)

### PEMFC
- **[Ab15] Abbou et al. 2015, *J. Electrochem. Soc.* 162:F1212, doi:10.1149/2.0511510jes** (CC BY; kiểm lại: có). Anode kín (dead-ended): N₂ và nước dồn về cuối anode → điện thế cathode cục bộ vượt **1,2 V** → mất tới khoảng 98% ECSA cục bộ. Mất ECSA gần tuyến tính theo thời gian ở trên 1,2 V. Điện thế cục bộ tăng 220 mV mà điện áp cell chỉ giảm 30 mV, nên **khó thấy từ điện áp stack**.
- **[Mt13] Matsuura, Chen, Siegel, Stefanopoulou 2013, *IJHE* 38:11346, doi:10.1016/j.ijhydene.2013.06.096** (kiểm lại: có). Anode kín có purge: 60 °C, RH cathode 100% chạy đủ 1000 h (hỏng do ăn mòn carbon gần cửa ra); RH 50% → thủng màng ở cửa vào; 80 °C chỉ khoảng 400 h. Dấu hiệu sắp hỏng: OCV ≤ 0,9 V/cell, chu kỳ purge rút ngắn 37 → 6 phút.
- **[SG14] Strahl et al. 2014** (đã có): Horizon H-100, khoảng 280 h và 60 lần bật/tắt không purge N₂, sau đó khoảng 20 h ở trạm trình diễn thì không đạt 60 W nữa; cell 1–2 sát tấm đầu hỏng (ăn mòn carbon cathode).
- **Macauley et al. 2018, *J. Electrochem. Soc.* 165:F3148** (CC BY; kiểm lại: có): ăn mòn carbon gây nén lớp xúc tác, tổn thất truyền chất tới 360 mV so với ≤ 40 mV do hạt Pt lớn lên.
- **Borup et al. 2020, *Curr. Opin. Electrochem.* 21:192** (OSTI 1659105; kiểm lại: có): hoà tan Pt tăng theo hàm mũ trên khoảng 0,85 V; giới hạn điện áp khi chạy không tải (Toyota Mirai) tránh được phần lớn suy giảm xúc tác.
- **Becker et al. 2024** (xem mục fuel cell ở trên): một phần suy giảm **hồi phục được** (oxit Pt, màng khô); khuyến nghị dòng tối thiểu khi tải thấp, tránh OCV; với nhiều stack, tắt bớt stack khi tải thấp để các stack còn lại ở trên dòng tối thiểu. Liên quan trực tiếp đến cấu hình 3 × 300 W.

### Pin
- **Edge et al. 2021, *PCCP* 23:8200, doi:10.1039/D1CP00359C** (CC BY; kiểm lại: có, trừ Table 3): khung cơ chế → chế độ (LLI, LAM, trở) → triệu chứng. SEI tăng theo khoảng √t; mạ lithium khi lạnh, sạc nhanh, SoC cao; LCO chỉ bền đến Li₀,₅CoO₂, mất lithium đẩy điện cực dương lên điện thế cao hơn cuối sạc. Table 3 nối cơ chế với tác nhân nhiệt độ / điện áp / dòng.

### Siêu tụ
- **Pameté et al. 2023, "The Many Deaths of Supercapacitors", *Adv. Energy Mater.* 13:2301008** (CC BY, đọc §2–3.2; kiểm lại: có): dung môi acetonitrile sinh khí từ khoảng 3,25 V. Đã bỏ câu "giữ ở điện áp làm già nhanh hơn nhiều so với chu kỳ" vì không tìm lại được trong bản trích văn bản.

# Đợt đọc 22/12/2026: dữ liệu đo thật cho lão hoá

### [Di18] Diao, Xing, Saxena, Pecht 2018, *Appl. Sci.* 8:1786 (open access) — đọc toàn văn
- Thử cell LCO/graphite dạng túi 3,36 Ah, 3,0–4,4 V ở 10, 25, 45, 60 °C (8 cell mỗi mức, xả 1C, cắt sạc C/5).
- Logarit của mức mất dung lượng không tuyến tính theo 1/T; năng lượng kích hoạt đổi theo số chu kỳ. Các tác giả khuyên không giả định trước mô hình Arrhenius, và chỉ dùng trong khoảng nhiệt độ đã thử.
- Hệ quả: mo_hinh §6.3 nội suy hệ số chu kỳ theo từng nhiệt độ.

### [HNEI10] HEET-10 Final Technical Report — đọc toàn văn mục thử dài hạn stack UAV (tr. 31–41)
- Hai stack 36 cell của UAV Ion Tiger (NRL), anode kín có purge, khí catốt làm ẩm khoảng 75%, **làm mát bằng nước** 55 °C: khác stack hở catốt của mình.
- Bám tải (dữ liệu bay 24 h lặp lại, 0,05–593 W, trung bình 311 W): 307 h. Chạy đều 370–375 W: 300 h.
- Đường phân cực đầu và cuối trùng nhau trong sai số ở cả hai. Trở kháng ở dòng thấp tăng ở stack bám tải (xúc tác suy giảm), stack chạy đều ít hơn hẳn. Stack bám tải có cell 1 yếu, điện áp dưới 0,3 V quanh giờ 290–310.
- Báo cáo không cho tốc độ suy giảm bằng số.

### [HNEI08] HEET-08 — đọc mục 1.1.3.2 (xung ngắn mạch, tới Table 1.1.4)
- Ngắn mạch 120 ms. Lặp mỗi 10 s giảm 5,4% H₂ so với lúc đầu thử (6,6% so với lúc cuối); mỗi 100 s trở lên gần như không lợi (dưới 1,5%).
- Trái chiều với [Tg20] về lão hoá: [Tg20] thấy ngắn mạch làm già nhanh hơn. Báo cáo này chỉ thử vài giờ nên không kết luận được về lão hoá.

### [HNEI09] HEET-09 — đọc mục 1.1.2 (hệ lai một phần), phần mô tả và cân bằng năng lượng
- Hệ lai một phần (pin chỉ gánh đỉnh, FC gánh phần còn lại) bay lâu hơn khoảng 10% so với không lai và 30% so với lai hoàn toàn (FC chạy đều), ngoại suy từ thử 20 phút.
- Stack không lai đã suy giảm sau hơn 150 h nên không đáp ứng nổi công suất đỉnh; hệ lai một phần vẫn hoàn thành nhiệm vụ. **Đây là bằng chứng thực nghiệm trên UAV cho câu hỏi chính của đề tài:** khi FC già, để pin gánh đỉnh thì vẫn bay được.

### [Hahn] Hahn, Barbieri, Sauter, Kötz (PSI) — đọc toàn văn (1 trang)
- Đo dòng rò của BCAP0350 ở 2,5–3,0 V, −40 đến 60 °C: tăng 1,7–2,4 lần mỗi 10 °C, 1,5–2 lần mỗi 0,1 V.
- Ước lượng tuổi thọ trên 100 năm ở 2,5 V / 25 °C và khoảng 10 năm ở 2,5 V / 65 °C: lạc quan hơn nhiều so với [Kv15] (vì suy từ dòng rò, không chạy tới lúc hỏng). Vì vậy chỉ lấy hệ số tăng tốc, không lấy tuổi thọ.

# Đợt đọc 22/12/2026 (chiều): bài 21, 24–27

Cả năm bài đọc từ đầu đến hết phần kết luận, kèm xem trực tiếp hình cần lấy số.

### 21 [Vi20] Vichard et al. 2020, *Energy Convers. Manag.* 212:112813
- Hệ H2SYS AIRCELL 1 kW, hở catốt, anode kín, tự làm ẩm bằng xung ngắn mạch, 50 A, 62 °C. Chu trình: chạy 4 h ở định mức, nghỉ 2 h. Tổng 5165 h, khoảng 1300 lần bật/tắt.
- Kết quả: 11 µV/cell/h và mất 9% hiệu suất trước giờ 5000; 13 µV/cell/h và khoảng 10% ở cuối. Một lần **ngắt khẩn cấp** gần giờ 5000 gây tụt điện áp rõ và đổi hẳn điện dung lớp kép.
- Table 2 (điện áp hệ, V theo giờ): 20 °C −5,2·10⁻⁴; 30 °C −9,12·10⁻⁴; về 20 °C −0,255·10⁻⁴; khoảng 10 °C +0,73·10⁻⁴; 20 °C −4,9·10⁻⁴; khoảng 10 °C +1,74·10⁻⁴.
- Tác giả giải thích bằng độ ẩm màng: trời nóng thì quạt thổi mạnh, màng khô. Khoảng 5–12 °C là tốt nhất.
- Hạn chế: một hệ; công suất không đổi trong mỗi lần chạy nên không nói được về dao động tải; bài không ghi số cell; phần suy giảm hồi phục và không hồi phục lẫn nhau.

### 24 [Pa21] Pahon et al. 2021, *J. Power Sources* 488:229436
- Hai stack Ballard FCgen-1020ACS, 13 cell, hở catốt. Stack 1 để trong phòng 20 °C, độ ẩm 50% hai năm. Stack 2 chịu chu kỳ −30 đến −2 °C.
- Công suất ở 65 A: stack 1 từ 529 còn 467 W (−12%); stack 2 mất 20%, nhanh nhất trong 4 tháng đầu.
- Một phần mất mát hồi được sau vài lần chạy; số của stack 1 đo sau ba lần chạy phục hồi.
- Hạn chế: mỗi điều kiện một stack; stack 1 chỉ đo đầu và cuối; tác giả thừa nhận chưa tách được ảnh hưởng của nhiệt độ và của số giờ chạy đo.

### 25 [Lu20] Luo et al. 2020, *Int. J. Energy Res.* 44:4784
- Stack làm mát bằng không khí 40 cell, 68,5 cm², định mức 20 A, anode kín. Đã chạy 74,6 h, trên 107 lần bật/tắt, bị quá tải, đổi tải liên tục và thiếu khí.
- Công suất cực đại 674 còn 407 W (−39,6%); điện áp ở 20 A 25,071 còn 20,355 V. Màng thủng, rò H₂ 4,4 L/phút, cell 16 đảo cực, cell 39 gần 0 V.
- Dùng làm ví dụ vận hành sai, **không** dùng làm tốc độ suy giảm bình thường.

### 26 [Yo24] Yoo, Park 2024, *J. Power Sources* 624:235580
- Stack Horizon FCS-C12, 13 cell, 12 W, 7 cm², hở catốt. Mỗi chu kỳ: cấp H₂ 30 s, chạy, tắt 2 phút không purge N₂, đầu ra để hở.
- Chạy dòng không đổi 5 phút (CC): tăng 32% sau 200 lần (hoạt hoá), giảm hơn 40% sau 1800 lần. Đổi tải kiểu drone (LC, 36 lần mỗi chu kỳ): giảm hơn 40% sau 1000 lần.
- Cell đầu và cuối, và nửa MEA phía ra của H₂, hỏng nặng nhất; nguyên nhân là ăn mòn carbon do mặt tiếp xúc H₂/không khí khi bật/tắt, cộng với hạt Pt lớn lên do đổi tải.
- Số µV mỗi lần bật/tắt (82–123 với CC, 96 với LC) là **tự tính** từ Fig. 1 ở khoảng 0,18 A/cm², không phải số trong bài.

### 27 [Ko10] Kötz, Ruch, Cericola 2010, *J. Power Sources* 195:923
- BCAP0350 (đời định mức 2,5 V), giữ điện áp không đổi. Thời gian tới khi mất 20% điện dung (Fig. 9): 2,5 V/70 °C khoảng 2500 h (phần chữ ghi khoảng 1600 h); 2,5 V/85 °C khoảng 400 h; 3,0 V/70 °C khoảng 150 h; 3,3 V/30 °C khoảng 180 h. Điểm 2,5 V/30 °C là tác giả ngoại suy.
- Quy tắc của bài: già nhanh gấp đôi mỗi 0,1 V hoặc mỗi 10 °C. Điện dung luôn chạm ngưỡng trước điện trở. Hỏng cuối cùng là bung van an toàn, không chập mạch.
- Dòng rò **không** phải thước đo tin cậy của lão hoá, nên hệ số suy từ dòng rò của [Hahn] chỉ để tham khảo.
