# UAV cánh bằng lai PEMFC + pin: chiến lược vận hành khi lão hoá

Nghiên cứu chiến lược quản lý năng lượng / vận hành cho UAV cánh bằng dùng fuel cell + pin khi cả hai nguồn bị lão hoá.

## Mục đích nghiên cứu

**Câu hỏi chính: khi fuel cell, pin và siêu tụ đã lão hoá thì nên vận hành UAV như thế nào, và khi nào nên thay linh kiện nào?**

Mục đích chính **không phải** làm chậm lão hoá. Lão hoá là điều kiện đầu vào: hệ nguồn ở một mức sức khoẻ nào đó (fuel cell sụt bao nhiêu µV/cell, pin mất bao nhiêu dung lượng và tăng bao nhiêu điện trở), và nghiên cứu tìm cách vận hành phù hợp với mức đó.

Câu hỏi cụ thể:
1. Lão hoá làm thay đổi những gì khi vận hành: công suất tối đa của fuel cell, lượng H₂ tiêu thụ, sụt áp và nhiệt của pin, mức pin thấp nhất, thời gian bay, khả năng hoàn thành từng pha (cất cánh thẳng đứng, hành trình, hạ cánh)?
2. Ở mỗi mức lão hoá, nên chia công suất giữa fuel cell và pin thế nào, và nên đặt các giới hạn vận hành (dự trữ pin cho hạ cánh, ngưỡng mức pin, tốc độ thay đổi công suất fuel cell) ra sao?
3. Chiến lược vận hành có cần đổi theo mức lão hoá không, hay một chiến lược cố định vẫn đủ? Nếu cần đổi, đổi ở ngưỡng nào?
4. Khi đã lão hoá, nhiệm vụ nào còn làm được (thời gian hành trình, độ cao, ngày nóng, gió) và nhiệm vụ nào phải rút ngắn?

5. Fuel cell, pin và siêu tụ già với tốc độ khác nhau và không thay cùng lúc: **khi nào nên thay linh kiện nào** để chi phí thấp nhất mà UAV vẫn hoàn thành nhiệm vụ?

Lão hoá thêm do chính cách vận hành gây ra vẫn được tính (mô hình lão hoá cộng dồn qua nhiều chuyến), nhưng đó là hệ quả cần theo dõi, không phải mục tiêu tối ưu chính.

**Phạm vi:**
- Máy bay Mugin EV-350 theo Quintana 2025: 22 kg, cất hạ cánh thẳng đứng, 3 stack fuel cell hở catốt 300 W, pin LiPo cao áp (LiHV) 6S 32 Ah.
- **Siêu tụ** Maxwell BCAP0350, chuỗi 10 cell qua DC/DC, là phương án so sánh: máy bay gốc không có. Phần cất, hạ cánh so cả hai cấu hình có và không có siêu tụ, tính cả khối lượng thêm; các phần khác chạy không có siêu tụ ([mo_hinh.md](mo_hinh.md) §5.4, §8.6).
- Lão hoá phải đúng loại linh kiện (toán, thực nghiệm, kết quả thực nghiệm); giá linh kiện có nguồn ([mo_hinh.md](mo_hinh.md) §6, §8.3).
- Chỉ làm mô phỏng.
- Mọi lựa chọn và tham số phải có lý do và nguồn ([HUONG_DAN.md](HUONG_DAN.md)).

## Kết quả chính đến nay (v1.2, 29/12/2026)

**Nói ngắn gọn:** fuel cell già thì không được kéo dưới 24 V (giới hạn của hãng), nên công suất dùng được giảm nhanh theo tuổi. **Nguồn đã già phải bay chậm lại, khoảng 19 m/s; ở 21 m/s thì không cách chia tải nào bay nổi 2 giờ.** Cho fuel cell chạy đều một mức, để pin gánh gió giật. Trước khi bay phải đo điện trở và dung lượng pin; pin càng già, trời càng lạnh thì chừa càng nhiều pin, chừa hết mức mà điện áp dự kiến vẫn thấp thì không bay. Thay fuel cell khi công suất dùng được còn khoảng 420 W, thay pin theo điện trở chứ không theo dung lượng.

