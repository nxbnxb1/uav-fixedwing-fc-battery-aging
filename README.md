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
- Máy bay Mugin EV-350 theo Quintana 2025: 22 kg, cất hạ cánh thẳng đứng, 3 stack fuel cell hở catốt 300 W, pin LiPo cao áp (LiHV) 6S 32 Ah.
- **Siêu tụ** Maxwell BCAP0350, chuỗi 10 cell qua DC/DC, là phương án so sánh: máy bay gốc không có. Phần cất, hạ cánh so cả hai cấu hình có và không có siêu tụ, tính cả khối lượng thêm; các phần khác chạy không có siêu tụ ([mo_hinh.md](mo_hinh.md) §5.4, §8.6).
- Lão hoá phải đúng loại linh kiện (toán, thực nghiệm, kết quả thực nghiệm); giá linh kiện có nguồn ([mo_hinh.md](mo_hinh.md) §6, §8.3).
- Chỉ làm mô phỏng.
- Mọi lựa chọn và tham số phải có lý do và nguồn ([HUONG_DAN.md](HUONG_DAN.md)).

## Kết quả chính đến nay (v1.1, 24/12/2026)

**Nói ngắn gọn:** nguồn đã già thì cho fuel cell chạy đều một mức, để pin gánh gió giật, và bay chậm lại. Trước khi bay phải đo dung lượng và điện trở pin. **Pin càng già, trời càng lạnh thì chừa càng nhiều pin cho lúc hạ cánh**; chừa hết mức mà điện áp dự kiến vẫn thấp thì không bay. Trời lạnh thì sấy pin trước khi bay. Thay pin theo điện trở chứ không theo dung lượng; fuel cell dùng được tới khi mất khoảng 30% công suất. Siêu tụ chỉ đỡ được cho pin khi fuel cell còn khoẻ, và về tiền thì không lợi.

1. **Đã già thì bay thế nào:** fuel cell giữ một mức công suất không đổi suốt chuyến, chỉnh lại mỗi 30 phút, chuyến kéo dài thì chỉnh tiếp; pin gánh phần còn lại và cạn đều. Điện áp dự kiến lúc cất hoặc hạ cánh sát ngưỡng thì cho fuel cell phát hết sức ở các pha đó.
   - Ở 15 °C, cách này ngang mốc tối ưu khi nguồn mới và già vừa, đắt hơn 7% khi già.
   - So với bám tải thì rẻ hơn khoảng 30% khi mới, 20% khi già vừa, nhưng **chỉ vài % khi nguồn đã già** (trung vị khi đổi cùng lúc 29 hệ số). Lợi thế khi già chủ yếu là ít H₂ hơn (khoảng 14%) và bay lâu hơn 3–5%.
   - Bay chậm lại có lợi ở mọi mức già: già mà bay 19 m/s thì đi được lâu ngang mới mà bay 21 m/s.
2. **Chừa bao nhiêu pin:** 35% là đủ khi pin còn khoẻ và trời ấm. Pin già hoặc trời lạnh thì phải chừa nhiều hơn, trung bình khoảng 37% ở 15 °C, 42% ở 5 °C, 54% ở −5 °C, cao nhất khoảng 70%. So với luôn chừa 35% thì an toàn như nhau mà bay được nhiều chuyến hơn hẳn (203 thay vì 129 trong 300 chuyến thử ở 5 °C), và pin dùng được lâu hơn khoảng 2 lần ở 5 °C, 5 lần ở 0 °C. Cái giá là H₂: chừa 65% thay vì 35% tốn thêm khoảng 20%.
3. **Trước mỗi chuyến đo gì:** mỗi phép đo chặn một kiểu hỏng.
   - **Điện trở pin** (sụt điện áp lúc cất, hạ cánh): luôn phải đo khi trời mát hoặc pin đã già.
   - **Dung lượng pin** (hết phần dự trữ): đo; hoặc coi pin như mới nhưng chừa 45% thay vì 35% (chuyến 2 giờ, 15 °C).
   - **Công suất lớn nhất của fuel cell**: cần khi chuyến dài gần hết H₂, và để biết khi nào thay. Ở chuyến 2 giờ, bỏ phép đo này thì 599 trong 603 chuyến được cho bay vẫn đạt.
   - Thử chuyến 2,5 giờ ở 5 °C với nguồn già ngẫu nhiên: không đo gì thì 40% số chuyến đạt; đo cả ba thì 102/102 chuyến được cho bay đều đạt, nhưng phải từ chối hai phần ba số chuyến.
