# `_rac/`: giả thuyết sai và kết quả xấu

Nơi cất các lần thử **không thành**: giả thuyết bị bác, EMS cho kết quả tệ hơn đối chứng, mô hình không khớp số liệu. Không xoá, vì đây cũng là kết quả nghiên cứu. Quy tắc đầy đủ ở [HUONG_DAN.md](../HUONG_DAN.md) mục 6.

Mỗi lần thử một thư mục `<năm-tháng-ngày>_<tên-ngắn>/`, gồm:
- script đã chạy;
- kết quả (bảng, hình);
- `GHI_CHU.md` theo mẫu dưới.

```markdown
# <tên lần thử>
- **Giả thuyết:** …
- **Cách thử:** script nào, tham số nào, link lần chạy GitHub Actions
- **Kết quả:** … (số cụ thể)
- **Vì sao cho là sai / xấu:** …
- **Còn dùng lại được gì:** …
```

Code ở đây không được kiểm tra tự động và không được import từ `uavsim/`, `scripts/`, `tests/`.