Các số dưới đây tính cho chuyến 2 giờ, 19 m/s, 15 °C, trừ khi ghi khác. "Đã già" là fuel cell mất 37% công suất dùng được, pin mất 15% dung lượng.

1. **Đã già thì bay thế nào:** bay chậm lại, và cho fuel cell giữ một mức công suất không đổi suốt chuyến, chỉnh lại mỗi 30 phút; pin gánh phần còn lại và cạn đều. Điện áp dự kiến lúc cất hoặc hạ cánh sát ngưỡng thì cho fuel cell phát hết sức ở các pha đó.
   - Hành trình dài nhất của nguồn đã già: 1,77 giờ ở 21 m/s, 2,88 giờ ở 19 m/s (nguồn mới: 2,92 và 3,44 giờ). Nếu hãng cho phép xuống tới mức tự ngắt 22 V thì ở 21 m/s là 2,40 giờ; ở 19 m/s không đổi.
   - Cách chạy đều ngang mốc tối ưu khi nguồn mới và già vừa, đắt hơn 10% khi già, vì phải chừa nhiều pin hơn để hạ cánh an toàn.
   - So với bám tải thì rẻ hơn khoảng 32% khi mới, 28% khi già vừa, 11% khi già (trung vị trên mọi bộ khi đổi cùng lúc 30 hệ số). Nó không làm máy bay bay được trong nhiều trường hợp hơn bám tải.
2. **Chừa bao nhiêu pin:** 35% là đủ khi pin còn khoẻ và trời ấm. Pin già hoặc trời lạnh thì phải chừa nhiều hơn, trung bình khoảng 37% ở 15 °C, 43% ở 5 °C, 55% ở −5 °C. So với luôn chừa 35% thì an toàn như nhau mà bay được nhiều chuyến hơn hẳn (190 thay vì 114 trong 300 chuyến thử ở 5 °C). Fuel cell đã già thì chừa quá khoảng 55% không được, vì nó không giữ nổi.
3. **Trước mỗi chuyến đo gì:** mỗi phép đo chặn một kiểu hỏng. Thử chuyến 2,5 giờ ở 5 °C với nguồn già ngẫu nhiên: không đo gì thì 40% số chuyến đạt; đo cả ba thì 171/172 chuyến được cho bay đạt, nhưng phải từ chối hơn 40% số chuyến.
   - **Điện trở pin** là phép đo quan trọng nhất: bỏ nó thì chỉ 72% đạt, vì điện áp sập lúc cất hoặc hạ cánh.
   - **Dung lượng pin:** bỏ thì 90% đạt; hoặc coi pin như mới nhưng chừa thêm 15% (chuyến 2 giờ, 15 °C).
   - **Công suất dùng được của fuel cell:** bỏ thì 98% vẫn đạt, nhưng phải đo định kỳ để biết khi nào thay.
4. **Pin già còn bay được không là do điện trở và nhiệt độ, không do dung lượng.** Quy tắc cho bay cho phép điện trở pack tới khoảng **29–35 mΩ ở 15 °C, 20–26 mΩ ở 5 °C, 12–18 mΩ ở −5 °C** (fuel cell đã già – còn mới; đo ở 25 °C bằng xung khoảng 30 s; pack mới khoảng 12), **lặng gió khi cất và hạ cánh, chỉ hạ một lần**. Muốn chắc hạ được cả lần hai thì chỉ còn khoảng 20–28 / 14–20 / 9–14 mΩ. **Dưới 0 °C chỉ nên bay khi đã đo đúng pack.**
5. **Khi nào thay:**
   - **Fuel cell: khi công suất dùng được còn khoảng 420 W** trên bus (mất 47%) nếu bay 19 m/s, 510 W (mất 36%) nếu bay 21 m/s, đo sau khi chạy phục hồi; hoặc sau khoảng 5.000 giờ chạy, là giới hạn của số đo hiện có. Với một chuyến mỗi ngày là khoảng 3,6 và 2,5 năm.
   - **Bay 19 thay cho 21 m/s rẻ hơn 25% mỗi năm** (một chuyến mỗi ngày), chủ yếu vì fuel cell dùng được lâu hơn.
   - Pin: muộn nhất là khi điện trở chạm mức ở mục 4 cho ngày lạnh nhất sẽ bay; ở 15 °C thường là 28–31 mΩ.
   - Ngưỡng thông dụng "fuel cell sụt 10% điện áp" tốn gấp 1,6–3,5 lần (giá 6.000 USD mỗi bộ fuel cell). Thay hai thứ lệch nhau rẻ hơn thay cùng lúc 0–8%.
   - **Trời lạnh thì sấy pin tới 25 °C trước khi bay:** rẻ hơn 10% mỗi năm ở 0 °C, 21% ở −5 °C.
