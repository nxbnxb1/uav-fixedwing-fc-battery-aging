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

## Kết quả chính đến nay (v1.1, 23/12/2026)

**Nói ngắn gọn:** nguồn đã già thì cho fuel cell chạy đều một mức, để pin gánh gió giật, và bay chậm lại. Trước khi bay, đo dung lượng và điện trở pin; trời lạnh thì giữ ấm pin. Thay pin theo điện trở chứ không theo dung lượng; fuel cell dùng được tới khi mất khoảng 30% công suất. Siêu tụ gần như không đáng lắp trên máy bay này.

1. **Đã già thì bay thế nào:** cho fuel cell giữ một mức công suất không đổi suốt chuyến, kể cả lúc cất và hạ cánh; chỉnh lại mỗi 30 phút, lần cuối khi còn 10 phút. Pin gánh phần còn lại và cạn đều tới 35% lúc bắt đầu hạ cánh. Điện áp dự kiến lúc cất hoặc hạ cánh sát ngưỡng thì cho fuel cell phát hết sức ở các pha đó. Ở 15 °C, cách này ngang mốc tối ưu khi nguồn mới và già vừa, đắt hơn 6% khi già (9% nếu fuel cell già nhanh hơn khi chạy). Nếu đổi tải hại fuel cell gấp 14 lần mức danh nghĩa thì nó vẫn chỉ đắt hơn mốc 2–5%, còn bám tải đắt gấp 2–6 lần. Bay chậm lại càng già càng lợi: già mà bay 19 m/s thì đi được lâu ngang mới mà bay 21 m/s. Trời mát hơn thì phải xem mục 3 trước.
2. **Trước mỗi chuyến đo ba thứ, mỗi thứ chặn một kiểu hỏng:** dung lượng pin (hết phần dự trữ), **điện trở pin** (sụt điện áp lúc cất, hạ cánh), công suất lớn nhất của fuel cell (hết H₂ ở chuyến dài). Thử 300 chuyến 2,5 giờ ở 5 °C với pin già ngẫu nhiên: không đo gì thì 38% số chuyến đạt; đo cả ba thì 97% số chuyến được cho bay đạt; thêm bước **suy lại điện trở từ chính lần cất cánh**, không đủ thì quay xuống ngay, thì 99%. Đổi lại phải từ chối hơn một nửa số chuyến trong điều kiện khó này.
3. **Pin già còn hạ cánh được không là do điện trở và nhiệt độ, không do dung lượng.** Nên cho bay khi điện trở pack dưới khoảng **30 mΩ ở 15 °C, 20 mΩ ở 5 °C, 13 mΩ ở −5 °C** (đo ở 25 °C bằng xung khoảng 30 s; pack mới khoảng 12). Giới hạn vật lý với hệ số danh nghĩa là 35, 25 và 17 mΩ. **Dưới 0 °C không nên bay nếu không giữ ấm hoặc bọc cách nhiệt cho pin, kể cả pin mới.** Dẫn khí thải ấm của fuel cell qua khoang pin để không khí quanh pin ấm hơn ngoài trời 10 °C thì giới hạn thêm được khoảng 5 mΩ (mới tính, chưa thử thật; khối lượng ống dẫn chưa tính).
4. **Khi nào thay** (chuyến 2 giờ, 15 °C, bay theo mục 1): fuel cell khi mất khoảng 30% công suất lớn nhất, là giới hạn của số đo hiện có chứ chưa phải mức tối ưu đã chứng minh; pin khi điện trở chạm mức ở mục 3 cho ngày lạnh nhất sẽ bay (ở 15 °C là khoảng 29 mΩ, tức mất khoảng 17% dung lượng). Với cách bay này, ngưỡng thông dụng "fuel cell sụt 10% điện áp" tốn gấp 1,7–3,5 lần (giá 6.000 USD mỗi bộ fuel cell).
5. **Siêu tụ giúp rất ít** trên máy bay này: 1–2 nhánh thì điện trở pin cho phép chỉ thêm 0–2 mΩ, đổi lại tốn thêm 6–12% H₂; 3–4 nhánh thêm 1–5 mΩ và tốn 12–21% H₂.
6. **Chỗ chưa chắc:** điện trở và dạng sụt áp của đúng pack đang dùng chưa đo; hại do đổi tải của stack hở catốt (các phép đo chênh nhau hơn 100 lần; số nào cũng cho cách bay ở mục 1 rẻ hơn bám tải, nhưng với số lớn nhất thì nó đắt hơn mốc tối ưu 31% khi nguồn còn mới); chưa tính nguy cơ stack già hỏng đột ngột.

