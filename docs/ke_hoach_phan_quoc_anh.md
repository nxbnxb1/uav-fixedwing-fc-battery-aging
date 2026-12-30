# Kiểm kê phần Quốc Anh • 30/12/2026

Mốc đọc [main f074c75](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/commit/f074c754c3c8fc0e21a0c683cda743ce4fa7eebe), PR #42, mô hình v1.2. [Issue #1](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/issues/1) giao phần nguồn. CI main [đạt](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/52756521704).

| Đã có trên main | Dở ở nhánh Quốc Anh | Phần còn thiếu |
|---|---|---|
| [Mô hình](../mo_hinh.md) §5–6, §8, [ghi chú](../ghi_chu_doc_toan_van.md) và [tổng quan](../tong_quan_tai_lieu.md) có Protium-300 hở catốt, pin LiHV dùng dữ liệu LCO túi và Maxwell BCAP0350. NC12 có lịch thay theo tháng. | #2 lệch 221 commit, xung đột. Tài liệu BCAP0310 và mô hình cũ không còn đúng cấu hình. Nhánh feat/sieu-tu-ems-thich-nghi lệch 226 commit, còn cây mã trùng. | Giữ nguyên mô hình và kiểm thử chuẩn. Lưu kết quả thua của EMS cũ ở [hồ sơ loại](../_rac/2026-12-19_ems_quoc_anh/GHI_CHU.md). |
| [Nguồn 42](../tai_lieu_tham_khao.md) đã có BB SP V26.02. NC14 phân biệt pack 6S quy đổi và bus động lực 12S. | #36 lệch 27 commit, [CI đạt](https://github.com/nxbnxb1/uav-fixedwing-fc-battery-aging/actions/runs/51641799646) nhưng xung đột, dùng bản cũ V21.01. | §9.11 vẫn dùng 0,52 kg và 95% trong params. Tách khối lượng khỏi khả năng cấp đỉnh, xét hai cổng BB SP. |
| [Ý 1, 7, 9, 15, 20, 36, 37, 39, 42](../y_tuong.md) đã có kết quả hoặc có đối chứng. HS tự chừa pin, ngắt khi gần cạn H₂ có trong sim. NC1 đã so DP, NC4 dò riêng từng pha, NC5 tính tiền lắp suốt đời. | EMS cũ so với RuleBasedHESS, chưa so HS hiện hành. | Đặt luật một lần trước chuyến, kiểm tra thêm khi pin già nhưng FC vừa thay. Xét gió thật và Dryden, cảm biến, lọc gió, hỏng một stack và hạ lại. |
| NC9 lọc gió hành trình, NC10 hạ lại, NC11 áp giới hạn 24 V. [Dàn ý](../dan_y_bai_bao.md) phân biệt kết quả mô phỏng với khả năng bay thật. | Không nhập lại bus 48 V bốn bộ của kiểm tra báo cáo. | Thiếu đo tải treo trong gió, khối lượng gá và cân bằng, số đo pack thật, năng lượng xả dư khi tắt FC. Không coi ngoại suy là số đo. |

Chỉ thêm tệp riêng. Không nhập các bản sao của uavsim, scripts và tests hoặc đổi số nguồn. Các nhánh cat-kho và tai-v13 chưa gộp ở mốc kiểm kê. Không chạy lại NC đã có.