6. **Siêu tụ chỉ có ích khi fuel cell còn khoẻ mà pin đã già.** Khi đó hai nhánh (nặng thêm 1,7 kg, tốn thêm 11–13% H₂) nâng điện trở pin cho phép thêm 4–15 mΩ. Từ 10 °C trở xuống thì sấy pin trước khi bay được hơn mà không nặng thêm. **Fuel cell đã già thì siêu tụ không giúp gì.** Tính cả vòng đời thì lắp siêu tụ đắt hơn 5–15% mỗi năm ở 15 tới 0 °C, chưa kể tiền siêu tụ; ở −5 °C thì gần như ngang không lắp, và kém xa sấy pin.
7. **Hỏng một stack giữa chuyến:** nguồn đã già bay 19 m/s thì còn về được, bay 21 m/s mà hỏng từ phút 60 trở đi thì không.
8. **Chỗ chưa chắc:** tất cả là mô phỏng. Điện trở và dạng sụt áp của đúng pack đang dùng chưa đo; đổi các hệ số chưa chắc trong khoảng của chúng thì nguồn già chỉ còn bay được chuyến 2 giờ ở khoảng 20% số bộ hệ số. Hãng không nói riêng stack đã già có được chạy giữa 22 và 24 V không. Hại do đổi tải chênh nhau hơn 100 lần giữa các loại stack; trên stack hở catốt mới có một phép đo, 1,4–3 µV. Chưa tính nguy cơ stack già hỏng đột ngột, và fuel cell khởi động dưới 0 °C.

Chi tiết ở [mo_hinh.md](mo_hinh.md) §8, hình ở [dan_y_bai_bao.md](dan_y_bai_bao.md). Những điều v1.0 viết sai được liệt kê ở [mo_hinh.md](mo_hinh.md) §8.11; kết quả trước v1.0, và giới hạn hạ cánh của v1.0, có lỗi, đã chuyển vào [_rac](_rac/).