4. **Pin già còn bay được không là do điện trở và nhiệt độ, không do dung lượng.** Quy tắc cho bay cho phép điện trở pack tới khoảng **33–35 mΩ ở 15 °C, 22–26 mΩ ở 5 °C, 14–18 mΩ ở −5 °C** (fuel cell đã già – còn mới; đo ở 25 °C bằng xung khoảng 30 s; pack mới khoảng 12). Đây là khi điện áp dự kiến từ 3,15 V/cell lúc hạ và 3,20 lúc cất, chừa khoảng 55–70% pin, **lặng gió khi cất và hạ cánh, chỉ hạ một lần**. Muốn chắc hạ được cả lần hai (phải bỏ lần đầu) thì chỉ còn khoảng 23–28 / 15–20 / 10–14 mΩ. **Dưới 0 °C chỉ nên bay khi đã đo đúng pack;** fuel cell còn mới thì sấy pin trước giúp nhiều, fuel cell đã già thì phải giữ ấm suốt chuyến.
5. **Khi nào thay** (chuyến 2 giờ, 15 °C):
   - Fuel cell: khi mất khoảng 30% công suất lớn nhất (đo sau khi chạy phục hồi) hoặc sau khoảng 5.000 giờ chạy. Đây là giới hạn của số đo hiện có, chưa phải mức tối ưu đã chứng minh.
   - Pin: muộn nhất là khi điện trở chạm mức ở mục 4 cho ngày lạnh nhất sẽ bay. Ở 15 °C thay sớm hơn giới hạn đó một chút là rẻ nhất: khoảng 28–31 mΩ, tức mất 16–19% dung lượng theo luật danh nghĩa, 9–20% theo các luật khác đã đo. Vì vậy phải đo điện trở, không suy từ dung lượng.
   - Ngưỡng thông dụng "fuel cell sụt 10% điện áp" tốn gấp 1,5–3,6 lần (giá 6.000 USD mỗi bộ fuel cell).
   - Thay hai thứ lệch nhau chỉ rẻ hơn thay cùng lúc 0–6%, khi fuel cell dừng ở vùng có số đo.
   - **Trời lạnh thì sấy pin tới 25 °C trước khi bay:** rẻ hơn 7% mỗi năm ở 0 °C, 24% ở −5 °C, và pin dùng lâu gấp 2–2,5 lần.
6. **Siêu tụ chỉ có ích khi fuel cell còn khoẻ mà pin đã già.** Khi đó hai nhánh (nặng thêm 1,7 kg, tốn thêm 8–12% H₂) đỡ được đỉnh tải 10 giây lúc cất cánh, nâng điện trở pin cho phép thêm 3–14 mΩ, trời càng ấm càng nhiều. Từ 10 °C trở xuống thì sấy pin trước khi bay được ngang hoặc hơn mà không nặng thêm. **Fuel cell đã già thì siêu tụ không giúp gì, có khi hại**, vì khối lượng của nó làm fuel cell không giữ nổi pin đầy. Tính cả vòng đời thì lắp siêu tụ đắt hơn không lắp 2–12% mỗi năm ở mọi nhiệt độ đã thử (15 tới −5 °C), chưa kể tiền siêu tụ.
7. **Chỗ chưa chắc:** tất cả là mô phỏng. Điện trở và dạng sụt áp của đúng pack đang dùng chưa đo; đổi các hệ số chưa chắc trong khoảng của chúng thì nguồn già (pin mất 15%) chỉ còn bay được chuyến 2 giờ ở khoảng 20% số bộ hệ số. Hại do đổi tải chênh nhau hơn 100 lần giữa các loại stack (xe buýt 0,42 µV mỗi chu kỳ, stack làm mát bằng chất lỏng 46–164 µV); trên stack hở catốt mới có một phép đo, 1,4–3 µV. Chưa tính nguy cơ stack già hỏng đột ngột, và fuel cell khởi động dưới 0 °C.

