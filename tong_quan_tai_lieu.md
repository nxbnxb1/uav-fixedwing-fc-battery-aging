# Tổng quan tài liệu: Chiến lược vận hành UAV cánh bằng lai PEMFC + pin khi lão hoá

*Cập nhật 24/12/2026.*

**Nguyên tắc:** Chỉ dùng tài liệu đã đọc toàn văn. Bài open access thì tự đọc. Bài không truy cập được thì nhờ tải về, ở thời điểm cần đến. Bài đọc xong thấy không liên quan thì loại.

Chi tiết từng bài (mô hình, phương trình, tham số, kết quả kèm vị trí trong bài) nằm trong [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md).

**Ai đã đọc (đính chính ngày 24/12/2026).** Tài liệu này từng ghi chung là "đã đọc toàn văn". Rà lại nhật ký làm việc thì thấy có hai loại khác nhau:

- **Người viết chính (Claude) đã tự đọc trọn:** [1]–[37], tức mọi bài trong `papers/`; Q25, M24, M24b, S21, R26, We24, NS12, Ku18, JR20, Wa19, K26, Al18, Sp23, St22, R16, Da18, Da20, Do24, Hu20, Sh25, Om21, DBF26, At17, Ma18, MP25, DN23, Ho24; các bộ dữ liệu, datasheet và những nguồn thêm từ ngày 21/12 trở đi không có tên ở dòng dưới. Hai tiêu chuẩn dài chỉ đọc trọn phần dùng tới: MIL-F-8785C §3.7 kèm hình và bảng của mục đó; US76 phần 1, mục 1.0–1.3.5.
- **Mới chỉ do tác tử phụ đọc trọn rồi ghi lại, người viết chính chưa tự đọc:** L22, P23, Z21, C25, F16, B24, A25, C17, K26b, A24, G16, W25, S25; các bài ở mục B trừ [3], [15] và [17]; ở mục E: Re22, He19, BS11, RN22, CA15, CR06, Sa25, ZZL19, TD09, Sm17, Sx20, TAR24, Bi23, De24, Al17, SG14, BM.

Các bài ở dòng thứ hai chưa đạt đúng nguyên tắc trên, nên **không được trích trong bài báo và không được cấp hệ số cho mô hình** cho tới khi đọc lại. **Từ 24/12/2026 mô hình mặc định không còn dựa vào bài nào trong số đó:** những chỗ trước đây dựa vào chúng đã được đọc lại từ bài gốc hoặc đổi nguồn. Còn hai ngoại lệ, chỉ để tái lập kết quả cũ và số của Q25: [CA15] (mô hình lão hoá pin cũ, [mo_hinh.md](mo_hinh.md) §6.2) và [CR06] (đường điện áp hở mạch cũ, §5.2). Khi đọc lại đã sửa vài chỗ ghi sai, xem §8.11 của [mo_hinh.md](mo_hinh.md).

> Bản trước (dựng từ trích đoạn tìm kiếm) có nhiều sai sót. Bài 18/12/3101 thực ra không phải review. Bài 19/8/1854 không phải safe-DRL. Hai mã arXiv và hai bài PMC mô tả sai nội dung. Bản này đã sửa hết.

---

## A. Đã đọc toàn văn và DÙNG ĐƯỢC

### A1. Liên quan cao

