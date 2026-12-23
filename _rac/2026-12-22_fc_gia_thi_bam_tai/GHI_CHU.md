# FC già thì nên chuyển sang bám tải

- **Giả thuyết** (từ [Wa19], xe buýt): FC già chậm dần, nên về cuối đời bảo vệ FC ít lợi hơn; nên chuyển sang bám tải.
- **Thử:** `scripts/fc_gia_cham_dan.py`, chạy trên GitHub Actions 22/12/2026; số mũ già 1,0 / 0,7 / 0,5; chuyển ở 50, 80, 100% ngưỡng.
- **Kết quả: bị bác cho UAV này.** Trong vùng có số đo, "FC êm" suốt đời luôn rẻ nhất; chuyển sang bám tải ở 50% đắt hơn 1–31%.
- **Bài học:** không chép kết luận từ xe buýt sang UAV. Chi tiết: mo_hinh §8.22.
- **Lưu ý 23/12/2026:** phép thử này dùng mô hình trước v1.0 (có lỗi, xem [../2026-12-23_ket_qua_truoc_v1/GHI_CHU.md](../2026-12-23_ket_qua_truoc_v1/GHI_CHU.md)). Tính lại ở v1.0: khi nguồn đã già, giữ công suất không đổi vẫn rẻ hơn bám tải nhưng chỉ khoảng 5% (trung vị), và số đo cho thấy fuel cell cất kho già gần tuyến tính chứ không chậm dần (mo_hinh §6.1, §8.10).
