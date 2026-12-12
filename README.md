# UAV cánh bằng lai PEMFC + pin: chiến lược vận hành khi lão hoá

Nghiên cứu chiến lược quản lý năng lượng / vận hành cho UAV cánh bằng dùng fuel cell + pin khi cả hai nguồn bị lão hoá.

- **[HUONG_DAN.md](HUONG_DAN.md): hướng dẫn làm việc, đọc trước khi đóng góp** (mọi lựa chọn và tham số đều phải có lý do và nguồn; tham số không xác định được thì dùng siêu tham số)
- [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md): tổng quan tài liệu (chỉ gồm bài đã đọc toàn văn)
- [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md): ghi chú chi tiết từng bài
- [mo_hinh.md](mo_hinh.md): mô hình hệ thống (động học bay 3-DOF, hệ nguồn, lão hoá, môi trường), v0.3

## Code mô phỏng

Thư mục [uavsim/](uavsim/) cài đặt đúng mo_hinh.md v0.3. Mỗi tham số trong [uavsim/params.py](uavsim/params.py) ghi nhãn và nguồn; siêu tham số 🔵 nằm trong `HYPER`.

| Tệp | Nội dung |
|---|---|
| `params.py` | Toàn bộ tham số và khoảng siêu tham số |
| `atmosphere.py` | Khí quyển US 1976, gió nền, rối Dryden (MIL-F-8785C) |
| `aero.py` | Polar parabol, chế độ chuẩn tĩnh 3-DOF, công suất pusher và VTOL, vế phải 3-DOF đầy đủ |
| `mission.py` | Kịch bản nhiệm vụ Q25 → profile công suất |
| `fuelcell.py` | Đường phân cực, độ cao, H₂, lão hoá FC (đếm điều kiện vận hành) |
| `battery.py` | Pin R-int với R(T), mô hình nhiệt một khối, lão hoá Cordoba-Arenas 2015 theo nhiệt độ tương đương; Wang 2011 để kiểm chứng |
| `ems.py` | EMS cơ sở (bám tải, công suất hằng). EMS nghiên cứu sẽ thêm sau |
| `sim.py` | Mô phỏng một nhiệm vụ và vòng đời nhiều nhiệm vụ có phản hồi lão hoá |

Chạy:

```bash
pip install -r requirements.txt
python -m pytest tests                 # kiểm tra mô hình khớp các số trong mo_hinh.md
python scripts/kiem_chung_q25.py       # tái tạo Q25 Fig. 5, kiểm tra H₂, nhiệm vụ 3 h
python scripts/do_nhay_mot_bien.py 2   # độ nhạy một biến cho mọi siêu tham số (hành trình 2 h)
python scripts/nhiet_pin.py            # nhiệt độ pack và ảnh hưởng lên lão hoá pin (mo_hinh §8.7)
```

Ví dụ dùng:

```python
from uavsim import Params, Scenario, build_profile, System, run_mission, run_lifetime, ems
p = Params().with_(**{"fca.chg_mode": "kW", "bat.R0": 0.023})   # đổi siêu tham số
prof = build_profile(p, Scenario(h_cruise=200, u20=7.7))         # 200 m AGL, rối nhẹ
out, tom_tat = run_mission(System(p), prof, ems.LoadFollowing())
```

Kết quả chạy lưu trong [ket_qua/](ket_qua/).

PDF có bản quyền không được đưa vào repo này.
