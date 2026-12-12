# Ghi chú đọc toàn văn

Mỗi mục ghi lại nội dung đã kiểm tra trong bài đầy đủ. Số liệu đi kèm vị trí trong bài (Sec./Table/Fig./Eq.). Mã bài trùng với mã trong [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md).

---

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