**Khác với các nghiên cứu trước** ([tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D): phần lớn EMS cho UAV không xét lão hoá, vài bài gần đây coi lão hoá là chi phí cần giảm trong một chuyến bay. Trong các bài EMS cho UAV fuel cell + pin đã đọc, chỉ một bài (Pang 2026) cho bộ điều khiển biết mức già. Báo cáo HNEI 2009 đã thấy bằng thực nghiệm rằng để pin gánh đỉnh thì stack đã suy giảm vẫn hoàn thành nhiệm vụ. Trong các bài đó, chưa bài nào xét phải đo gì trước chuyến, chừa bao nhiêu pin theo mức già và nhiệt độ, còn hạ cánh được không, hay khi nào thay linh kiện nào.

- **[HUONG_DAN.md](HUONG_DAN.md): hướng dẫn làm việc, đọc trước khi đóng góp** (mọi lựa chọn và tham số đều phải có lý do và nguồn; tham số không xác định được thì dùng siêu tham số)
- [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md): tổng quan tài liệu (chỉ gồm bài đã đọc toàn văn)
- [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md): ghi chú chi tiết từng bài
- [mo_hinh.md](mo_hinh.md): mô hình hệ thống (động học bay 3-DOF, hệ nguồn, lão hoá, môi trường) và kết quả, v1.2
- [dan_y_bai_bao.md](dan_y_bai_bao.md): dàn ý bài báo, điều nói được và chưa nói được
- [y_tuong.md](y_tuong.md): các ý tưởng đang chờ thử
- [_rac/](_rac/): giả thuyết sai và kết quả xấu, giữ lại để không thử lại lần nữa

## Code mô phỏng

Từ v1.2, nghiên cứu nào không tự đặt tốc độ thì bay 19 m/s; đổi bằng biến môi trường `V_BAY`.

Thư mục [uavsim/](uavsim/) cài đặt mo_hinh.md v1.2. Siêu tụ mặc định tắt, bật bằng `with_supercap`. Mỗi tham số trong [uavsim/params.py](uavsim/params.py) ghi nhãn và nguồn; 30 siêu tham số 🔵 được đổi cùng lúc trong phân tích độ nhạy nằm ở bảng `K` của [scripts/nc7_do_nhay.py](scripts/nc7_do_nhay.py).

| Tệp | Nội dung |
|---|---|
| `params.py` | Toàn bộ tham số và khoảng siêu tham số |
| `atmosphere.py` | Khí quyển US 1976, gió nền, rối Dryden (MIL-F-8785C) |
| `aero.py` | Polar parabol, chế độ chuẩn tĩnh 3-DOF, công suất pusher và VTOL, vế phải 3-DOF đầy đủ |
| `mission.py` | Kịch bản nhiệm vụ → hồ sơ công suất, gồm hạ cánh thẳng đứng |
| `fuelcell.py` | Đường phân cực, độ cao, H₂, lão hoá FC (đếm điều kiện vận hành) |
| `battery.py` | Pin LiHV: OCV đo, sụt áp Butler–Volmer theo dòng, nhiệt độ, mức sạc và tuổi (kiểm với cell 40 Ah mới và già), mô hình nhiệt một khối; lão hoá LCO khớp từ số đo (mặc định), Cordoba-Arenas 2015 (tuỳ chọn), Wang 2011 để kiểm chứng |
| `do_muc_gia.py` | Tự đo mức già của pin và fuel cell; tính mức pin gánh, điện áp dự kiến lúc cất và hạ cánh, hai ngưỡng cho bay (mo_hinh §5.5). Việc chọn mức chừa theo điện trở (`muc_chua`) và kiểm H₂ dự kiến nằm ở [scripts/chung.py](scripts/chung.py) |
| `chi_phi.py` | Giá và chi phí mỗi chuyến (mo_hinh §8.3) |
| `gio.py` | Bay ngang trong gió giật và gió đứng, bộ điều khiển TECS của PX4 (mo_hinh §7.1) |
| `supercap.py` | Siêu tụ BCAP0350 qua DC/DC: điện, nhiệt, lão hoá Kovaltchouk 2015 |
| `ems.py` | Các cách chia tải: bám tải, pin gánh đều, công suất không đổi, hai mức có trễ, ECMS (mo_hinh §5.5) |
| `sim.py` | Mô phỏng một nhiệm vụ và vòng đời nhiều nhiệm vụ có phản hồi lão hoá |

Chạy:

```bash
pip install -r requirements.txt
python -m pytest tests -n auto                # kiểm tra mô hình
python scripts/kiem_chung_q25.py              # tái tạo Q25 (mo_hinh §8.1)
python scripts/khop_dien_ap_pin.py            # sụt áp pin so với số đo (§5.3)
python scripts/khop_lao_hoa_pin.py            # khớp lão hoá pin (§6.3)
python scripts/doi_chieu_bai_goc_pin.py       # so với mô hình của tác giả bộ dữ liệu pin (§6.3)
python scripts/kiem_lao_hoa_fc_sieu_tu.py     # lão hoá fuel cell, siêu tụ so với số đo (§5.4, §6.1)
python scripts/nc1_chia_tai.py 1              # chia tải thế nào khi đã già; phần 1–6 (§8.4)
python scripts/nc2_toc_do_bay.py 1            # bay nhanh hay chậm; phần 1–3 (§8.5)
python scripts/nc3_chua_pin.py 2 300          # đo gì trước chuyến, chừa bao nhiêu; phần 1–4, 6–8 (§8.8)
python scripts/nc4_cat_ha_canh.py 1           # pin già có hạ cánh được không, chừa pin, sấy, giữ ấm, siêu tụ; phần 1–5 (§8.6)
python scripts/nc5_thay_linh_kien.py 1        # khi nào thay linh kiện nào; phần 1–6 (§8.7)
python scripts/nc6_su_co.py                   # hỏng một stack giữa chuyến (§8.9)
python scripts/nc7_do_nhay.py 300             # đổi cùng lúc 30 hệ số (§8.10)
python scripts/nc8_pin_nho_sieu_tu.py         # pin nhỏ hơn kèm siêu tụ (§8.6)
python scripts/nc9_tan_so_gio.py              # bỏ gió giật ngắn thì kết luận có đổi không (§8.4)
python scripts/nc10_ha_lan_hai.py 300 5       # tính sẵn cho lần hạ cánh thứ hai (§8.8e); số cuối là nhiệt độ
python scripts/nc11_gioi_han_ap.py 1         # giới hạn 24 V, 22 V của fuel cell đổi gì; phần 1, 2 (§8.5, §8.7)
python scripts/nc12_moc_thang.py             # linh kiện già tới đâu theo từng tháng, mốc nào phải thay (§8.7)
python scripts/nc14_pin_12S.py               # pack 12S 16 Ah cho cùng kết quả với 6S 32 Ah; điện trở 20 mΩ thì sao (§5.2, §9)
python scripts/kiem_bao_cao_48v.py 1        # tính lại độc lập báo cáo EV-350: bus 48 V, bốn DC/DC, giới hạn 24 V của fuel cell; phần 1–4 (§9)
python scripts/ve_hinh.py                     # vẽ các hình của bài báo
python scripts/rut_du_lieu_gio.py RAAVEN      # rút lại gió đo thật: RAAVEN | BLUECAT5 (tải dữ liệu gốc, chạy trên Actions)
python scripts/rut_du_lieu_pin.py calce       # rút lại số đo lão hoá pin: calce | polito | pln | pl
python scripts/rut_dien_ap_pin.py lihv        # rút lại số đo điện áp pin: calce | lihv
python scripts/rut_dien_tro_wg13.py papers/33.pdf   # lấy số đo điện trở pin từ hình của bài 33 (chạy ở máy có PDF)
```

Không cần chạy trên máy riêng, mọi thứ chạy trên GitHub Actions:
- **Kiểm tra mô hình** tự chạy mỗi lần đẩy code: test, và chạy lại các script nhanh rồi so với `ket_qua/`; lệch là báo lỗi.
- **Chạy thí nghiệm**: chạy một script bất kỳ.
- **Tái lập toàn bộ kết quả**: chạy lại mọi nghiên cứu `nc*.py` và so với `ket_qua/`. Phải chạy sau mỗi lần đổi `uavsim/`.

Ví dụ dùng:

```python
from uavsim import Params, Scenario, build_profile, System, run_mission, ems, with_supercap
p = Params().with_(**{"fca.chg_mode": "kW", "bat.R0": 0.023})   # đổi siêu tham số
prof = build_profile(p, Scenario(t_cruise=7200, h_cruise=100, u20=7.7))   # 2 giờ, 100 m, rối nhẹ
out, tom_tat = run_mission(System(p), prof, ems.LoadFollowing())

p2 = with_supercap(Params(), 2, C_lim=4.0)                       # siêu tụ 10S2P, giữ pin dưới 4C
out2, tom_tat2 = run_mission(System(p2), build_profile(p2, Scenario(t_cruise=7200)), ems.LoadFollowing())
```

Kết quả chạy lưu trong [ket_qua/](ket_qua/).

PDF có bản quyền không được đưa vào repo này.
