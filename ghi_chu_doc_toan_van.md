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
