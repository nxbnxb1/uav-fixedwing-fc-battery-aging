# Đổi mức chia tải theo mức lão hoá

- **Giả thuyết:** khi FC và pin già đi, phải chọn lại mức pin gánh trước mỗi chuyến (cách C) thì mới bay tốt hơn mức gánh cố định chọn lúc hệ còn mới (cách B).
- **Cách thử:** `scripts/dieu_khien_theo_muc_gia.py`, 7 mức già × 4 nhiệm vụ, và thời gian bay dài nhất. Kết quả đầy đủ: `ket_qua/dieu_khien_theo_muc_gia.txt`. [Lần chạy GitHub Actions](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/50989883366).
- **Kết quả:** lượng H₂ của B và C lệch nhau dưới 2 g; thời gian bay dài nhất lệch dưới 2 phút ở mọi mức già. C chỉ cứu được 1 trong 28 trường hợp (bay cao 1000 m, FC 100% EoL: B xuống SOC 0,30, sát ngưỡng, C giữ 0,33).
- **Vì sao cho là sai:** ngưỡng dừng SOC 0,32 của cách B đã tự thích nghi. Pin già thì cạn phần được phép dùng sớm hơn, FC tự gánh lại. Thêm bước chọn lại mức gánh không mang lại gì đáng kể.
- **Còn dùng lại được gì:** cách C cần khi H₂ rất sát (bay cao, bay dài) và cần dự trữ chắc hơn. Phần **khác nhau lớn** là giữa bám tải (A) và cho pin gánh (B), không phải giữa B và C.
- **Hạn chế của phép thử:** tải hành trình không đổi, không gió rối; coi như biết đúng mức già.
- **Bổ sung sau khi thử trong gió (mo_hinh §8.16):** kết luận trên chỉ đúng cho việc *chọn mức gánh* khi bay êm. Khi có gió, mức già của pin vẫn cần biết để *giữ dự trữ*: tin sai dung lượng 15% làm SOC thật xuống 0,21–0,23.