| Mã | Tài liệu | Vì sao dùng |
|---|---|---|
| **G23** [1] | Gao Q., Lei T., Yao W., Zhang X., Zhang X. (2023). A health-aware EMS for fuel cell hybrid electric UAVs based on safe reinforcement learning. *Energy* 283:129092. [doi:10.1016/j.energy.2023.129092](https://doi.org/10.1016/j.energy.2023.129092) | **Sát đề tài nhất.** UAV cánh bằng 40 kg, FCS 8 kW + pin 80 V 20 Ah. Hàm thưởng gồm chi phí H₂, **suy giảm điện áp FC** (dạng Pei/Chen 2015) và **suy giảm dung lượng pin** (dạng Wang 2011). Giải bằng TD3 kèm bộ tối ưu an toàn (QP). So với ECMS: tổng chi phí −14,6%, chi phí suy giảm FC −18,5%. Hạn chế: chi phí lão hoá chỉ tính **trong một chuyến bay ngắn** (huấn luyện 300 s; chuyến kiểm chứng khoảng 460 s, đọc từ trục Fig. 11–13); SOH tích luỹ **không** nằm trong state. Hệ số lão hoá lệch so với Q25, cần kiểm tra lại bài gốc. |
| **Q25** | Quintana J.A., Bordons C., Esteban S., Delgado J. (2025). Hybrid Powerplant Design and Energy Management for UAVs. *Energies* 18(12):3101. [doi:10.3390/en18123101](https://doi.org/10.3390/en18123101) | Sát nhất về nền tảng: UAV VTOL cánh bằng Mugin EV-350, 22 kg, 3×300 W PEMFC + LiPo 6S 32 Ah. Có **cả hai mô hình lão hoá kèm tham số**: FC dạng Pei (start-stop / công suất thấp / chuyển tải / công suất trung bình / công suất cao), pin dạng Arrhenius–Ah-throughput. Phát hiện quan trọng: EMS fuzzy tiết kiệm H₂ nhất nhưng làm **FC suy giảm nhiều nhất** (Fig. 18), tức có đánh đổi giữa kinh tế và lão hoá. EMS **không** dùng SOH làm đầu vào. |
| **M24** | Mus J. et al. (2024). A review of the impact of ambient conditions and degradation in hybrid fuel cell powered UAVs. *J. Power Sources* 624:235571. [doi:10.1016/j.jpowsour.2024.235571](https://doi.org/10.1016/j.jpowsour.2024.235571) | Review tập trung vào **UAV cánh bằng** dùng PEMFC open-cathode. Bảng 5 liệt kê 14 nghiên cứu định cỡ FC/pin cho UAV cánh bằng, **không nghiên cứu nào** đưa lão hoá hay điều kiện môi trường vào thiết kế (một nghiên cứu, Lapeña-Rey 2017, thấy ảnh hưởng của trời nóng khi bay thử). Mục 5 kêu gọi trực tiếp "health-aware EMS". Dùng làm luận cứ cho khoảng trống nghiên cứu. | **Đã đọc**: k_amb, công suất quạt (mo_hinh §5.1) 

### A2. Liên quan trung bình (dùng cho phương pháp hoặc so sánh)

| Mã | Tài liệu | Dùng cho |
|---|---|---|
| **L22** | Lei T. et al. (2022). An Optimal Fuzzy Logic-Based EMS for a FC/Battery Hybrid Power UAV. *Aerospace* 9(2):115. [doi:10.3390/aerospace9020115](https://doi.org/10.3390/aerospace9020115) | UAV cánh bằng thật, có **HIL với stack và pin thật**. Dùng độ lệch chuẩn thành phần cao tần của công suất làm chỉ số stress (proxy lão hoá). Đây là baseline tốt để so sánh. |
| **P23** | Pavot T. et al. (2023). Adaptive frequency control strategy… long-endurance drone using hybrid power sources. IMAV 2023, pp. 142–147 | UAV cánh bằng Stork 25 kg, dùng chu kỳ dòng từ **chuyến bay thực**. Chia tần số thích nghi theo SoC siêu tụ, giảm 31% chỉ số biến thiên dòng FC. Không có mô hình lão hoá. Fig. 7 mâu thuẫn với phần text. |
| **Z21** | Zhang J., Kolmanovsky I., Amini M.R. (2021). Stochastic Drift Counteraction Optimal Control of a FC-Powered Small UAV. *Energies* 14(5):1304. [doi:10.3390/en14051304](https://doi.org/10.3390/en14051304) | Khung tối ưu ngẫu nhiên **cực đại thời gian bay** cho UAV cánh bằng nhỏ. Có thể mở rộng: đưa dung lượng pin và điện áp FC đã suy giảm vào mô hình. Bản đã đọc là manuscript trên NSF PAR. |
| **C25** | Çinar H., Ignatyev D., Zolotas A. (2025). Review energy-aware path planning for small UAVs with hydrogen hybrid propulsion. *Aeronautical J.* 129:1468–1493. [doi:10.1017/aer.2025.11](https://doi.org/10.1017/aer.2025.11) | Luận cứ khoảng trống: chỉ 4 nghiên cứu kết hợp EMS với lập đường bay. Chưa có nghiên cứu nào kết hợp SOH/RUL với lập đường bay cho UAV hydro. |
| **K26** | Kayaoğlu M., Ünal S., Biyik H. (2026). Endurance-Oriented MPC EMS for a PEMFC–Battery Hybrid Quadcopter. *Materials* 19(12):2548. [doi:10.3390/ma19122548](https://doi.org/10.3390/ma19122548) | Phương pháp phân tích độ nhạy của thời gian bay theo suy giảm điện áp FC qua 100 chu kỳ (Sec. 4.6). ⚠️ Là quadcopter, bảng 5 không cân bằng năng lượng, chữ "degradation-aware" chỉ là các số hạng proxy. **Dùng thận trọng.** |
| **F16** | Fletcher T., Thring R., Watkinson M. (2016). An EMS to concurrently optimise fuel consumption & PEMFC lifetime in a hybrid vehicle. *IJHE* 41:21503. [doi:10.1016/j.ijhydene.2016.08.157](https://doi.org/10.1016/j.ijhydene.2016.08.157) | Công thức kinh điển: SDP với hàm chi phí = H₂ + chi phí suy giảm FC (công suất / chuyển tải / start-stop). Tuổi thọ tăng 14%, nhiên liệu tăng 3,5%. Khoảng 92% suy giảm đến từ start/stop. Chuyển sang UAV được. |
| **B24** | Bankati W.R. (2024). Luận án tiến sĩ UQTR / FEMTO-ST: EMS đa stack FC dựa trên dự báo RUL | Một trong số ít EMS có **RUL trong vòng lặp**. Có phương trình lão hoá FC (calendar theo Jouin 2015, cycling theo Dépature 2017) và mô hình lão hoá pin IEEE VTS 2017. Lưu ý: chưa đọc kỹ chương I (tổng quan). |
| **A25** | Abdollahi F. et al. (2025). PHM in PEFCs: Current Trends, Challenges, Future Directions. arXiv:2511.11180 | Luận cứ: phần lớn EMS FC/pin dùng mô hình suy giảm như **ràng buộc cứng**, không điều chỉnh động theo trạng thái (§4.3). Cần EMS xử lý lão hoá phụ thuộc lẫn nhau giữa FC và pin (§5). |
| **M24b** | Montazeri M., Kulkarni C.S., Fink O. (2024). Prescribing Optimal Health-Aware Operation for UAM with DRL. arXiv:2404.08497 (bản tạp chí: *Reliab. Eng. Syst. Saf.* 259:110897, 2025, chưa đọc bản này) | Mẫu tốt cho **lập nhiệm vụ bằng RL có điều kiện theo sức khoẻ**: đưa embedding sức khoẻ vào state, phạt khi chạm EOD, chọn độ cao. Chỉ có pin, multirotor eVTOL. |
| **C17** | Chrétien S. et al. (2017). Post-Prognostics Decision for Optimizing the Commitment of FC Systems. arXiv:1710.08812 | Ý tưởng phân bổ tải theo RUL. Hệ đa stack tĩnh, không có pin. |

### A3. Liên quan thấp (chỉ trích dẫn khi cần một ý cụ thể)

| Mã | Tài liệu | Ý dùng được |
|---|---|---|
| S21 | Sharma P., Atkins E. (2021). Prognostics-Informed Battery Reconfiguration in a Multi-Battery sUAS. arXiv:2103.01883 | Chọn dùng pack nào theo hạng sức khoẻ bằng MDP; hai pack đều yếu thì chuyến bay hỏng. Có trong bảng ở mục D |
| K26b | Kim J. et al. (2026). Motion-Specific Battery Health Assessment for Quadrotors. arXiv:2603.12791 | Dòng quá độ (chứ không chỉ năng lượng tiêu thụ) làm pin lão hoá nhanh hơn, là luận cứ cho việc làm trơn dòng pin |
| A24 | Alcibar J. et al. (2024). Hybrid Probabilistic Battery Health Management for Inspection Drones. arXiv:2405.00055 | Giám sát sức khoẻ pin có ước lượng bất định |
| G16 | Goebel K., Saha B. Prognostics Applied to Electric Propulsion UAV. NASA NTRS 20160009528 | Dự báo EOD trực tuyến bằng particle filter trên UAV cánh bằng Edge 540T |
| B19 [2] | Boukoberine M.N., Zhou Z., Benbouzid M. (2019). A critical review on unmanned aerial vehicles power supply and energy management: Solutions, strategies, and prospects. *Applied Energy* 255:113823. doi:10.1016/j.apenergy.2019.113823 | Nền tảng về kiến trúc FC/pin cho UAV. Gần như không nói gì về lão hoá, tức "tuổi thọ là mục tiêu được nêu nhưng chưa được giải quyết" |
| R26 | Robin L.G., Remmi S.K., Mariprasath T., Zewdu M.Z. (2026). Dual-health protocol modelling of Li-ion battery degradation for UAVs. *Sci. Rep.* 16:40095. doi:10.1038/s41598-026-70252-8 | Phân tích thống kê trên bộ dữ liệu [Bi23]: 20/21 cell bị giới hạn bởi **tăng điện trở** (mất khả năng cấp công suất) trước khi chạm ngưỡng dung lượng. Luận cứ cho việc mô hình lão hoá pin phải có tăng điện trở (đã có trong [CA15]). Eq. 22 không công bố hệ số nên không dùng làm mô hình |
| W25 | Wu S., Lv M., Ning Z., Guo S., Chen Y. (2025). Advancements in EMS for hydrogen FC hybrid UAVs. *Aerospace* 12(12):1097. doi:10.3390/aerospace12121097 | Bài tổng quan. Kết luận "health-unaware" của các EMS UAV ủng hộ khoảng trống D1. Không có mô hình lão hoá cụ thể; một số con số (rủi ro tăng 20–30%, ngưỡng 60 °C) không có nguồn. Đọc gốc bài 16 (Yan 2025, multirotor 6 cánh) cho thấy [W25] mô tả sai: thử trên bàn với tải DC lập trình chứ không HIL, 4,86% là số tính chứ không đo, và lợi ích đến từ đổi cấu trúc DC/DC và cỡ pin/bình H₂ chứ không từ tối ưu EMS (bài 16 dùng cùng một EMS cho hai trường hợp) |
| Ya25 (bài 16) | Yan Y. et al. (2025). *IEEE TTE* 11(1):337 | Chỉ làm ví dụ cho việc bài UAV dẫn Chen 2015 (chung với Quan 2021, chưa đọc) nhưng dùng hệ số không phải của Chen (0,0441 µV/ΔkW thay cho 0,4185 µV/chu kỳ, khác cả đơn vị); lỗi thứ nguyên nằm ở Eq. 12 (63,2 µV/kW·h chỉ nhân với thời gian, thiếu công suất); hệ số khởi-dừng 13,79 µV khớp Chen |
| S25 | Sperlì C. et al. (2025). HUMS for UAV hybrid power system using digital twin and AI. PHM Society 2025 | Đúng nền tảng UAV PV + pin + FC, nhưng chỉ chẩn đoán lỗi, không có EMS theo lão hoá |

## B. Đã đọc toàn văn và LOẠI (không liên quan hoặc chất lượng kém)

| Tài liệu | Lý do loại |
|---|---|
| Ji Y. et al. (2026). *Energies* 19(8):1854 | Multirotor, không có mô hình lão hoá, nhưng vẫn khẳng định giảm suy giảm |
| Pourrahmani H. et al. (2022). *Batteries* 8(7):73 | EMS ngưỡng đơn giản, không có lão hoá, nhiều lỗi vật lý (255 cell ở 24 V, định nghĩa C-rate sai) |
| Rakhtala Rostami S.M. et al. (2024). *Sci. Rep.* 14:30917 | Xe ô tô, không có mô hình lão hoá dù khẳng định tăng tuổi thọ |
| Salem N.M. et al. (2024). *Sci. Rep.* 14:27475 | Chỉ ước lượng tham số mô hình PEMFC, không có EMS |
| Ma R. et al. (2023), bài 15 | Không có mô hình lão hoá; FC nhiều khả năng được giả lập; kết quả tuổi thọ không nhất quán giữa phần chữ, hình và bảng số liệu |
| Cheng Z. et al. (2021), bài 17 | Không có mô hình lão hoá; chỉ có số hạng phạt P_fc, ΔP_fc² và dải SoC trong PMP; nhiều lỗi |
| Rostami M., Farajollahi A. et al. (2025). Power management of hybrid FC fixed-wing UAVs using fuzzy RL optimized with meta-heuristic methods. *Sci. Rep.* doi:10.1038/s41598-025-32313-2 | UAV cánh bằng nhưng **không có mô hình lão hoá** FC hay pin. Ảnh hưởng gió, nhiệt độ, độ ẩm là hệ số tuyến tính đặt tuỳ ý "trong code" (Eq. 29). H₂ tiêu thụ 0,947 kg cho một chuyến 3 h, không hợp lý với UAV cỡ này |
| [3] Boukoberine M.N. et al. (2021). *Energy Conv. Manag.* 236:113987. doi:10.1016/j.enconman.2021.113987 | Quadcopter, không có mô hình lão hoá. Số liệu mâu thuẫn: phần mô tả ghi FC cấp liên tục 800 W trong khi công suất liên tục tối đa chỉ 650 W, còn mô phỏng chạy khoảng 585 W (đọc từ Fig. 13a); profile tải lấy từ drone khác |

## C. Bài trong thư mục `papers/` (số thứ tự = tên file trong thư mục `papers/`; thư mục này chỉ nằm trên máy, không đẩy lên GitHub)

Đã nhận và đọc toàn văn: [1] Gao 2023, [2] Boukoberine 2019, [3] Boukoberine 2021, [7] Chen 2015, [8] Pei 2008, [9] Wang 2011, [5] Deng 2026, [6] Boukoberine 2022, [4] Yue 2018, [10] de Hoog 2017, [11] Götten 2021, [12] Mus 2025, [13] Pratt 2007, [14] Zhou 2021, [15] Ma 2023, [16] Yan 2025, [17] Cheng 2021, [18] Troxler 2014, [19] Maleki 1999 (ghi chú trong [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md)).

**Thư mục `papers/` hiện có:** 1–53, liền mạch (28 trùng với 5); người viết chính đã tự đọc trọn tất cả. Từ 30/12/2026, 38–52 là các nguồn về linh kiện: bài báo và luận văn của Quintana, hướng dẫn sử dụng, datasheet, trang sản phẩm. Danh sách gọn theo số và năm: [tai_lieu_tham_khao.md](tai_lieu_tham_khao.md). Số tiếp theo: **54**.

Đánh lại số ngày 22/12/2026 để bỏ các số trống. Số cũ (dùng trong các commit trước ngày này) → số mới: 1–3 giữ nguyên; 5–21 → 4–20; 24 → 21; 25 → 22; 26 → 23; 27 → 24.

| Số | Tài liệu | Truy cập | Lý do cần |
|---|---|---|---|
| 4 | Yue M., Jemei S., Gouriveau R., Zerhouni N. (2018). Developing a health-conscious EMS based on prognostics for a battery/FC HEV. IEEE VPPC. doi:10.1109/VPPC.2018.8604987 | **Đã đọc**: TRUNG BÌNH | RUL của pin là đầu vào của EMS mờ trên xe điện; chỉ cập nhật một lần; sức khoẻ FC không vào EMS dù tiêu đề ghi cả hai |
| 5 | Deng Z. et al. (2026). A Physics-Guided Adaptive Frequency-Decoupling EMS for Multi-Source UAVs. *GEIT* 100465. doi:10.1016/j.geits.2026.100465 | **Đã đọc**: TRUNG BÌNH | Quadrotor 3 nguồn; ứng suất FC tích luỹ trong một chuyến nằm trong state SAC; không có lão hoá pin |
| 6 | Boukoberine M.N. et al. (2022). IEEE Trans. Energy Conversion. doi:10.1109/TEC.2022.3152351 | **Đã đọc**: THẤP | Multirotor; EMS chia tần số + GA; không có lão hoá |
| 7 | Chen H., Pei P., Song M. (2015). Lifetime prediction and the economic lifetime of PEMFCs. *Applied Energy* 142:154. doi:10.1016/j.apenergy.2014.12.062 | **Đã đọc** | Chốt hệ số lão hoá FC (mo_hinh §6.1) |
| 8 | Pei P., Chang Q., Tang T. (2008). A quick evaluating method for automotive fuel cell lifetime. *IJHE* 33(14):3829. doi:10.1016/j.ijhydene.2008.04.048 | **Đã đọc** | Định nghĩa điều kiện thử, k_p = 1,72 |
| 9 | Wang J. et al. (2011). Cycle-life model for graphite-LiFePO₄ cells. *J. Power Sources* 196:3942. doi:10.1016/j.jpowsour.2010.11.134 | **Đã đọc** | E_a = 31700 − 370,3·C (Q25 đúng, G23 chép sai) |
| 10 | de Hoog J. et al. (2017). Combined cycling and calendar capacity fade modeling of a Nickel-Manganese-Cobalt Oxide Cell with real-life profile validation. *Applied Energy* 200:47–61. doi:10.1016/j.apenergy.2017.05.018 | Trả phí | **Đã đọc**: không dùng làm mô hình chính (mo_hinh §6.2) |
| 11 | Götten F., Finger D.F., Havermann M., Braun C., Marino M., Bil C. (2021). Full configuration drag estimation of short-to-medium range fixed-wing UAVs and its impact on initial sizing optimization. *CEAS Aeronaut. J.* 12:589–603. doi:10.1007/s13272-021-00522-w | CC BY nhưng Springer chặn tải tự động | **Đã đọc**: C_D0 = 0,030–0,062 cho 10 UAV (trung bình khoảng 0,043); UAV 1 (25 kg, S = 1 m²) cho 0,052–0,053, dùng để đối chiếu C_D0 (mo_hinh §3) |
| 12 | Mus J., Nuyttens R., Vanierschot M., Vandeginste V., Buysschaert F. (2025). Experimental study of the effects of ambient conditions on the performance of open-cathode PEM fuel cells. *J. Power Sources* 660:238467. doi:10.1016/j.jpowsour.2025.238467 | Trả phí | **Đã đọc**: số liệu cấp stack về nhiệt độ và độ ẩm không khí vào, công suất quạt; không có số liệu về áp suất (mo_hinh §5.1) |
| 13 | Pratt J.W., Brouwer J., Samuelsen G.S. (2007). Performance of Proton Exchange Membrane Fuel Cell at High-Altitude Conditions. *J. Propulsion & Power* 23(2):437–444. doi:10.2514/1.20535 | CC BY trên eScholarship, nhưng máy này chặn tên miền escholarship.org | **Đã đọc**: siêu tham số γ cho độ cao (mo_hinh §5.1) |
| 14 | Zhou Y., Ravey A., Péra M.-C. (2021). *Energy Convers. Manag.* 229:113721. doi:10.1016/j.enconman.2020.113721 | Trả phí | **Đã đọc**: không có hệ số 4,881 µV/h và ngưỡng P_max/3 mà Q25 dẫn; dùng ΔV_EoL = 60 mV/cell (giá trị giả định, dẫn Hua 2020; quy ước giảm 10% tại dòng định mức), không phải số đo |

Bài tải đợt 13/12/2026 (đã đọc hết):

| Số | Tài liệu | Truy cập | Lý do cần |
|---|---|---|---|
| 15 | Ma R., Song J., Zhang Y., Zhang H., Yuan M. (2023). Lifetime-optimized energy management strategy for fuel cell unmanned aircraft vehicle hybrid power system. *IEEE Trans. Ind. Electron.* 70(9):9046–9056. doi:10.1109/TIE.2022.3206687 | Trả phí | **Đã đọc: LOẠI.** Không có mô hình lão hoá (chỉ dùng tổn hao nội bộ và "stress" wavelet làm đại diện). FC trong HIL nhiều khả năng được giả lập bằng nguồn dòng (Fig. 11 không có stack), nhưng bài chỉ viết "có thể được dùng" và không nói rõ cấu hình đã đo. Kết quả tự mâu thuẫn: phần chữ ghi điện áp sau 1000 h là 25,75 V (LOMPC) và 27,72 V (ECMS, cao hơn cả 26 V ban đầu, nhiều khả năng lỗi in), trong khi Fig. 16d cho LOMPC ≈ 25,75 V cao hơn ECMS ≈ 25,71 V; Table VII lại ghi sụt áp LOMPC 0,28 V > ECMS 0,25 V nhưng vẫn ghi "tốt hơn 12%" |
| 16 | Yan Y., Wang B., Wang C., Xiao C., Zhao D. (2025). Novel synergistic framework design and optimization for hydrogen-electric hybrid power system in UAV applications. *IEEE Trans. Transp. Electrif.* 11(1):337–347. doi:10.1109/TTE.2024.3390175 | Trả phí | **Đã đọc: THẤP.** Multirotor 6 cánh, PEMFC hở catốt 1,26 kW. Mô hình suy giảm FC dẫn chung Chen 2015 và Quan 2021 (Quan chưa đọc); chỉ 13,79 µV/lần khởi-dừng khớp Chen: dùng 0,0441 µV/ΔkW thay cho 0,4185 µV/chu kỳ, thêm 63,2 µV/kW·h không có trong Chen (chưa rõ có lấy từ Quan 2021 không); Eq. 12 sai thứ nguyên (thiếu công suất). "4,86%" là số tính trên một profile 40 phút, không đo; thử trên bàn, không phải HIL như [W25] ghi |
| 17 | Cheng Z., Liu H., Yu P., Zhu L., Sun T., Yao Y. (2021). Energy management for fuel cell/battery hybrid unmanned aerial vehicle. *Int. J. Electrochem. Sci.* 16:210919. doi:10.20964/2021.09.13 | Open access (bạn tải) | **Đã đọc: LOẠI.** UAV cánh cố định nhưng không có mô hình lão hoá; trong PMP, độ bền chỉ được đại diện bằng số hạng phạt: L1 theo dải SoC cho pin (Eq. 25) và L2 = β1·P_fc + β2·ΔP_fc² cho FC (Eq. 26). Chỉ mô phỏng 1 chuyến. Nhiều lỗi (Eq. 34 dùng max thay min, hằng số Nernst 1,299 nghi in nhầm); DP kém hơn PMP nhưng SoC cuối khác nhau nên không chắc là lỗi |
| 18 | Troxler Y. et al. (2014). The effect of thermal gradients on the performance of lithium-ion batteries. *J. Power Sources* 247:1018–1025. doi:10.1016/j.jpowsour.2013.06.084 | Trả phí | **Đã đọc: DÙNG** ([Tr14], mục E). E_a = 65,47 kJ/mol cho R_ct, cell LiPo pouch → R(T) ở mo_hinh §5.3 |
| 19 | Maleki H. et al. (1999). Thermal properties of lithium-ion battery and components. *J. Electrochem. Soc.* 146(3):947. doi:10.1149/1.1391704 | Trả phí | **Đã đọc: DÙNG** ([Ma99], mục E). c_p cell LCO 960–1040 J/(kg·K) xác nhận khoảng c_p; k xuyên lớp 3,4 W/(m·K) để kiểm tra số Biot |
| 20 | Vichard L. et al. (2020). Long term durability test of open-cathode fuel cell system under actual operating conditions. *Energy Convers. Manag.* 212:112813. doi:10.1016/j.enconman.2020.112813 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Vi20]). Dùng ở mo_hinh §6.1 |
| 21 | Pahon E. et al. (2021). Impact of the temperature on calendar aging of an open cathode fuel cell stack. *J. Power Sources* 488:229436. doi:10.1016/j.jpowsour.2020.229436 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Pa21]). Dùng ở mo_hinh §6.1 |
| 22 | Luo L., Huang B., Cheng Z., Jian Q. (2020). Rapid degradation characteristics of an air-cooled PEMFC stack. *Int. J. Energy Res.* 44:4784–4799. doi:10.1002/er.5266 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Lu20]). Dùng ở mo_hinh §6.1 |
| 23 | Yoo, Park (2024). Study on accelerated stress test and degradation for open cathode stack in polymer electrolyte membrane fuel cell. *J. Power Sources* 624:235580. doi:10.1016/j.jpowsour.2024.235580 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Yo24]). Dùng ở mo_hinh §6.1, §8.4 |
| 24 | Kötz R., Ruch P.W., Cericola D. (2010). Aging and failure mode of electrochemical double layer capacitors during accelerated constant load tests. *J. Power Sources* 195:923. doi:10.1016/j.jpowsour.2009.08.045 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Ko10]). Dùng ở mo_hinh §8.7 |
| 25 | Zhan Y., Guo Y., Zhu J., Li L. (2014). Natural degradation and stimulated recovery of a proton exchange membrane fuel cell. *Int. J. Hydrogen Energy* 39:12849. doi:10.1016/j.ijhydene.2014.06.073 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Zh14]). Dùng ở mo_hinh §6.1, §8.7 |
| 26 | Zhao Y., Luo M., Yang J., et al. (2025). Experimental study of PEMFC stack performance degradation considering the shutdown and rest processes. *Int. J. Energy Res.* 2025:3246950. doi:10.1155/er/3246950 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Zh25]). Đối chiếu định tính, không cấp hệ số |
| 27 | Yue P., Wu W., Zhang G., Huang Z., Chang H. (2026). Dual-layer energy management strategy combining MPC and deep reinforcement learning for fuel cell-battery hybrid power systems. *Energy and AI* 26:100944. doi:10.1016/j.egyai.2026.100944 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Yu26]). So sánh ở mục D |
| 28 | *Trùng với bài 5* (cùng bài Deng et al. 2026, doi:10.1016/j.geits.2026.100465; phát hiện 23/12/2026) | Đã tải | Xem [De26] ở ghi chú. Số 28 để nguyên, không dùng lại cho bài khác |
| 29 | Pang B., Su Y., Yang Z., Dong Z., Zhao J. (2026). Optimal design and control of a hydrogen fuel cell–lithium battery hybrid power system for UAVs. *IEEE MESA 2026*, tr. 21–26. doi:10.1109/MESA70578.2026.11684288 | Đã tải | **Đã đọc toàn văn 22/12/2026** ([Pa26]). So sánh ở mục D |
| 30 | Tian W., Liu L., Zhang X., Shao J., Ge J. (2024). Adaptive hierarchical energy management strategy for fuel cell/battery hybrid electric UAVs. *Aerosp. Sci. Technol.* 146:108938. doi:10.1016/j.ast.2024.108938 | **Đã đọc**: LIÊN QUAN GẦN | UAV cánh bằng 25 kg; đường SOC tham chiếu giảm gần đều cho cả nhiệm vụ, MPC bám theo; không có lão hoá, gió, mức chừa cho hạ cánh |
| 31 | Pahon E., Jemei S., Yousfi Steiner N., Hissel D. (2019). Effect of load cycling on the performance of fuel cell stacks. IEEE VPPC. doi:10.1109/VPPC46532.2019.8952418 | **Đã đọc** | Hại do đổi tải: đầu bi quan của khoảng (mo_hinh §6.1) |
| 32 | Guo Z., Tian C., Gong K. et al. (2024). Experimental study on the dynamic response of voltage and temperature of an open-cathode air-cooled PEMFC. *Int. J. Hydrogen Energy* 57:601. doi:10.1016/j.ijhydene.2024.01.045 | **Đã đọc** | Stack hở catốt 40 cell: bao lâu thì điện áp ổn định sau khi đổi tải (§5.5) |
| 33 | Waag W., Käbitz S., Sauer D.U. (2013). Experimental investigation of the lithium-ion battery impedance characteristic at various conditions and aging states and its influence on the application. *Appl. Energy* 102:885. doi:10.1016/j.apenergy.2012.09.030 | **Đã đọc** | Đối chiếu dạng sụt áp pin theo dòng, nhiệt độ, tuổi trên cell khác loại (§5.3); luật tăng điện trở (§6.3) |
| 34 | Tian W., Liu L., Zhang X., Yang D. (2022). Double-layer fuzzy adaptive NMPC coordinated control method of energy management and trajectory tracking for hybrid electric fixed wing UAVs. *Int. J. Hydrogen Energy* 47:39239. doi:10.1016/j.ijhydene.2022.09.083 | **Đã đọc** 24/12/2026 ([Ti22]) | UAV cánh bằng 13,5 kg có pin mặt trời, bám quỹ đạo cho trước, dùng pin trước rồi mới tới fuel cell; không có lão hoá, gió, chọn tốc độ |
| 35 | Yao Y., Wang J., Zhou Z., Li H., Liu H., Li T. (2023). Grey Markov prediction-based hierarchical model predictive control energy management for fuel cell/battery hybrid unmanned aerial vehicles. *Energy* 262:125405. doi:10.1016/j.energy.2022.125405 | **Đã đọc** 24/12/2026 ([Ya23]) | UAV bốn cánh quạt 6 kg; hao mòn là chi phí trong một chuyến, tuổi thọ fuel cell đặt cố định; không xét nguồn đã già |
| 36 | Tian W., Liu L., Zhang X., Shao J., Ge J. (2024, lên mạng 11/2023). A coordinated optimization method of energy management and trajectory optimization for hybrid electric UAVs with PV/fuel cell/battery. *Int. J. Hydrogen Energy* 50:1110. doi:10.1016/j.ijhydene.2023.11.030 | **Đã đọc** 24/12/2026 ([Ti23]): LIÊN QUAN GẦN | UAV cánh bằng 25 kg; tối ưu trước đường bay và tốc độ khi nguồn còn mới, lời giải bay sát tốc độ thấp nhất cho phép; không có lão hoá, gió |
| 37 | Diao W., Saxena S., Pecht M. (2019). Accelerated cycle life testing and capacity degradation modeling of LiCoO₂-graphite cells. *J. Power Sources* 435:226830. doi:10.1016/j.jpowsour.2019.226830 | **Đã đọc** 24/12/2026 ([Di19b]) | Bài gốc của bộ dữ liệu 192 cell LCO 4,4 V dùng để khớp mô hình lão hoá pin (mo_hinh §6.3) |

