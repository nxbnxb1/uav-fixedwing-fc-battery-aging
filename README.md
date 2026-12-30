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
- Máy bay Mugin EV-350 theo Quintana 2025: 22 kg, cất hạ cánh thẳng đứng, 3 stack fuel cell hở catốt 300 W, pin LiPo cao áp (LiHV) 730 Wh. Quintana dùng pack 6S 32 Ah; đề tài đề xuất pack 12S 16 Ah cùng năng lượng vì động cơ đẩy cần 10–12S.
- **Siêu tụ** Maxwell BCAP0350, chuỗi 10 cell qua DC/DC, là phương án so sánh: máy bay gốc không có. Phần cất, hạ cánh so cả hai cấu hình có và không có siêu tụ, tính cả khối lượng thêm; các phần khác chạy không có siêu tụ ([mo_hinh.md](mo_hinh.md) §5.4, §8.6).
- Lão hoá phải đúng loại linh kiện (toán, thực nghiệm, kết quả thực nghiệm); giá linh kiện có nguồn ([mo_hinh.md](mo_hinh.md) §6, §8.3).
- Chỉ làm mô phỏng.
- Mọi lựa chọn và tham số phải có lý do và nguồn ([HUONG_DAN.md](HUONG_DAN.md)).

## Kết quả chính đến nay (v1.3, 30/12/2026)

**Nói ngắn gọn** (định nghĩa đạt, hỏng và cách tính tiền ở đầu [mo_hinh.md](mo_hinh.md) §8.4)**:** nguồn đã già thì bay chậm lại (19 m/s) và cho fuel cell chạy đều; trước chuyến phải đo điện trở pin; thay linh kiện khi máy bay không còn bay nổi nhiệm vụ, không theo ngưỡng cố định; cất cả cụm nguồn ở 10–20 °C.

Các số tính cho chuyến 2 giờ, 19 m/s, 15 °C, cất kho 25 °C, mỗi ngày một chuyến, trừ khi ghi khác. Điện trở ghi cho **pack 12S 16 Ah**, trong ngoặc là pack 6S 32 Ah như trong mã nguồn.

1. **Già dần theo tháng, chưa thay gì:** ba cụm fuel cell cấp được 794 W lúc mới, 680 W sau 12 tháng, 573 W sau 24 tháng, 475 W sau 35 tháng. Không còn bay nổi 21 m/s từ tháng 30, 19 m/s từ tháng 35.
2. **Đã già thì bay thế nào:** fuel cell không được kéo dưới 24 V nên khi già chỉ cấp khoảng 500 W. Ở 21 m/s không cách chia tải nào bay nổi 2 giờ, ở 19 m/s thì được nhưng sát giới hạn điện áp. Cho fuel cell chạy đều rẻ hơn bám tải 50% mỗi chuyến khi nguồn mới, 14% khi đã già; tính cả vòng đời là 16% mỗi năm.
3. **Trước chuyến đo gì:** điện trở pin là quan trọng nhất. Ở 5 °C, bỏ nó thì 46% số chuyến được cho bay bị hỏng; đo đủ thì 1 trong 108. Không suy được điện trở từ dung lượng.
4. **Pin già còn bay được không** là do điện trở và nhiệt độ. Mức cho phép, fuel cell đã già – còn mới: **96–103 mΩ ở 15 °C (24–26), 66–75 ở 5 °C (17–19), 43–53 ở −5 °C (11–13)**; pack mới lấy 48 (12). Lặng gió, hạ cánh một lần.
5. **Khi nào thay:** pin sau khoảng 2,7 năm, fuel cell sau khoảng 3,6 năm, khi ba cụm còn khoảng 420 W. Bay 21 m/s thì mỗi năm đắt hơn 34%. Theo các ngưỡng thông dụng thì đắt gấp 1,6–3,5 lần (giá fuel cell 6.000 USD).
6. **Siêu tụ (hai trường hợp có và không):** đắt hơn 11% mỗi năm ở 15 °C, hoà vốn ở 5 °C, rẻ hơn 15–19% ở 0 °C (hai nhánh). **Sấy pin trước khi bay rẻ hơn siêu tụ ở mọi nhiệt độ đã thử** (rẻ hơn không làm gì 11% ở 5 °C, 29% ở 0 °C).
7. **Cất kho:** cất ở 15 °C rẻ hơn ở 25 °C khoảng 18% mỗi năm, hoặc chỉ 3% nếu fuel cell không già nhanh hơn khi nóng (chưa có số đo). Trên 30 °C thì đắt hơn. Không cất pin đầy.
8. **Chỗ chưa chắc nhất: điện trở của pack mới.** Nếu là 80 mΩ (20) thay vì 48 (12) thì chỉ bay được khoảng 5 tháng trước khi phải thay pin, thay vì 35. Tất cả là mô phỏng.

Chi tiết ở [mo_hinh.md](mo_hinh.md) §8, hình ở [dan_y_bai_bao.md](dan_y_bai_bao.md). Những điều v1.0 viết sai được liệt kê ở [mo_hinh.md](mo_hinh.md) §8.11; kết quả trước v1.0, và giới hạn hạ cánh của v1.0, có lỗi, đã chuyển vào [_rac](_rac/).

**Khác với các nghiên cứu trước** ([tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D): phần lớn EMS cho UAV không xét lão hoá, vài bài gần đây coi lão hoá là chi phí cần giảm trong một chuyến bay. Trong các bài EMS cho UAV fuel cell + pin đã đọc, chỉ một bài (Pang 2026) cho bộ điều khiển biết mức già. Báo cáo HNEI 2009 đã thấy bằng thực nghiệm rằng để pin gánh đỉnh thì stack đã suy giảm vẫn hoàn thành nhiệm vụ. Trong các bài đó, chưa bài nào xét phải đo gì trước chuyến, chừa bao nhiêu pin theo mức già và nhiệt độ, còn hạ cánh được không, hay khi nào thay linh kiện nào.

- **[HUONG_DAN.md](HUONG_DAN.md): hướng dẫn làm việc, đọc trước khi đóng góp** (mọi lựa chọn và tham số đều phải có lý do và nguồn; tham số không xác định được thì dùng siêu tham số)
- [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md): tổng quan tài liệu (chỉ gồm bài đã đọc toàn văn)
- [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md): ghi chú chi tiết từng bài
- [mo_hinh.md](mo_hinh.md): mô hình hệ thống (động học bay 3-DOF, hệ nguồn, lão hoá, môi trường) và kết quả, v1.3
- [dan_y_bai_bao.md](dan_y_bai_bao.md): dàn ý bài báo, điều nói được và chưa nói được
- [y_tuong.md](y_tuong.md): các ý tưởng đang chờ thử
- [_rac/](_rac/): giả thuyết sai và kết quả xấu, giữ lại để không thử lại lần nữa

## Code mô phỏng

Từ v1.2, nghiên cứu nào không tự đặt tốc độ thì bay 19 m/s; đổi bằng biến môi trường `V_BAY`.

Thư mục [uavsim/](uavsim/) cài đặt mo_hinh.md v1.3. Siêu tụ mặc định tắt, bật bằng `with_supercap`. Mỗi tham số trong [uavsim/params.py](uavsim/params.py) ghi nhãn và nguồn; 32 siêu tham số 🔵 được đổi cùng lúc trong phân tích độ nhạy nằm ở bảng `K` của [scripts/nc7_do_nhay.py](scripts/nc7_do_nhay.py).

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