Chi tiết ở [mo_hinh.md](mo_hinh.md) §8, hình ở [dan_y_bai_bao.md](dan_y_bai_bao.md). Những điều v1.0 viết sai được liệt kê ở [mo_hinh.md](mo_hinh.md) §8.11; kết quả trước v1.0, và giới hạn hạ cánh của v1.0, có lỗi, đã chuyển vào [_rac](_rac/).

**Khác với các nghiên cứu trước** ([tong_quan_tai_lieu.md](tong_quan_tai_lieu.md) mục D): phần lớn EMS cho UAV không xét lão hoá, vài bài gần đây coi lão hoá là chi phí cần giảm trong một chuyến bay. Trong các bài EMS cho UAV fuel cell + pin đã đọc, chỉ một bài (Pang 2026) cho bộ điều khiển biết mức già. Báo cáo HNEI 2009 đã thấy bằng thực nghiệm rằng để pin gánh đỉnh thì stack đã suy giảm vẫn hoàn thành nhiệm vụ. Trong các bài đó, chưa bài nào xét phải đo gì trước chuyến, chừa bao nhiêu pin theo mức già và nhiệt độ, còn hạ cánh được không, hay khi nào thay linh kiện nào.

- **[HUONG_DAN.md](HUONG_DAN.md): hướng dẫn làm việc, đọc trước khi đóng góp** (mọi lựa chọn và tham số đều phải có lý do và nguồn; tham số không xác định được thì dùng siêu tham số)
- [tong_quan_tai_lieu.md](tong_quan_tai_lieu.md): tổng quan tài liệu (chỉ gồm bài đã đọc toàn văn)
- [ghi_chu_doc_toan_van.md](ghi_chu_doc_toan_van.md): ghi chú chi tiết từng bài
- [mo_hinh.md](mo_hinh.md): mô hình hệ thống (động học bay 3-DOF, hệ nguồn, lão hoá, môi trường) và kết quả, v1.1
- [dan_y_bai_bao.md](dan_y_bai_bao.md): dàn ý bài báo, điều nói được và chưa nói được
- [y_tuong.md](y_tuong.md): các ý tưởng đang chờ thử
- [_rac/](_rac/): giả thuyết sai và kết quả xấu, giữ lại để không thử lại lần nữa

## Code mô phỏng

Thư mục [uavsim/](uavsim/) cài đặt mo_hinh.md v1.1. Siêu tụ mặc định tắt, bật bằng `with_supercap`. Mỗi tham số trong [uavsim/params.py](uavsim/params.py) ghi nhãn và nguồn; 29 siêu tham số 🔵 được đổi cùng lúc trong phân tích độ nhạy nằm ở bảng `K` của [scripts/nc7_do_nhay.py](scripts/nc7_do_nhay.py).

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
python scripts/nc1_chia_tai.py 1              # chia tải thế nào khi đã già; phần 1–5 (§8.4, §8.10)
python scripts/nc2_toc_do_bay.py 1            # bay nhanh hay chậm; phần 1–3 (§8.5)
python scripts/nc3_chua_pin.py 2 300          # đo gì trước chuyến, chừa bao nhiêu; phần 1–4, 6–8 (§8.8)
python scripts/nc4_cat_ha_canh.py 1           # pin già có hạ cánh được không, chừa pin, sấy, giữ ấm, siêu tụ; phần 1–5 (§8.6)
python scripts/nc5_thay_linh_kien.py 1        # khi nào thay linh kiện nào; phần 1–6 (§8.7)
python scripts/nc6_su_co.py                   # hỏng một stack giữa chuyến (§8.9)
python scripts/nc7_do_nhay.py 300             # đổi cùng lúc 29 hệ số (§8.10)
python scripts/nc8_pin_nho_sieu_tu.py         # pin nhỏ hơn kèm siêu tụ (§8.6)
python scripts/nc9_tan_so_gio.py              # bỏ gió giật ngắn thì kết luận có đổi không (§8.4)
python scripts/nc10_ha_lan_hai.py 300 5       # tính sẵn cho lần hạ cánh thứ hai (§8.8e); số cuối là nhiệt độ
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
