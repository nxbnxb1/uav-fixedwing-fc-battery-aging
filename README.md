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
- Máy bay Mugin EV-350 theo Quintana 2025: 22 kg, cất hạ cánh thẳng đứng, 3 stack fuel cell 300 W, pin LiPo 6S 32 Ah.
- Thêm **siêu tụ** Maxwell BCAP0350, chuỗi 10 cell qua DC/DC, để cắt đỉnh công suất lúc cất cánh. Máy bay gốc không có siêu tụ, nên mọi kết quả so cả hai cấu hình có và không có siêu tụ ([mo_hinh.md](mo_hinh.md) §5.4).
- Lão hoá phải đúng loại linh kiện (toán, thực nghiệm, kết quả thực nghiệm); giá linh kiện có nguồn ([mo_hinh.md](mo_hinh.md) §8.9–8.10).
- Chỉ làm mô phỏng.
- Mọi lựa chọn và tham số phải có lý do và nguồn ([HUONG_DAN.md](HUONG_DAN.md)).

**Khác với các nghiên cứu trước** ([tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D): các EMS UAV đã có hoặc bỏ qua lão hoá, hoặc chỉ coi lão hoá là chi phí cần giảm trong một chuyến bay. Trong các bài UAV đã đọc, chỉ một bài (Pang 2026) có kịch bản nguồn già, và bài đó chưa xét chuyến còn bay được không, chừa bao nhiêu pin, hay khi nào thay linh kiện.

- **[HUONG_DAN.md](HUONG_DAN.md): hướng dẫn làm việc, đọc trước khi đóng góp** (mọi lựa chọn và tham số đều phải có lý do và nguồn; tham số không xác định được thì dùng siêu tham số)
- [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md): tổng quan tài liệu (chỉ gồm bài đã đọc toàn văn)
- [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md): ghi chú chi tiết từng bài
- [mo_hinh.md](mo_hinh.md): mô hình hệ thống (động học bay 3-DOF, hệ nguồn, lão hoá, môi trường), v0.18
- [dan_y_bai_bao.md](dan_y_bai_bao.md): dàn ý bài báo, điều nói được và chưa nói được
- [y_tuong.md](y_tuong.md): các ý tưởng đang chờ thử
- [_rac/](_rac/): giả thuyết sai và kết quả xấu, giữ lại để không thử lại lần nữa

## Code mô phỏng

Thư mục [uavsim/](uavsim/) cài đặt mo_hinh.md v0.18. Siêu tụ mặc định tắt, bật bằng `with_supercap`. Mỗi tham số trong [uavsim/params.py](uavsim/params.py) ghi nhãn và nguồn; siêu tham số 🔵 nằm trong `HYPER`.

| Tệp | Nội dung |
|---|---|
| `params.py` | Toàn bộ tham số và khoảng siêu tham số |
| `atmosphere.py` | Khí quyển US 1976, gió nền, rối Dryden (MIL-F-8785C) |
| `aero.py` | Polar parabol, chế độ chuẩn tĩnh 3-DOF, công suất pusher và VTOL, vế phải 3-DOF đầy đủ |
| `mission.py` | Kịch bản nhiệm vụ Q25 → profile công suất |
| `fuelcell.py` | Đường phân cực, độ cao, H₂, lão hoá FC (đếm điều kiện vận hành) |
| `battery.py` | Pin R-int với R(T), mô hình nhiệt một khối; lão hoá LCO khớp từ số đo (mặc định), Cordoba-Arenas 2015 (tuỳ chọn), Wang 2011 để kiểm chứng |
| `do_muc_gia.py` | Tự đo mức già của pin và fuel cell, đặt mức pin chừa lại (mo_hinh §8.18) |
| `gio.py` | Bay ngang trong gió giật và gió đứng, bộ điều khiển TECS của PX4 (mo_hinh §7.1) |
| `supercap.py` | Siêu tụ BCAP0350 qua DC/DC: điện, nhiệt, lão hoá Kovaltchouk 2015 |
| `ems.py` | Bám tải, công suất hằng, và `ChiaTai`: pin gánh một phần tải (§8.14) và "FC êm" (§8.16) |
| `sim.py` | Mô phỏng một nhiệm vụ và vòng đời nhiều nhiệm vụ có phản hồi lão hoá |

Chạy:

```bash
pip install -r requirements.txt
python -m pytest tests                 # kiểm tra mô hình khớp các số trong mo_hinh.md
python scripts/kiem_chung_q25.py       # tái tạo Q25 Fig. 5, kiểm tra H₂, nhiệm vụ 3 h
python scripts/do_nhay_mot_bien.py 2   # độ nhạy một biến cho mọi siêu tham số (hành trình 2 h)
python scripts/nhiet_pin.py            # nhiệt độ pack và ảnh hưởng lên lão hoá pin (mo_hinh §8.7)
python scripts/bay_thu_lao_hoa.py      # bay thử ở các mức lão hoá cho sẵn của FC và pin (mo_hinh §8.8)
python scripts/co_sieu_tu.py           # cỡ siêu tụ khi cắt đỉnh lúc cất cánh (mo_hinh §5.4)
python scripts/so_sanh_sieu_tu.py      # bay thử có và không có siêu tụ (mo_hinh §8.11)
python scripts/khop_lao_hoa_pin.py      # khớp mô hình lão hoá pin LCO với số đo (mo_hinh §6.3)
python scripts/tuoi_tho_pin.py          # tuổi thọ pin khi bay UAV (mo_hinh §8.12)
python scripts/kiem_lao_hoa_fc_sieu_tu.py   # so lão hoá FC và siêu tụ với số đo (mo_hinh §8.9)
python scripts/khi_nao_thay.py          # ước lượng khi nào thay linh kiện nào, chi phí mỗi năm (mo_hinh §8.13)
python scripts/dieu_khien_theo_muc_gia.py # so ba cách chia tải khi nguồn đã già (mo_hinh §8.14; khoảng 3 phút)
python scripts/bay_trong_gio.py         # bay trong gió đo thật và Dryden, ba cách chia tải (mo_hinh §8.16)
python scripts/tu_do_muc_gia.py 1       # tự đo mức già trước mỗi chuyến, có sai số cảm biến; phần 1 đến 6 (mo_hinh §8.18, §8.20)
python scripts/do_chac.py 1             # kết luận có đứng vững không: 1 tham số | 2 độ dài chuyến | 3 nhiệt độ (mo_hinh §8.19)
python scripts/ban_do_cat_canh.py       # pin già thì bay luôn, sấy, dùng siêu tụ hay thay (mo_hinh §8.21)
python scripts/fc_gia_cham_dan.py 96     # FC già chậm dần thì có nên bám tải không (mo_hinh §8.22)
python scripts/so_voi_toi_uu.py          # so với quy hoạch động biết trước tải (mo_hinh §8.23)
python scripts/ve_hinh.py                # vẽ các hình chính của bài báo (dan_y_bai_bao.md)
python scripts/thu_sieu_tu.py           # siêu tụ ở nhiều cách dùng (mo_hinh §8.17)
python scripts/rut_du_lieu_gio.py RAAVEN   # rút lại chuỗi gió đo thật: RAAVEN | BLUECAT5 (chạy trên Actions)
python scripts/lich_thay_linh_kien.py   # lịch thay linh kiện rẻ nhất mà vẫn bay được (mo_hinh §8.15)
python scripts/rut_du_lieu_pin.py calce # rút lại số liệu từ dữ liệu gốc: calce | polito | pln | pl (tải tới 1 GB, chạy trên Actions)
```

Không cần chạy trên máy riêng: mỗi lần đẩy code GitHub Actions tự chạy "Kiểm tra mô hình"; muốn chạy một script bất kỳ thì vào tab Actions → "Chạy thí nghiệm".

Ví dụ dùng:

```python
from uavsim import Params, Scenario, build_profile, System, run_mission, run_lifetime, ems
p = Params().with_(**{"fca.chg_mode": "kW", "bat.R0": 0.023})   # đổi siêu tham số
prof = build_profile(p, Scenario(h_cruise=200, u20=7.7))         # 200 m AGL, rối nhẹ
out, tom_tat = run_mission(System(p), prof, ems.LoadFollowing())

from uavsim import with_supercap
p2 = with_supercap(Params(), 2, C_lim=4.0)                       # siêu tụ 10S2P, giữ pin dưới 4C
out2, tom_tat2 = run_mission(System(p2), build_profile(p2, Scenario()), ems.LoadFollowing())
```

Kết quả chạy lưu trong [ket_qua/](ket_qua/).

PDF có bản quyền không được đưa vào repo này.
