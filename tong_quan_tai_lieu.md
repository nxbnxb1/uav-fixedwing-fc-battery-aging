# Tổng quan tài liệu: Chiến lược vận hành UAV cánh bằng lai PEMFC + pin khi lão hoá

*Cập nhật 12/12/2026.*

**Nguyên tắc:** Chỉ dùng tài liệu đã đọc toàn văn. Bài open access thì tự đọc. Bài không truy cập được thì nhờ tải về, ở thời điểm cần đến. Bài đọc xong thấy không liên quan thì loại.

Chi tiết từng bài (mô hình, phương trình, tham số, kết quả kèm vị trí trong bài) nằm trong [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md).

> Bản trước (dựng từ trích đoạn tìm kiếm) có nhiều sai sót. Bài 18/12/3101 thực ra không phải review. Bài 19/8/1854 không phải safe-DRL. Hai mã arXiv và hai bài PMC mô tả sai nội dung. Bản này đã sửa hết.

---

## A. Đã đọc toàn văn và DÙNG ĐƯỢC

### A1. Liên quan cao

| Mã | Tài liệu | Vì sao dùng |
|---|---|---|
| **G23** [1] | Gao Q., Lei T., Yao W., Zhang X., Zhang X. (2023). A health-aware EMS for fuel cell hybrid electric UAVs based on safe reinforcement learning. *Energy* 283:129092. [doi:10.1016/j.energy.2023.129092](https://doi.org/10.1016/j.energy.2023.129092) | **Sát đề tài nhất.** UAV cánh bằng 40 kg, FCS 8 kW + pin 80 V 20 Ah. Hàm thưởng gồm chi phí H₂, **suy giảm điện áp FC** (dạng Pei/Chen 2015) và **suy giảm dung lượng pin** (dạng Wang 2011). Giải bằng TD3 kèm bộ tối ưu an toàn (QP). So với ECMS: tổng chi phí −14,6%, chi phí suy giảm FC −18,5%. Hạn chế: chi phí lão hoá chỉ tính **trong một chuyến bay 300 s**; SOH tích luỹ **không** nằm trong state. Hệ số lão hoá lệch so với Q25, cần kiểm tra lại bài gốc. |
| **Q25** | Quintana J.A., Bordons C., Esteban S., Delgado J. (2025). Hybrid Powerplant Design and Energy Management for UAVs. *Energies* 18(12):3101. [doi:10.3390/en18123101](https://doi.org/10.3390/en18123101) | Sát nhất về nền tảng: UAV VTOL cánh bằng Mugin EV-350, 22 kg, 3×300 W PEMFC + LiPo 6S 32 Ah. Có **cả hai mô hình lão hoá kèm tham số**: FC dạng Pei (start-stop / công suất thấp / chuyển tải / công suất trung bình / công suất cao), pin dạng Arrhenius–Ah-throughput. Phát hiện quan trọng: EMS fuzzy tiết kiệm H₂ nhất nhưng làm **FC suy giảm nhiều nhất** (Fig. 18), tức có đánh đổi giữa kinh tế và lão hoá. EMS **không** dùng SOH làm đầu vào. |
| **M24** | Mus J. et al. (2024). A review of the impact of ambient conditions and degradation in hybrid fuel cell powered UAVs. *J. Power Sources* 624:235571. [doi:10.1016/j.jpowsour.2024.235571](https://doi.org/10.1016/j.jpowsour.2024.235571) | Review tập trung vào **UAV cánh bằng** dùng PEMFC open-cathode. Liệt kê 13 nghiên cứu định cỡ FC/pin cho UAV cánh bằng, **không nghiên cứu nào** đưa lão hoá hay điều kiện môi trường vào. Mục 5 kêu gọi trực tiếp "health-aware EMS". Dùng làm luận cứ cho khoảng trống nghiên cứu. |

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
| **M24b** | Montazeri M., Kulkarni C.S., Fink O. (2024). Prescribing Optimal Health-Aware Operation for UAM with DRL. arXiv:2404.08497 | Mẫu tốt cho **lập nhiệm vụ bằng RL có điều kiện theo sức khoẻ**: đưa embedding sức khoẻ vào state, phạt khi chạm EOD, chọn độ cao. Chỉ có pin, multirotor eVTOL. |
| **C17** | Chrétien S. et al. (2017). Post-Prognostics Decision for Optimizing the Commitment of FC Systems. arXiv:1710.08812 | Ý tưởng phân bổ tải theo RUL. Hệ đa stack tĩnh, không có pin. |

### A3. Liên quan thấp (chỉ trích dẫn khi cần một ý cụ thể)

| Mã | Tài liệu | Ý dùng được |
|---|---|---|
| S21 | Sharma P., Atkins E. (2021). Prognostics-Informed Battery Reconfiguration in a Multi-Battery sUAS. arXiv:2103.01883 | Chọn nguồn theo lớp sức khoẻ bằng MDP |
| K26b | Kim J. et al. (2026). Motion-Specific Battery Health Assessment for Quadrotors. arXiv:2603.12791 | Dòng quá độ (chứ không chỉ năng lượng tiêu thụ) làm pin lão hoá nhanh hơn, là luận cứ cho việc làm trơn dòng pin |
| A24 | Alcibar J. et al. (2024). Hybrid Probabilistic Battery Health Management for Inspection Drones. arXiv:2405.00055 | Giám sát sức khoẻ pin có ước lượng bất định |
| G16 | Goebel K., Saha B. Prognostics Applied to Electric Propulsion UAV. NASA NTRS 20160009528 | Dự báo EOD trực tuyến bằng particle filter trên UAV cánh bằng Edge 540T |
| B19 [2] | Boukoberine M.N., Zhou Z., Benbouzid M. (2019). A critical review on UAV power supply and energy management. *Applied Energy* 255:113823 | Nền tảng về kiến trúc FC/pin cho UAV. Gần như không nói gì về lão hoá, tức "tuổi thọ là mục tiêu được nêu nhưng chưa được giải quyết" |
| S25 | Sperlì C. et al. (2025). HUMS for UAV hybrid power system using digital twin and AI. PHM Society 2025 | Đúng nền tảng UAV PV + pin + FC, nhưng chỉ chẩn đoán lỗi, không có EMS theo lão hoá |

## B. Đã đọc toàn văn và LOẠI (không liên quan hoặc chất lượng kém)

| Tài liệu | Lý do loại |
|---|---|
| Ji Y. et al. (2026). *Energies* 19(8):1854 | Multirotor, không có mô hình lão hoá, nhưng vẫn khẳng định giảm suy giảm |
| Pourrahmani H. et al. (2022). *Batteries* 8(7):73 | EMS ngưỡng đơn giản, không có lão hoá, nhiều lỗi vật lý (255 cell ở 24 V, định nghĩa C-rate sai) |
| Rakhtala Rostami S.M. et al. (2024). *Sci. Rep.* 14:30917 | Xe ô tô, không có mô hình lão hoá dù khẳng định tăng tuổi thọ |
| Salem N.M. et al. (2024). *Sci. Rep.* 14:27475 | Chỉ ước lượng tham số mô hình PEMFC, không có EMS |
| [3] Boukoberine M.N. et al. (2021). *Energy Conv. Manag.* 236:113987 | Quadcopter, không có mô hình lão hoá. Số liệu mâu thuẫn: FC chạy 800 W trong khi công suất liên tục tối đa chỉ 650 W; profile tải lấy từ drone khác |

## C. CHƯA ĐỌC: cần tải (số thứ tự = tên file trong thư mục `papers/`; thư mục này chỉ nằm trên máy, không đẩy lên GitHub)

Đã nhận và đọc: [1] Gao 2023, [2] Boukoberine 2019, [3] Boukoberine 2021.

| Số | Tài liệu | Truy cập | Lý do cần |
|---|---|---|---|
| 4 | Pan L. et al. (2024). Design of ECMS for Hydrogen UAV. *J. Taiyuan Univ. Technol.* 55(4):670. doi:10.16355/j.tyut.1007-9432.20230090 | **Không tìm được** (12/12/2026): web tạp chí không trả lời, bạn cũng không tìm thấy. **Tạm bỏ**; giữ nguyên số 4 để các số sau không bị lệch | UAV cánh bằng + ECMS. Theo abstract thì không có mô hình lão hoá tường minh |
| 5 | Yue M., Jemei S., Gouriveau R., Zerhouni N. (2018). Developing a health-conscious EMS based on prognostics for a battery/FC HEV. IEEE VPPC. https://hal.science/hal-02130789 | Miễn phí trên HAL | EMS dựa trên prognostics cho cả FC và pin |
| 6 | Deng Z. et al. (2026). A Physics-Guided Adaptive Frequency-Decoupling EMS for Multi-Source UAVs. *GEIT* 100465. doi:10.1016/j.geits.2026.100465 | Gold OA | SAC với reward có suy giảm PEMFC |
| 7 | Boukoberine M.N. et al. (2022). IEEE Trans. Energy Conversion. doi:10.1109/TEC.2022.3152351 | Trả phí | Ưu tiên thấp: bài [3] cùng nhóm tác giả không có lão hoá |
| 8 | Chen H., Pei P., Song M. (2015). Lifetime prediction and the economic lifetime of PEMFCs. *Applied Energy* 142:154. doi:10.1016/j.apenergy.2014.12.062 | Trả phí | Nguồn trực tiếp của hệ số lão hoá FC trong G23. Cần để giải quyết chỗ lệch với Q25 |
| 9 | Pei P., Chang Q., Tang T. (2008). A quick evaluating method for automotive fuel cell lifetime. *IJHE* 33(14):3829. doi:10.1016/j.ijhydene.2008.04.048 | Trả phí | Bài gốc của mô hình lão hoá FC |
| 10 | Wang J. et al. (2011). Cycle-life model for graphite-LiFePO₄ cells. *J. Power Sources* 196:3942. doi:10.1016/j.jpowsour.2010.11.134 | Trả phí | Bài gốc của mô hình lão hoá pin. Hệ số Ea là 307,3 trong G23 nhưng 370,3 trong Q25 |

Không truy cập được và chưa xác minh được danh tính bài: Çınar H., Tunçel S., *J. Aviation* (DergiPark), doi:10.30518/jav.2025203. Luận văn Mathers S. (Univ. Oklahoma, 2026) bị hạn chế truy cập.

## D. Khoảng trống nghiên cứu (rút từ các bài đã đọc toàn văn)

1. **Chưa có EMS nào cho UAV cánh bằng dùng SOH tích luỹ của cả FC lẫn pin trong vòng lặp điều khiển.** Q25 có mô hình lão hoá cho cả hai nguồn nhưng chỉ dùng làm chỉ số đánh giá. G23 đưa chi phí lão hoá của cả hai nguồn vào reward, nhưng chỉ tính trong một chuyến bay; SOH không có trong state, nên chính sách không đổi khi hệ đã lão hoá. B19 (2019) cho thấy vấn đề lão hoá hầu như chưa được đề cập. M24 (§5) và A25 (§4.3, §5) đều xác nhận đây là khoảng trống.
2. **Có đánh đổi giữa tiết kiệm H₂ và lão hoá FC** (Q25, Fig. 18; F16). EMS cần trọng số thích nghi theo SOH và theo mục tiêu nhiệm vụ.
3. **Lão hoá phụ thuộc lẫn nhau giữa FC và pin** (A25 §5): làm trơn công suất FC sẽ đẩy dòng quá độ sang pin, mà dòng quá độ làm pin lão hoá nhanh (K26b). Chưa bài nào tối ưu đồng thời hai chi phí lão hoá này.
4. **Thích nghi nhiệm vụ và quỹ đạo theo SOH** cho UAV hydro chưa có nghiên cứu nào (C25). Mẫu RL có điều kiện theo sức khoẻ (M24b) mới chỉ làm cho pin trên multirotor.
5. **Điều kiện môi trường** (độ cao, độ ẩm, nhiệt độ) làm PEMFC open-cathode của UAV cánh bằng suy giảm mạnh (M24, Bảng 3–4), nhưng chưa được đưa vào EMS.
6. **Thiếu kiểm chứng thực nghiệm**: các bài đã đọc đều chỉ mô phỏng, trừ L22 có HIL trên mặt đất.