Chi tiết ở [mo_hinh.md](mo_hinh.md) §8, hình ở [dan_y_bai_bao.md](dan_y_bai_bao.md). Kết quả trước v1.0, và giới hạn hạ cánh của v1.0, có lỗi, đã chuyển vào [_rac](_rac/).

**Khác với các nghiên cứu trước** ([tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D): phần lớn EMS cho UAV không xét lão hoá, vài bài gần đây coi lão hoá là chi phí cần giảm trong một chuyến bay. Trong các bài EMS cho UAV fuel cell + pin đã đọc, chỉ một bài (Pang 2026) cho bộ điều khiển biết mức già. Báo cáo HNEI 2009 đã thấy bằng thực nghiệm rằng để pin gánh đỉnh thì stack đã suy giảm vẫn hoàn thành nhiệm vụ. Chưa bài nào xét phải đo gì trước chuyến, chừa bao nhiêu pin, còn hạ cánh được không, hay khi nào thay linh kiện nào.

- **[HUONG_DAN.md](HUONG_DAN.md): hướng dẫn làm việc, đọc trước khi đóng góp** (mọi lựa chọn và tham số đều phải có lý do và nguồn; tham số không xác định được thì dùng siêu tham số)
- [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md): tổng quan tài liệu (chỉ gồm bài đã đọc toàn văn)
- [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md): ghi chú chi tiết từng bài
- [mo_hinh.md](mo_hinh.md): mô hình hệ thống (động học bay 3-DOF, hệ nguồn, lão hoá, môi trường) và kết quả, v1.1
- [dan_y_bai_bao.md](dan_y_bai_bao.md): dàn ý bài báo, điều nói được và chưa nói được
- [y_tuong.md](y_tuong.md): các ý tưởng đang chờ thử
- [_rac/](_rac/): giả thuyết sai và kết quả xấu, giữ lại để không thử lại lần nữa

## Code mô phỏng

Thư mục [uavsim/](uavsim/) cài đặt mo_hinh.md v1.1. Siêu tụ mặc định tắt, bật bằng `with_supercap`. Mỗi tham số trong [uavsim/params.py](uavsim/params.py) ghi nhãn và nguồn; 28 siêu tham số 🔵 được đổi cùng lúc trong phân tích độ nhạy nằm ở bảng `K` của [scripts/nc7_do_nhay.py](scripts/nc7_do_nhay.py).

| Tệp | Nội dung |
|---|---|
| `params.py` | Toàn bộ tham số và khoảng siêu tham số |
| `atmosphere.py` | Khí quyển US 1976, gió nền, rối Dryden (MIL-F-8785C) |
| `aero.py` | Polar parabol, chế độ chuẩn tĩnh 3-DOF, công suất pusher và VTOL, vế phải 3-DOF đầy đủ |
| `mission.py` | Kịch bản nhiệm vụ → hồ sơ công suất, gồm hạ cánh thẳng đứng |
| `fuelcell.py` | Đường phân cực, độ cao, H₂, lão hoá FC (đếm điều kiện vận hành) |
| `battery.py` | Pin LiHV: OCV đo, sụt áp Butler–Volmer theo dòng, nhiệt độ, mức sạc và tuổi (kiểm với cell 40 Ah mới và già), mô hình nhiệt một khối; lão hoá LCO khớp từ số đo (mặc định), Cordoba-Arenas 2015 (tuỳ chọn), Wang 2011 để kiểm chứng |
| `do_muc_gia.py` | Tự đo mức già của pin và fuel cell; tính mức pin gánh, mức chừa, điện áp dự kiến lúc cất và hạ cánh, và có nên bay (mo_hinh §5.5) |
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
python scripts/kiem_lao_hoa_fc_sieu_tu.py     # lão hoá fuel cell, siêu tụ so với số đo (§5.4, §6.1)
python scripts/nc1_chia_tai.py 1              # chia tải thế nào khi đã già; phần 1–5 (§8.4, §8.10)
python scripts/nc2_toc_do_bay.py 1            # bay nhanh hay chậm; phần 1–3 (§8.5)
python scripts/nc3_chua_pin.py 2 300          # đo gì trước chuyến, chừa bao nhiêu; phần 1–7 (§8.8)
python scripts/nc4_cat_ha_canh.py 1           # pin già có hạ cánh được không, sấy, giữ ấm, siêu tụ; phần 1–4 (§8.6)
python scripts/nc5_thay_linh_kien.py 1        # khi nào thay linh kiện nào; phần 1–4 (§8.7)
python scripts/nc6_su_co.py                   # hỏng một stack giữa chuyến (§8.9)
python scripts/nc7_do_nhay.py 300             # đổi cùng lúc 28 hệ số (§8.10)
python scripts/nc8_pin_nho_sieu_tu.py         # pin nhỏ hơn kèm siêu tụ (§8.6)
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
