# Giới hạn hạ cánh của v1.0: sai vì sụt áp lúc lạnh và điện trở pin già

**Đã kết luận (v1.0, §8.6):** với hệ số danh nghĩa, pin mất tới 20% dung lượng vẫn cất và hạ cánh được từ −10 °C trở lên; mức mất cho phép ở −10 / −5 / 0 / 5 / 10 °C là 22 / 25 / 30 / 34 / 39%.

**Vì sao sai** (phát hiện khi đọc bài 33, Waag 2013, [Wg13]):
1. Hệ số n trong công thức Butler–Volmer đặt bằng 2 theo suy luận "hai điện cực, hệ số chuyển 0,5", trong khi các số đo dùng lúc đó không phân biệt được n từ 1 tới 4. Số đo ở 0 và 10 °C tới 4,25C trên cell 40 Ah cho n khoảng 4,6–5,2; n = 2 đoán sụt áp thiếu 21–35% khi lạnh. Bản v1.1 dùng n = 4.
2. Điện trở lấy tăng 5% cho mỗi 1% dung lượng mất. Số đo trên cell LiPo 22 Ah là khoảng 9%, trên cell NMC 40 Ah là 13–23%.
3. Bỏ qua việc điện trở tăng khi pin xuống dưới 50% SOC.

**Kết quả thay thế (v1.1):** giới hạn tính theo điện trở đo được của pack: 14 / 17 / 21 / 25 / 30 mΩ ở −10 / −5 / 0 / 5 / 10 °C (từ 3,0 V/cell), ứng với khoảng 3 / 6 / 10 / 13 / 18% dung lượng mất nếu điện trở cell tăng 9,2% cho mỗi 1%. Đó là với cách luôn chừa 35% pin, lặng gió, một lần hạ cánh. Quy tắc cho bay của v1.1 (dự kiến ≥ 3,15 V/cell lúc hạ, ≥ 3,20 lúc cất, pin chừa nhiều hơn khi cần) cho phép 10 / 14 / 18 / 22 / 28 mΩ khi fuel cell đã già, 15 / 18 / 22 / 26 / 30 mΩ khi còn mới ([mo_hinh.md](../../mo_hinh.md) §8.6).

**Bài học:** khi số đo không phân biệt được một hệ số thì phải ghi rõ hệ số đó chưa biết và thử cả khoảng trong *kết luận*, không chỉ trong bảng độ nhạy; và tìm số đo ở đúng vùng làm việc (lạnh, dòng lớn, đã già) trước khi kết luận.

Các file `nc4_*.txt` ở đây là kết quả v1.0. Mã nguồn v1.0 ở thẻ `v1.0`.