Từng định đọc nhưng không có hoặc không còn cần (không đánh số): Pan L. et al. (2024). Design of ECMS for Hydrogen UAV. *J. Taiyuan Univ. Technol.* 55(4):670. doi:10.16355/j.tyut.1007-9432.20230090; Yoo và cộng sự (2022). *Korean Chem. Eng. Res.* 60(1):12 (tiếng Hàn), doi:10.9713/kcer.2022.60.1.12 (DOI chưa xác minh được qua Crossref).

Không truy cập được và chưa xác minh được danh tính bài: Çınar H., Tunçel S., *J. Aviation* (DergiPark), doi:10.30518/jav.2025203. Luận văn Mathers S. (Univ. Oklahoma, 2026) bị hạn chế truy cập.

## E. Nguồn cho tham số mô hình (dùng trong [mo_hinh.md](mo_hinh.md); ai đã đọc nguồn nào thì xem đầu tài liệu)

Các bài dưới đây là nguồn cho **phương pháp** hoặc **giá trị tham số**, không phải bài về EMS. Ghi chú chi tiết kèm vị trí số liệu nằm trong mục "Nguồn tham số mô hình" của [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md). Các nhãn [aero], [fc] chỉ nhóm tìm kiếm.

**Khí động và hệ đẩy [aero]**

