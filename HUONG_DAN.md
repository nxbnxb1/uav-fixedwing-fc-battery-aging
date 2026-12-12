# Hướng dẫn làm việc trên repo

Áp dụng cho **mọi người** làm việc trên repo này, gồm cả người và trợ lý AI.

## 1. Nguyên tắc cốt lõi: mọi lựa chọn đều phải có lý do

Mọi lựa chọn trong nghiên cứu phải ghi rõ **lý do** và **nguồn**, đặc biệt là:
- dạng mô hình (phương trình, mức chi tiết, giả thiết đơn giản hoá);
- **giá trị tham số**;
- phương pháp (thuật toán EMS, cách kiểm chứng, chỉ số đánh giá);
- kịch bản mô phỏng (nhiệm vụ bay, điều kiện môi trường).

**Không chọn bừa.** Một giá trị không có lý do thì không được đưa vào mô hình.

## 2. Phân loại tham số

Mỗi tham số trong [mo_hinh.md](mo_hinh.md) và trong code phải được gắn đúng **một** nhãn:

| Nhãn | Ý nghĩa | Bắt buộc ghi kèm |
|---|---|---|
| 🟢 **Có nguồn** | Lấy trực tiếp từ tài liệu đã đọc toàn văn | Tài liệu + vị trí (Sec./Table/Fig./Eq.) |
| 🟡 **Suy ra** | Tính hoặc hiệu chỉnh từ số liệu, phương trình có nguồn | Nguồn đầu vào + cách tính (công thức, các bước) |
| 🔵 **Siêu tham số** | Không xác định được một giá trị duy nhất có căn cứ | **Khoảng giá trị** + nguồn cho từng đầu khoảng + kế hoạch khảo sát |

**Siêu tham số** (🔵) dùng khi tài liệu chỉ cho một khoảng, hoặc các nguồn mâu thuẫn mà chưa giải quyết được:
- Khoảng giá trị **cũng phải có nguồn**, không được tự đặt khoảng.
- Phải khảo sát: phân tích độ nhạy (quét khoảng, Monte Carlo, hoặc đánh giá ở các đầu khoảng), và báo cáo kết luận có thay đổi theo tham số đó hay không.
- Nếu chạy với một giá trị danh nghĩa, phải ghi lý do chọn giá trị đó trong khoảng (ví dụ: trung vị các nguồn, giá trị của nền tảng gần nhất).

**Không** có nhãn "giả định" trống. Nếu chưa có nguồn thì đi tìm nghiên cứu (mục 3). Tạm thời đánh dấu ⚪ **chưa xử lý** để không bị quên; ⚪ không được xuất hiện trong kết quả cuối.

## 3. Quy tắc dùng tài liệu tham khảo

1. Chỉ dùng tài liệu **đã đọc hiểu toàn văn**. Abstract hay trích đoạn tìm kiếm không đủ.
2. Tài liệu open access: tự tìm và tự đọc.
3. Tài liệu trả phí hoặc không truy cập được: nhờ người phụ trách tải về, **vào lúc cần đến**, gửi kèm tên bài và DOI.
4. Đọc xong thấy không liên quan thì **không dùng**, không cố trích dẫn.
5. Ghi lại khi đọc:
   - Tổng quan: [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md)
   - Ghi chú chi tiết kèm vị trí số liệu: [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md)
6. Ghi rõ các chỗ mâu thuẫn hoặc lỗi trong bài (số liệu lệch, lỗi đánh máy, đơn vị sai) thay vì lặng lẽ chọn một bên.

## 4. Tệp PDF

- PDF để trong thư mục `papers/`, đặt tên theo số thứ tự (`1.pdf`, `2.pdf`, …). Số thứ tự trùng với danh sách trong `tong_quan_tai_lieu.md`.
- **Không đẩy PDF lên repo**, vì repo public và PDF có bản quyền. `.gitignore` đã chặn sẵn.

## 5. Quy ước Git

- Viết **tiếng Việt có dấu**: commit, README, mô tả, issue, PR.
- Luôn `git pull --rebase` trước khi `git push`, vì có nhiều người cùng làm.
- **Không force-push.**
- Mỗi commit một thay đổi có ý nghĩa, mô tả rõ thay đổi gì.
