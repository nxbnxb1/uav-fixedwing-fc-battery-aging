# Hướng dẫn làm việc trên repo

Áp dụng cho **mọi người** làm việc trên repo này, gồm cả người và trợ lý AI.

## 1. Nguyên tắc cốt lõi: mọi lựa chọn đều phải có lý do

Mọi lựa chọn trong nghiên cứu phải ghi rõ **lý do** và **nguồn**, đặc biệt là:
- dạng mô hình (phương trình, mức chi tiết, giả thiết đơn giản hoá);
- **giá trị tham số**;
- phương pháp (thuật toán EMS, cách kiểm chứng, chỉ số đánh giá);
- kịch bản mô phỏng (nhiệm vụ bay, điều kiện môi trường).

**Không chọn bừa.** Một giá trị không có lý do thì không được đưa vào mô hình.

**Không tin AI, tin tài liệu tham khảo và tự tư duy.** AI thường sai ở chính những chỗ quan trọng (chọn linh kiện, cơ chế lão hoá, hệ số mô hình): bịa số, gán nhầm mô hình của loại linh kiện khác, đề xuất nghe hợp lý nhưng không có căn cứ. Vì vậy:
- "AI đề xuất" **không phải là lý do**. AI chỉ để tìm bài và gợi ý hướng; mọi kết luận phải kiểm lại bằng tài liệu gốc.
- Người làm phải **tự hiểu** lý do: giải thích được vì sao chọn, đúng trong điều kiện nào, sai ở đâu.
- Mô hình lão hoá của một linh kiện chỉ được dùng khi có đủ: **toán** (phương trình), **nghiên cứu thực nghiệm** trên đúng loại linh kiện, và **kết quả thực nghiệm** để kiểm lại.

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
- **Làm được gì thì đẩy lên ngay, không lưu ở máy riêng**: code, ghi chú, kết quả chạy. Phần đang dở thì đẩy lên nhánh riêng. Repo là nơi duy nhất mọi người theo dõi công việc; không cần nộp file hay gửi riêng.

## 6. Thử nghiệm: chạy nhiều trên GitHub Actions, kết quả xấu cho vào `_rac/`

Nghiên cứu thì phần lớn giả thuyết sẽ sai hoặc cho kết quả xấu. Đó là chuyện bình thường; điều cần là **kiểm tra nhanh, kiểm tra nhiều, và giữ lại dấu vết**.

1. **Mỗi giả thuyết một script** trong `scripts/`. Đầu file ghi rõ: giả thuyết là gì, kỳ vọng thấy gì, thấy gì thì coi là sai.
2. **Chạy bằng GitHub Actions**, không chỉ chạy trên máy riêng, để ai cũng xem lại được kết quả và chạy lại được:
   - Tab **Actions → "Chạy thí nghiệm" → Run workflow**: điền nhánh, tên script, tham số. Kết quả (thư mục `ket_qua/`) được đính kèm vào lần chạy.
   - Workflow **"Kiểm tra mô hình"** tự chạy mỗi lần đẩy code. Nhánh phải qua kiểm tra này trước khi gộp vào `main`.
   - Đổi bất cứ thứ gì trong `uavsim/` thì phải chạy **"Tái lập toàn bộ kết quả"**: phần nào đỏ là số đã đổi, phải xem lại kết luận tương ứng trong `mo_hinh.md` §8 rồi mới gộp.
3. **Chạy nhiều**: quét tham số, nhiều kịch bản, nhiều hạt giống ngẫu nhiên. Một lần chạy đẹp chưa nói lên điều gì. Luôn so với **cách đơn giản nhất** và với một mốc tốt nhất có thể; kết quả nằm ở mép của lưới quét thì chưa phải là tối ưu.
4. **Giả thuyết sai hoặc kết quả xấu: không xoá, chuyển vào `_rac/`.**
   - Mỗi lần thử một thư mục: `_rac/<năm-tháng-ngày>_<tên-ngắn>/`, gồm script, kết quả, và file `GHI_CHU.md` vài dòng: giả thuyết gì, kết quả ra sao, vì sao cho là sai, link lần chạy Actions.
   - Lý do giữ lại: để người sau không thử lại đúng cái đã sai, và để khi viết bài có số liệu so sánh.
5. **Chỉ kết quả đã kiểm tra mới ở `ket_qua/`** và mới được ghi vào [mo_hinh.md](mo_hinh.md). `ket_qua/` và `uavsim/` phải luôn sạch.
6. Code trong `uavsim/`, `scripts/`, `tests/` **không được import từ `_rac/`**. Thứ gì trong `_rac/` muốn dùng lại thì chuyển hẳn ra ngoài và làm cho đạt mục 1–2 (có lý do, có nguồn).

## 7. Chủ động phát triển ý tưởng

Không đợi giao việc mới làm. Mỗi người **liên tục tự đề xuất và tự thử ý tưởng**:
- Thấy hướng đáng thử (giả thuyết mới, cách vận hành mới, cách thay linh kiện mới, chỗ mô hình chưa ổn) thì ghi ngay lên repo: mở issue, hoặc thêm một mục vào `y_tuong.md` (ý tưởng là gì, vì sao đáng thử, thử bằng cách nào).
- Tự viết script, chạy bằng GitHub Actions, ghi kết quả. Đúng thì đưa vào `ket_qua/` và tài liệu; sai thì cho vào `_rac/` (mục 6).
- Ý tưởng vẫn phải theo mục 1: có lý do, có nguồn, tự hiểu chứ không lấy đề xuất của AI làm căn cứ.