| Mã | Tài liệu | Dùng cho |
|---|---|---|
| NS12 | Nita M., Scholz D. (2012). Estimating the Oswald factor from basic aircraft geometrical parameters. DLRK 2012, HAW Hamburg | Khoảng e |
| Ti24 | Tian et al. (2024). *Aerosp. Sci. Technol.* 146:108938. doi:10.1016/j.ast.2024.108938 (bài 30) | Đối chiếu C_D0 = 0,05 và hiệu suất hệ đẩy 0,6 của một UAV cánh bằng 25 kg khác |
| We24 | Weishäupl, McLay, Sóbester (2024). Experimental evaluation of the drag curves of small fixed wing UAVs. *Aeronaut. J.* 128:655. doi:10.1017/aer.2023.61 | C_D0 kiểm chứng, η_tot = 0,7 |
| Re22 | Figueiredo dos Reis (2022). Luận văn ThS, IST Lisbon: nhiễu khí động rotor–thân–cánh của VTOL UAV | Không còn dùng (chưa tự đọc) |
| He19 | Heide (2019). Báo cáo Univ. Minnesota: độ chính xác các phương pháp dự đoán lực cản cho UAV điện nhỏ | Không dùng (chưa tự đọc) |
| BS11 | Brandt, Selig (2011). Propeller performance data at low Reynolds numbers. AIAA 2011-1255 | Không còn dùng (chưa tự đọc) |
| Da20 | Dantsker, Caccamo, Deters, Selig. Performance testing of Aero-Naut CAM folding propellers. AIAA (bản NSF PAR 10213610) | η_prop ≈ 0,75–0,8 với cánh quạt 13–16″ |
| R16 | Russell, Jung, Willink, Glasner (2016). Wind tunnel and hover performance test results for multicopter UAS vehicles. AHS 72nd Forum (NTRS 20160007399) | FM, P ∝ T^1,5, η motor+ESC |
| MP25 | Miles M., Prior S.D. (2025). Investigation of the performance characteristics of unequal co-axial rotors. *Drones Auton. Veh.* 2(1):10002. doi:10.70322/dav.2025.10002 (bản đã bình duyệt của preprint MP24) | η motor+ESC 0,87–0,89 (motor U8, cánh quạt 26 và 29″) |
| RN22 | Rodríguez-Novillo, Sanchez-Carmona (2022). *Aeronaut. J.* 126:1527. doi:10.1017/aer.2022.7 | Không còn dùng (chưa tự đọc) |
| Da18 | Dantsker, Theile, Caccamo, Mancuso (2018). Solar-powered UAV thiên về tính toán. AIAA (bản NSF PAR 10083003) | Công suất điện tử |

Đã đọc và **loại**: Mathur & Atkins 2023 (arXiv:2301.12316) và 2025 (*Drones* 9:287), vì UAV 1,7 kg với khung thử quá thô; Russell, Theodore, Sekula 2018 (NTRS 20180008701), vì không có số liệu dùng được.

**Pin**

| Mã | Tài liệu | Dùng cho |
|---|---|---|
| CA15 | Cordoba-Arenas, Onori, Guezennec, Rizzoni (2015). Capacity and power fade cycle-life model for PHEV Li-ion cells… *J. Power Sources* 278:473. doi:10.1016/j.jpowsour.2014.12.047 | Mô hình lão hoá pin cũ, chỉ để tái lập kết quả trước v0.7 (chưa tự đọc) |
| CR06 | Chen M., Rincón-Mora G.A. (2006). An accurate electrical battery model… *IEEE TEC* 21(2):504. doi:10.1109/TEC.2006.874229 | Đường điện áp hở mạch cũ, chỉ để tái tạo Q25 (chưa tự đọc) |
| DN23 | Di Nisio et al. (2023). Battery testing and discharge model validation for electric UAV. *Sensors* 23:6937. doi:10.3390/s23156937 | Điện trở pack LiPo 4S 10 Ah đo bằng xung: đối chiếu R_pack (mo_hinh §5.2) |
| Sa25 | Saikong et al. (2025). *WEVJ* 16:55. doi:10.3390/wevj16020055 | Không còn dùng (chưa tự đọc) |
| Ho24 | Hogge et al. (2024). NASA/TM-20230012868 | Điện trở pack LiPo 6S2P 22–26 Ah trên UAV thật: đối chiếu R_pack; sai số ước lượng năng lượng còn lại khi bay |
| Ku18 | Kulkarni, Hogge, Quach (2018). Remaining flying time prediction implementing battery prognostics framework for electric UAVs. NTRS 20180004466 | SOC 30% lúc bắt đầu hạ cánh, còn đủ hai lần bay lại |
| Me25 | Clark S., Guldahl J.C., Tolchard J. (2025). Melasta SLPBA842124HV Lithium-Polymer Battery (dữ liệu, CC BY 4.0). doi:10.5281/zenodo.15553919 | Cell LiHV cùng loại với pack của máy bay: đường OCV, điện trở theo dòng tới 9C |
| HP25 | Khan, Thatipamula, Tresca, Xu, Trewartha, Onori (2025). High-power lithium-ion battery characterization dataset for stochastic battery modeling. *Sci. Data* 12:1506. [doi:10.1038/s41597-025-05725-y](https://doi.org/10.1038/s41597-025-05725-y) (đọc bản PubMed Central) | Điện trở xung giảm khi dòng tăng, rõ khi lạnh |
| Wg13 | Waag, Käbitz, Sauer (2013). *Appl. Energy* 102:885. doi:10.1016/j.apenergy.2012.09.030 (bài 33) | Sụt áp theo dòng, nhiệt độ, mức sạc trên cell 40 Ah mới và già: kiểm dạng công thức §5.3; luật tăng điện trở §6.3 |
| ZZL19 | Zhang, Zhou, Lan (2019). *Energies* 12:3960. doi:10.3390/en12203960 | Không còn dùng (chưa tự đọc) |
| TD09 | Tremblay, Dessaint (2009). *WEVJ* 3(2):289. doi:10.3390/wevj3020289 | Không dùng (chưa tự đọc) |
| Sm17 | Smith et al. (2017). Life prediction model for grid-connected Li-ion BESS. ACC 2017, NREL/CP-5400-67102 | Không dùng (chưa tự đọc) |
| Sx20 | Saxena S. (2020). Luận án TS, Univ. Maryland: graphite/LiCoO₂ degradation | Không còn dùng (chưa tự đọc) |
| Tat | Grepow, trang sản phẩm Tattu 6S 32000 mAh 22,8 V 10C và trang "Tattu 6S High Voltage" (truy cập 13/12/2026) | Khối lượng, kích thước, LiHV 4,35 V/cell |
| St22 | Steinhardt M. et al. (2022). Meta-analysis of experimental results for heat capacity and thermal conductivity in lithium-ion batteries. *J. Power Sources* 522:230829. doi:10.1016/j.jpowsour.2021.230829 (bản accepted manuscript ở Coventry) | c_p theo dạng cell (Table 6, Fig. 4a) |
| Al18 | Allafi W. et al. (2018). A lumped thermal model of lithium-ion battery cells considering radiative heat transfer. *Appl. Therm. Eng.* 143:472–481. doi:10.1016/j.applthermaleng.2018.07.105 (bản ở White Rose) | Dạng mô hình một khối; h đối lưu tự nhiên 8,09 và cưỡng bức ≈ 48 W/(m²·K) |
| Sp23 | Spitthoff L. et al. (2023). *Batteries* 9:249. doi:10.3390/batteries9050249 | dU/dT của cell pouch LCO theo SOC; khi nào nhiệt thuận nghịch đáng kể; h buồng thông gió 18; **số chu kỳ và điện trở theo nhiệt độ của cell LCO 6,55 Ah, dùng để kiểm tra mô hình lão hoá pin** (§6.3) |
| Tr14 | Troxler Y. et al. (2014). *J. Power Sources* 247:1018. doi:10.1016/j.jpowsour.2013.06.084 (bài 18) | E_a của R_ct = 65,47 kJ/mol; R_s, R_ct theo nhiệt độ (Fig. 9) → R(T) |
| Ma99 | Maleki H. et al. (1999). *J. Electrochem. Soc.* 146(3):947. doi:10.1149/1.1391704 (bài 19) | c_p cell LCO (Table III); k xuyên lớp/dọc lớp (Table IV) cho số Biot |
| Di19 | Diao, Saxena, Han, Pecht (2019). *Energies* 12:2910. doi:10.3390/en12152910 | Cell LCO dạng túi 4,4 V (CALCE): điểm gãy theo nhiệt độ (Table 1) |
| Kv15 | Kovaltchouk et al. (2015). *IEEE Trans. Ind. Appl.* 51(3):2405. doi:10.1109/TIA.2014.2369817 | Luật Eyring cho siêu tụ: θ₀ = 7,7 K, V₀ = 89 mV, 1470 h (Table II); C, ESR theo mức lão hoá (Eq. 4–5) |
| Kr14 | Kreczanik et al. (2014). *IEEE Trans. Ind. Electron.* 61(9):4895. doi:10.1109/TIE.2013.2293695 | Luật lão hoá siêu tụ có dòng hiệu dụng (cell 3000 F) |
| Tg20 | Trogadas et al. (2020). *Sustainable Energy Fuels*. doi:10.1039/D0SE00943A | Xung ngắn mạch kiểu Horizon làm suy giảm 93 µV/h so với 17 µV/h ở OCV (cell đơn) |
| Vi20 | Vichard et al. (2020). *Energy Convers. Manag.* 212:112813. doi:10.1016/j.enconman.2020.112813 | Hệ FC hở catốt 1 kW, 5165 h, 1300 lần bật/tắt, 10–30 °C: 11–13 µV/cell/h |
| Pa21 | Pahon, Jemei, Chabriat, Hissel (2021). *J. Power Sources* 488:229436. doi:10.1016/j.jpowsour.2020.229436 | Stack Ballard hở catốt cất kho 2 năm: −12% công suất ở 20 °C, −20% khi đóng băng/tan băng |
| Zh14 | Zhan, Guo, Zhu, Li (2014). *Int. J. Hydrogen Energy* 39:12849. doi:10.1016/j.ijhydene.2014.06.073 | Horizon H-300 hở catốt cất kho 4,5 năm: tốc độ già khi cất, phần hồi được |
| Zh25 | Zhao et al. (2025). *Int. J. Energy Res.* 2025:3246950. doi:10.1155/er/3246950 | Điện áp hồi lại sau khi tắt và nghỉ qua đêm |
| Lu20 | Luo, Huang, Cheng, Jian (2020). *Int. J. Energy Res.* 44:4784. doi:10.1002/er.5266 | Stack làm mát khí 40 cell bị vận hành sai: −39,6% công suất sau 74,6 h |
| Yo24 | Yoo, Park (2024). *J. Power Sources* 624:235580. doi:10.1016/j.jpowsour.2024.235580 | Stack Horizon 12 W hở catốt, bật/tắt không purge: −40% sau 1800 lần, hoặc 1000 lần khi có chuyển tải kiểu drone |
| Ph19 | Pahon, Jemei, Yousfi Steiner, Hissel (2019). IEEE VPPC. doi:10.1109/VPPC46532.2019.8952418 (bài 31) | Đổi tải 1 và 10 chu kỳ mỗi ngày: 14,3 và 28,8 µV/cell/h (chỉ ba cell tốt; cả năm cell 65,5); cho biết cỡ độ lớn của hại do đổi tải |
| Gu24 | Guo, Tian, Gong et al. (2024). *Int. J. Hydrogen Energy* 57:601. doi:10.1016/j.ijhydene.2024.01.045 (bài 32) | Stack hở catốt 40 cell: điện áp ổn định sau 30–92 s khi đổi tải; cùng dòng, điện áp chênh ±3,7–4,7% tuỳ cách thử |
| Ko10 | Kötz, Ruch, Cericola (2010). *J. Power Sources* 195:923. doi:10.1016/j.jpowsour.2009.08.045 | Tuổi thọ đo trên BCAP0350 ở 2,5–3,5 V, 30–85 °C |
| DOE | CALCE Battery Accelerated Cycle Life Testing Data (dữ liệu). https://calce.umd.edu/battery-accelerated-cycle-life-testing-data ; bên cung cấp yêu cầu trích [Di19b] | 192 cell LCO dạng túi 4,4 V; khớp mô hình §6.3 |
| Di19b | Diao W., Saxena S., Pecht M. (2019). *J. Power Sources* 435:226830. doi:10.1016/j.jpowsour.2019.226830 (bài 37) | Bài gốc của [DOE]: điều kiện thử, ảnh hưởng của nhiệt độ, dòng xả và mức ngắt sạc; cell điện ly gel không có điểm gãy (mo_hinh §6.3) |
| PL, PLN | CALCE Battery Data, "PL Samples" và "PLN Samples" (dữ liệu). https://web.calce.umd.edu/batteries/data/ | Cell LCO dạng túi 1,5 Ah: sạc xả nông và cất kho; khớp mô hình §6.3 |
| Tor | Aging dataset LCO battery with mechanical measurements, Politecnico di Torino (2025, dữ liệu, CC BY 4.0). doi:10.5281/zenodo.14914172 | LiPo LCO 22 Ah, 1125 chu kỳ; kiểm tra độc lập §6.3 |
| Di18 | Diao, Xing, Saxena, Pecht (2018). *Appl. Sci.* 8(10):1786. doi:10.3390/app8101786 | Arrhenius không khớp cho cell LCO trên 10–60 °C |
| Hahn | Hahn, Barbieri, Sauter, Kötz (Viện Paul Scherrer). Measurement and estimation of supercapacitor life time. OSTI ETDEWEB 20671677 | Đo trên đúng BCAP0350: hệ số tăng tốc theo nhiệt độ và điện áp |
| HNEI10 | Hawaii Natural Energy Institute, HEET-10 Final Technical Report, mục 1.1 "Fuel cell UAV long term hardware in the loop performance tests" | Hai stack UAV Ion Tiger, 300 h, bám tải so với chạy đều |
| HNEI09 | HNEI, HEET-09 Final Technical Report, chương 1.1.2 | Hệ lai một phần FC + pin cho UAV: stack đã suy giảm vẫn hoàn thành nhiệm vụ |
| Be24 | Becker et al. (2024). *Appl. Energy* 363:123048. doi:10.1016/j.apenergy.2024.123048 | Stack hở catốt 2 kW: suy giảm hồi phục được, dòng tối thiểu, tắt bớt stack khi tải thấp |
| TAR24 | Shcherban V., Eremenko S. (2024). *Trans. Aerospace Res.* doi:10.2478/tar-2024-0024 | Không còn dùng (chưa tự đọc) |
| JR20 | Juarez-Robles D. et al. (2020). Overcharge and aging analytics of Li-ion cells. *J. Electrochem. Soc.* 167:090547. doi:10.1149/1945-7111/ab9569 | Cell túi LCO 5 Ah: điện trở (xung 100 ms) tăng 24,7% khi mất 21,7% dung lượng; đối chiếu luật tăng điện trở §6.3 |
| Bi23 | Bills et al. (2023). A battery dataset for eVTOL aircraft. *Sci. Data* 10:344. doi:10.1038/s41597-023-02180-5 | Không dùng trực tiếp (chưa tự đọc); kết quả trên bộ số liệu này lấy theo R26 |

Đã đọc nhưng **chưa dùng**: He et al. 2023 (*Sensors* 23:6429), vì đường "fast-OCV" lệch OCV thật; Sharma & Atkins 2021 (đã có trong A3 là S21); Bills arXiv:2008.01527 (mới đọc phần chính), vì không có giá trị tham số.

**PEMFC [fc]**

| Mã | Tài liệu | Dùng cho |
|---|---|---|
| QH24 | Quintana Hernández J.A. (2024). *Estrategias de Gestión de Energía en Aeronaves Cero Emisiones con Pilas de Combustible de Hidrógeno*. Luận văn ThS, Universidad de Sevilla. https://idus.us.es/server/api/core/bitstreams/42a22be7-6cea-4b27-9952-34d1c0ad85f0/content (đọc trọn 29/12/2026; bạn Quốc Anh tìm ra) | Mã stack, khối lượng và công suất của Mugin EV-350; cùng tác giả với Q25 |
| Pro300 | Spectronik (2022). *Protium-300 Fuel Cell System User Guide*, V5.0. In lại trong phụ lục của [QH24], trang 112–127 của PDF (đọc trọn) | Giới hạn của stack: 24–36 V, 300 W, 1–40 °C, 25 W/s, tự ngắt 0,1 s mỗi 15–30 s |
| De24 | Degeling P.C. (2024). Luận văn ThS, TU Delft (MT.23/24.017.M) | Không còn dùng (chưa tự đọc); hệ số lấy thẳng từ [7], [8] |
| Wa19 | Wang, Moura, Advani, Prasad (2019). *IJHE* 44:8479. doi:10.1016/j.ijhydene.2019.02.003 | EoL 10%, định nghĩa công suất cao |
| Hu20 | Hu X. et al. (2020). *IEEE TPEL* 35(1):382. doi:10.1109/TPEL.2019.2915675 | Ngưỡng tải 0,2 / 0,8 (theo công suất định mức); 0,04185 µV/kW |
| Sh25 | Shi J. et al. (2025). *Applied Energy* 397:126257. doi:10.1016/j.apenergy.2025.126257 | Ngưỡng tải theo công suất lớn nhất của hệ; giá trị chuyển tải thứ ba |
| Al17 | Alva S. (2017). Luận văn ThS, TU Delft (V2G và PEMFC) | Không dùng (chưa tự đọc) |
| Do24 | Donateo T. (2024). *Energies* 17:900. doi:10.3390/en17040900 | Dạng Larminie–Dicks; P_net |
| DBF26 | Donateo T., Bonatesta A.G., Ficarella A. (2026). Holistic dynamic modeling of open-cathode PEM fuel cells for sustainable hydrogen propulsion in UAVs. *Sustainability* 18(1):163. doi:10.3390/su18010163 | Công suất quạt theo ρ; H₂ mất do xả khí và ngắn mạch (mô phỏng) |
| Om21 | Omran et al. (2021). *Int. J. Thermofluids* 11:100110. doi:10.1016/j.ijft.2021.100110 | P_aux của H-500 |
| SG14 | Strahl, Gasamans, Llorca, Husar (2014). *IJHE* 39:5378. doi:10.1016/j.ijhydene.2013.12.115 | Không còn dùng (chưa tự đọc) |
| At17 | Atkinson et al. (2017). An open-cathode fuel cell for atmospheric flight. *J. Electrochem. Soc.* 164(2):F46. doi:10.1149/2.0261702jes | Một cell hở catốt mỏng: công suất theo nhiệt độ, áp suất, độ ẩm; cho thấy ảnh hưởng nhiệt độ có thể lớn hơn [12] nhiều |

Đã đọc nhưng **chưa dùng**: Shuai et al. 2024 (*Energies* 17:1586), vì chép sai hệ số Pei; De Silva et al. 2025 (ETFG) và Saleh et al. 2016, vì là mô hình Amphlett cho stack Horizon (phương án thay thế); Becker 2024 (*Appl. Energy* 363:123048), vì chỉ có kết quả định tính; Pahon et al. (FEMTO-ST), vì là stack làm mát bằng chất lỏng.

**Môi trường**

| Mã | Tài liệu | Dùng cho |
|---|---|---|
| US76 | U.S. Standard Atmosphere, 1976 (NOAA-S/T 76-1562), Part 1 | Khí quyển |
| MIL | MIL-F-8785C (1980), §3.7 | Gió rối Dryden, gió nền |
| Ma18 | Madden M.M. (2018). Verifying implementation of the Dryden turbulence model… AIAA Aviation (NTRS 20190000875) | Bộ lọc, rời rạc hoá, bước sóng gió nên giữ với mô hình chất điểm |
| BM | Beard R.W., McLain T.W. *Small Unmanned Aircraft: Theory and Practice* (Princeton 2012; bản thảo bổ sung 2025) | Không còn dùng (chưa tự đọc); phương trình bay lấy từ G23, gió từ MIL |
| Yu26, De26, Pa26 | Bài 27, 28, 29 ở mục C | So sánh tính mới; không cấp hệ số cho mô hình |
| Wa19 | Wang Y., Moura S.J., Advani S.G., Prasad A.K. (2019). Power management system for a fuel cell/battery hybrid vehicle incorporating fuel cell and battery degradation. *Int. J. Hydrogen Energy* 44:8479. doi:10.1016/j.ijhydene.2019.02.003 | Xe buýt: chiến lược tối ưu đổi theo tuổi FC, **theo hướng ngược với đề tài này** (xem mục D) |
| Ag25 | Agati G., Borello D., Ruvio A., Venturini P. (2025). Fuel cell–battery hybrid trains for non-electrified lines. *Energies* 18:5457. doi:10.3390/en18205457 | Tàu hoả: đếm số lần thay FC và pin trong 20 năm, chi phí thay chiếm phần lớn |
| CW19 | Cole K., Wickenheiser A. (2019). Spatio-temporal wind modeling for UAV simulations. arXiv:1905.09954 | Vì sao Dryden/von Kármán dùng được cho UAV nhỏ; tổng quan mô hình gió giật |
| Ba20 | Bailey et al. (2020). *Earth Syst. Sci. Data* 12:1759. doi:10.5194/essd-12-1759-2020 (đọc bản thảo mở essd-2020-84); dữ liệu doi:10.5281/zenodo.3701845 | Gió đo bằng UAV cánh bằng BLUECAT5 |
| Cl22 | Cleary et al. (2022). *Earth Syst. Sci. Data* 14:2129. doi:10.5194/essd-14-2129-2022; dữ liệu doi:10.5281/zenodo.5142491 | Gió đo bằng UAV cánh bằng RAAVEN |
| PX4 | PX4 Autopilot v1.15.4: `src/lib/tecs/TECS.cpp`, tham số mặc định FW_T_*, VT_B_TRANS_DUR, MPC_Z_V_AUTO_DN, MPC_LAND_* | Bộ điều khiển độ cao, tốc độ và ga; trình tự hạ cánh thẳng đứng |
| Vic | Victron Energy, datasheet Orion XS (12/12-50A, 1400, 12/12-70A) (đọc trọn) | Khối lượng và hiệu suất DC/DC 1400 W |
| Tu09 | Tulpule P., Marano V., Rizzoni G. (2009). Effects of different PHEV control strategies on vehicle performance. *ACC 2009*, 3950–3955. doi:10.1109/ACC.2009.5160595 | Trải đều phần pin tới cuối chuyến (đã có ở xe hybrid sạc ngoài) |
| DS20 | Doff-Sotta M., Cannon M., Bacic M. (2020). Optimal energy management for hybrid electric aircraft. *IFAC-PapersOnLine*. doi:10.1016/j.ifacol.2020.12.1672 (đọc bản arXiv:2004.02582) | Trải đều phần pin gần tối ưu ở máy bay hybrid |
| Ja25 | Jang J., Choi J., Choi S.-J., Kim S.-G. (2025). Designing a waste heat recovery heat exchanger for PEMFC operation in medium-altitude UAVs. *Energies* 18:3262. doi:10.3390/en18133262 | Dùng nhiệt thải fuel cell trên UAV để sấy khí nạp (không phải pin); so sánh cho ý giữ ấm pin ở mo_hinh §8.6 |
| ACS758 | Allegro MicroSystems, ACS758xCB datasheet, Rev. 20 (3/2025). https://www.allegromicro.com/-/media/files/datasheets/acs758-datasheet.pdf (đọc trọn) | Sai số cảm biến dòng Hall |
| INA226 | Texas Instruments, INA226 datasheet, SBOS547C (8/2026). https://www.ti.com/lit/ds/symlink/ina226.pdf (đọc trọn) | Sai số đo dòng bằng shunt và đo điện áp |

Đọc một phần, **không dùng**: Deskos et al. (arXiv:1908.00372).

## D. Khoảng trống nghiên cứu (rút từ các bài đã đọc toàn văn)

*Viết lại 22/12/2026 theo mục đích hiện tại: nguồn **đã** già thì vận hành thế nào và khi nào thay linh kiện nào. Cập nhật 24/12/2026 sau khi đọc bài 30–36 và có kết quả v1.1.*

**Các nghiên cứu gần nhất đã làm tới đâu** *(làm lại 24/12/2026: người viết chính đọc lại từng bài, rồi so với một lượt đọc độc lập)*

✓: có; (✓): một phần, tức chỉ cho một trong hai nguồn hoặc chỉ ở dạng đơn giản; –: không. Hai lượt đọc trùng nhau ở 93 trên 95 ô (19 bài × 5 tiêu chí); hai ô lệch (cột 2 của Wa19 và cột 3 của Pa26) đã xem lại bài gốc và chấm theo lượt đọc độc lập. Ba dòng thêm ngày 29/12/2026 mới có một lượt đọc.

| Bài | Đối tượng | Lão hoá cả hai nguồn | Vận hành theo mức già | Đủ sức bay khi đã già | Già khi cất kho | Khi nào thay | Căn cứ |
|---|---|:-:|:-:|:-:|:-:|:-:|---|
| ***UAV dùng fuel cell và pin*** | | | | | | | |
| HNEI09 (2016) | stack 500 W của UAV Ion Tiger, thử HIL | (✓) | – | (✓) | – | – | stack đã suy giảm thật sau hơn 150 giờ; không lai thì không cấp nổi đỉnh tải, lai một phần thì xong nhiệm vụ (chương 1.1.2, tr. 49) |
| Ti22, Ti23, Ti24 [34, 36, 30] | UAV cánh bằng 13,5 và 25 kg | – | – | – | – | – | "sức khoẻ pin" ở đây chỉ là tránh sạc, xả quá mức |
| G23 [1] | UAV cánh bằng 40 kg | ✓ | – | – | – | – | hao mòn nằm trong hàm thưởng (Eq. 13–16); trạng thái của bộ điều khiển không có SOH (§3.2) |
| Ma23 [15] | UAV, chuyến 17 phút, thử HIL | (✓) | – | – | – | – | mục tiêu là tổn hao nội bộ; điện áp fuel cell sau 1000 giờ chỉ ước lượng sau (§V.B); không có hao mòn pin |
| Ya23 [35] | UAV bốn cánh quạt 6 kg | (✓) | – | – | – | – | tuổi thọ fuel cell đặt cố định (§3.2); pin đếm chu kỳ (Eq. 18) |
| QH24 | UAV cánh bằng VTOL 22 kg (cùng máy bay với Q25) | ✓ | – | – | (✓) | – | *(thêm 29/12/2026)* cùng mô hình hao mòn với Q25, thêm MPC có chi phí hao mòn (§10.5), mỗi chuyến bắt đầu với SOH đầy (Table 11.1); có đo đường đặc tính của stack sau hơn 6 tháng để không và sau khi hồi lại (Fig. 8.7) nhưng không đưa vào mô hình |
| Z21 | UAV cánh bằng 1,5 kg | – | – | – | – | – | *(thêm 29/12/2026)* điện trở và dung lượng pin là hằng số; mục tiêu là bay lâu nhất |
| P23 | UAV cánh bằng 25 kg, có siêu tụ | – | – | – | – | – | *(thêm 29/12/2026)* chỉ dùng độ dao động dòng fuel cell làm dấu hiệu, tác giả nêu rõ chưa có mô hình lão hoá đủ chính xác (§3.1) |
| Q25 | UAV cánh bằng VTOL 22 kg | ✓ | – | – | – | – | chỉ dùng để đánh giá (§2.5–2.6); bộ mờ chỉ nhận tải và SOC (§2.7); Table 6 ước lượng tuổi thọ còn lại, không tính lúc thay; có nhắc số đo sau 5 tháng để không nhưng không nêu kết quả (§2.5) |
| Ya25 [16] | UAV sáu cánh quạt 10 kg | (✓) | – | – | – | – | chỉ fuel cell, tính sau khi bay (Eq. 12–14) |
| De26 [5] | UAV bốn cánh quạt, có siêu tụ | (✓) | – | – | – | – | chỉ số ứng suất của fuel cell, tác giả nói rõ không phải mô hình lão hoá (§2.4); mỗi chuyến tính lại từ 0 |
| K26 | UAV bốn cánh quạt 5,8 kg | (✓) | – | (✓) | – | – | chỉ fuel cell: điện áp sụt cho sẵn qua 100 chuyến, rồi tính lại thời gian bay (§4.6) |
| Pa26 [29] | UAV, không nêu loại, chuyến khoảng 1,5 giờ | ✓ | ✓ | (✓) | – | – | MPC dùng mức già cập nhật (§5), nhưng không nêu cập nhật gì và già bao nhiêu; hệ đã già bay hết chuyến trong mô phỏng, có trường hợp pin về 0 (Table 3) mà không bàn tới |
| Yu26 [27] | UAV, chuyến 10 phút | ✓ | – | – | – | – | hao mòn nằm trong hàm thưởng; đầu vào không có SOH (§2.3.2) |
| ***Máy bay chỉ dùng pin*** | | | | | | | |
| S21 | UAV sáu cánh quạt, hai pack pin | (✓) | ✓ | ✓ | – | – | ba hạng sức khoẻ (Table II, IV); chính sách chọn theo hạng (Fig. 9); hai pack đều yếu thì chuyến bay hỏng (Fig. 16) |
| M24b | taxi bay nhiều cánh quạt | (✓) | ✓ | ✓ | – | – | mức già suy từ 20 giây đầu (§2.3); phạt khi cạn pin (Eq. 3) |
| ***Xe và tàu hoả*** | | | | | | | |
| Ch15 [7] | fuel cell của xe buýt, không có pin | (✓) | – | – | – | ✓ | thời gian dùng cho chi phí trung bình nhỏ nhất, 5581 giờ (§4) |
| Yu18 [4] | xe điện nhỏ 698 kg | (✓) | (✓) | – | – | – | tuổi thọ còn lại của pin là đầu vào của bộ mờ (Table II) |
| Wa19 | xe buýt | ✓ | (✓) | – | – | – | tính lại chiến lược tối ưu ở các mốc 100–4000 giờ, nhưng chỉ cập nhật đường đặc tính của fuel cell (Fig. 8–9); chỉ tính tuổi thọ tới ngưỡng 10% |
| Ag25 | tàu hoả, 20 năm | ✓ | – | – | (✓) | (✓) | phần già theo thời gian chỉ có ở pin (Eq. 30); đếm số lần thay theo ngưỡng cố định (Tables 8–10) |
| **Đề tài này** | **UAV cánh bằng 22 kg** | ✓ | ✓ | ✓ | ✓ | ✓ | chỉ mô phỏng; phần già khi cất kho của fuel cell lấy tuyến tính theo thời gian (giả thiết) |

Cách chấm:
- **Lão hoá cả hai nguồn:** có tính hoặc đo hao mòn của fuel cell lẫn pin.
- **Vận hành theo mức già:** cách vận hành đổi theo mức già **đã có từ trước chuyến**. Phạt phần hao mòn phát sinh trong chuyến thì không tính.
- **Đủ sức bay khi đã già:** xét hệ đã già còn làm được nhiệm vụ không. Chỉ kiểm tra khi nguồn còn mới thì không tính.
- **Già khi cất kho:** có trong mô hình hoặc trong số đo được dùng. Chỉ nhắc tới thì không tính.
- **Khi nào thay:** tính thời điểm hoặc số lần thay. Chỉ ước lượng tuổi thọ tới một ngưỡng cố định, hoặc dùng giá thay để quy hao mòn ra tiền, thì không tính.
- Máy bay chỉ dùng pin, và fuel cell của xe buýt không có pin, được xét theo nguồn duy nhất của chúng, trừ cột lão hoá.
- **Trong bài báo, Bảng 1 chỉ lấy hai nhóm UAV** (quyết định 25/12/2026: phần mở đầu chỉ xét phạm vi UAV; riêng M24b là máy bay chở người nên cũng không lấy). Nhóm xe, tàu hoả và M24b chỉ được so ở phần bàn luận; nguồn của các ý lấy từ lĩnh vực khác ([Tu09], [DS20], [7]) ghi ở mục cách vận hành.

*Đính chính bảng cũ:* [Ag25] không xét tàu còn chạy được không khi nguồn đã già; bài chỉ loại các cấu hình mà pin cạn khi nguồn còn mới. Thêm ba bài bảng cũ bỏ sót: [15], [16] và S21.

**Khoảng trống mà đề tài nhắm tới** *(viết lại 24/12/2026, cập nhật 29/12/2026 theo mo_hinh v1.2)*

1. **Nguồn đã già thì còn bay được không, bay thế nào.** Trong các bài EMS cho UAV fuel cell + pin đã đọc, chỉ [Pa26] cho bộ điều khiển biết mức già (một mức, không nêu bao nhiêu). [HNEI09] đã thấy bằng thực nghiệm rằng lai một phần giúp stack đã suy giảm vẫn hoàn thành nhiệm vụ; K26 tính thời gian bay khi điện áp fuel cell đã sụt. Trong các bài đó, chưa bài nào xét phải chừa bao nhiêu pin, đo gì trước chuyến, còn hạ cánh được không, hay nên đổi tốc độ bay thế nào **khi nguồn đã già**. Cũng chưa bài nào cho giới hạn điện áp của stack làm giảm công suất dùng được theo tuổi, là điều quyết định tốc độ bay của nguồn đã già ở đề tài này (mo_hinh §5.1, §8.5). Khi nguồn còn mới thì [Ti24] và [Ti23] đã tối ưu tốc độ bay cùng việc chia công suất. Với UAV chỉ chạy pin thì [Ku18] đã có mức chừa cố định 30%. Đề tài trả lời ở mo_hinh §8.4–8.6.
2. **Phải đo mức già nào trước chuyến.** Chưa thấy bài UAV nào so giá trị của từng phép đo (§8.8).
3. **Fuel cell già mất công suất lớn nhất nhiều hơn mất điện áp ở tải trung bình** ([Zh14]), và **già cả khi cất kho**: hai điều này gần như vắng mặt trong các bài EMS cho UAV đã đọc, trong khi UAV nằm kho nhiều hơn bay (§6.1, §8.7).
4. **Khi nào thay linh kiện nào** theo khả năng hoàn thành nhiệm vụ, cho hai linh kiện cùng lúc và có phần già khi cất kho: chưa thấy ở UAV fuel cell (§8.7). Tìm thời điểm thay fuel cell theo chi phí nhỏ nhất thì đã có ([7] §4).
5. **Siêu tụ trên UAV cất hạ cánh thẳng đứng, tính cả khối lượng của chính nó.** P23 có siêu tụ trên UAV cánh bằng 25 kg nhưng không cất hạ cánh thẳng đứng; [De26] có siêu tụ trên máy bay nhiều cánh quạt; cả hai không xét khối lượng của siêu tụ (§8.6).
6. **Gió đo nhiều chuyến bằng UAV cánh bằng** chưa thấy dùng; P23 và [HNEI10] dùng tải đo từ một chuyến bay thật, phần lớn bài khác dùng tải định sẵn (§7.1).

**Chỗ phải bàn kỹ trong bài báo:**
- [HNEI09] thấy lai một phần bay lâu hơn fuel cell chạy đều ("lai hoàn toàn") 30%, tức **chạy đều ngắn hơn khoảng 23%**, ngược với kết quả ở đây. Khác biệt cần giải thích: ở đó pin được fuel cell nạp lại trong chuyến, còn ở đây pin sạc đầy dưới đất và cạn dần tới 35%, nên fuel cell được chạy ở mức thấp hơn tải trung bình; số của [HNEI09] ngoại suy từ thử 20 phút.
- [Wa19] kết luận fuel cell càng già càng nên chạy **bám tải**, vì diện tích xúc tác mất chậm dần. Đề tài này thấy ngược lại: giữ công suất không đổi (ngang với ECMS) vẫn rẻ hơn bám tải ở cả ba mức già, nhưng **khi già thì chỉ hơn ít** và có một phần nhỏ số bộ hệ số cho kết quả ngược (§8.10). Hai kết luận vì vậy không mâu thuẫn gay gắt. Khác biệt còn lại do pin ở đây được sạc dưới đất nên gánh được một phần tải.
- **So H₂ thì phải cùng SOC cuối.** [Ti22], [Ti23] và [Ti24] đều so H₂ khi SOC cuối khác nhau; tính tay cho thấy phần lớn mức bớt H₂ ở hai bài đầu tương đương phần pin xả thêm (ghi_chu, đợt 24/12/2026). Đề tài so ở cùng mức chừa và quy đổi phần dùng lố (mo_hinh §8.4).
- Phần già khi cất kho của fuel cell được lấy tuyến tính theo thời gian. Đây là **giả thiết**: so hai stack khác hãng, mỗi stack một thời điểm (745 và 1660 ngày), ra số mũ 0,91 nếu coi hai stack già như nhau; chưa có stack nào được đo nhiều thời điểm khi cất ở nhiệt độ phòng, nên chưa loại được khả năng già chậm dần (§6.1).

**Khoảng trống cũ vẫn đúng nhưng ngoài phạm vi:** đổi quỹ đạo theo mức già (C25, M24b); kiểm chứng bằng thực nghiệm trên UAV (còn ít; ví dụ L22 có HIL với stack và pin thật, bài 15 có HIL với động cơ và cánh quạt thật nhưng FC nhiều khả năng được giả lập).

**Kết luận về tính mới (24/12/2026; chỉ trong phạm vi các bài đã đọc trọn):**

- **Không được nhận là đóng góp:**
  - **cho fuel cell chạy một mức công suất không đổi, pin gánh phần còn lại** (bài 3: luật có sẵn của mô-đun Intelligent Energy, tốn H₂ hơn ECMS 3%; [HNEI09], [HNEI10] trên stack UAV);
  - cho fuel cell chạy êm bằng cách tách tần số ([De26], P23, [6]);
  - **trải đều phần pin tới cuối chuyến** (**UAV cánh bằng fuel cell + pin [Ti24]**; xe hybrid sạc ngoài [Tu09]; máy bay hybrid [DS20]);
  - đưa hao mòn của fuel cell và pin vào hàm chi phí (G23, [Yu26], [Pa26], [Ya23]); cho EMS biết mức già ([Pa26], [Wa19]; M24b, S21 cho máy bay chỉ dùng pin);
  - để pin gánh đỉnh thì stack đã già vẫn bay được ([HNEI09]);
  - **suy mức già của pin (gồm cả điện trở) từ những giây đầu của chuyến bay để quyết định bay tiếp thế nào** (M24b, máy bay chỉ dùng pin);
  - **tối ưu tốc độ và đường bay cùng với chia công suất** trên UAV cánh bằng khi nguồn còn mới ([Ti24], [Ti23]); lời giải của [Ti23] cũng bay sát tốc độ thấp nhất cho phép;
  - **điện trở giới hạn pin UAV trước dung lượng** (R26, trên số liệu [Bi23]); cập nhật cả dung lượng lẫn điện trở của pin theo tuổi ([Ku18], M24b);
  - tìm thời điểm thay fuel cell theo chi phí trung bình nhỏ nhất ([7] §4); chi phí vòng đời có số lần thay ([Kv15] §IV); đếm số lần thay theo ngưỡng cố định ([Ag25]).
- **Vẫn chưa thấy ai làm (trong các bài đã đọc):**
  1. chỉ ra rằng quy tắc rất đơn giản đó, khi mức công suất được **tính từ mức già đo trước chuyến** và chỉnh lại mỗi 30 phút, chỉ đắt hơn mốc tối ưu có tính hao mòn vài phần trăm ở ba mức già, trong gió đo thật (tính khi biết đúng mức già); và ở chuyến 2 giờ, 15 °C, sai số của shunt hoặc Hall đã chỉnh điểm 0 không làm hỏng chuyến nào (ở chuyến 2,5 giờ thì hỏng 1% và 4%);
  2. **chọn mức pin chừa lại cho lúc hạ cánh thẳng đứng theo điện trở pin đo được, nhiệt độ và công suất còn lại của fuel cell** (thêm 24/12/2026; [Ku18] dùng một mức cố định 30%, có cập nhật điện trở theo tuổi để đoán thời gian bay còn lại nhưng không đổi mức chừa), và so giá trị của từng phép đo mức già đối với khả năng hoàn thành chuyến, thử khi pin và máy bay thật khác mô hình;
  3. ngưỡng thay fuel cell theo công suất lớn nhất còn lại và khả năng bay, cùng lúc với pin, có tính phần già khi cất kho;
  4. điện trở pack lớn nhất cho phép **theo nhiệt độ** khi hạ cánh thẳng đứng của máy bay lai fuel cell + pin, kèm khoảng bất định; và siêu tụ giúp được tới đâu khi tính cả khối lượng của nó;
  5. tốc độ bay nên đổi thế nào **khi nguồn đã già** (tối ưu tốc độ khi nguồn còn mới thì [Ti24], [Ti23] đã có). Đã đọc trọn cả ba bài 34–36 ngày 24/12/2026 để kiểm ý này: không bài nào xét nguồn đã già. Phần mới là xét *khi nguồn đã già*: bay chậm vẫn có lợi ở mọi mức già, và *chỉ đúng khi fuel cell chạy đều, không đúng với bám tải* (mo_hinh §8.5). Lợi ích tăng từ nguồn mới sang già vừa là chắc; từ già vừa sang già thì không (§8.10).
- **Đã chốt với [Ti24] (đọc trọn 23/12/2026):** bài này có đường SOC định trước giảm gần đều trên UAV cánh bằng, nên ý "trải đều phần pin" không còn mới. Điểm 1 ở trên vẫn đứng vì phần mới là *đưa mức già đo được vào*, *so với mốc tối ưu có tính hao mòn ở ba mức già* và *trong gió đo thật*; [Ti24] không có phần nào trong ba phần đó.
