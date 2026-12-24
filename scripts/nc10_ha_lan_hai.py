"""NC10. Tính sẵn cho lần hạ thứ hai trong quy tắc cho bay thì an toàn hơn bao nhiêu, mất bao nhiêu chuyến và tốn thêm bao nhiêu H2?

Quy tắc ở mo_hinh §5.5 chỉ tính cho một lần hạ cánh. Ở đây mỗi chuyến được lập kế hoạch theo hai cách: tính cho một lần hạ, hoặc tính luôn trường hợp phải bỏ lần hạ đầu khi sát đất,
vọt lên như lúc cất cánh (10 s, lực nâng 1,25 lần trọng lượng), treo 10 s rồi hạ lại từ 30 m. Mỗi kế hoạch được bay thử hai kiểu: hạ được ngay, và phải hạ lại.
Hai ngưỡng điện áp giữ nguyên như nc3 (3,15 V/cell lúc hạ, 3,20 lúc cất), không chọn lại; cùng bộ chuyến ngẫu nhiên với nc3 phần 6 nên dòng "một lần hạ, hạ được ngay" phải trùng với dòng
"đo trước chuyến, chừa theo điện trở" ở đó. Máy bay và pin thật khác công thức như nc3 phần 6. ĐẠT: SOC lúc bắt đầu hạ lần đầu ≥ 0,30 và ≥ 3,0 V/cell ở mọi pha, kể cả lần hạ thứ hai.
Tham số: <số chuyến> <nhiệt độ °C>. Kết quả: ket_qua/nc10_ha_lan_hai_<nhiệt độ>C.txt
"""
import sys
import numpy as np
from chung import Ghi, V_du_kien, chay_song_song, dat_nhiem_vu, dieu_khien, ho_so, khoang, run_mission
from nc3_chua_pin import P, V_DU, biet, chuyen, dem_loi, du_H2, he_that, pin_rieng
from uavsim.do_muc_gia import du_ap

KE = {"thuc": "tính cho một lần hạ", "lai": "tính cả lần hạ thứ hai"}
BAY = {"thuc": "hạ được ngay", "lai": "phải hạ lại"}


def mot(v):
    """{(kế hoạch, kiểu bay thật): (lý do hỏng, có được cho bay, V cất thấp nhất, V hạ thấp nhất, mức chừa, H2 g)} của chuyến i."""
    i, T = v
    tt, that, R30, _ = pin_rieng(i)
    y = he_that(that, tt, R30)
    b, lech = biet("đo cả hai (shunt)", y, i, R30)
    q = {}
    for k in KE:
        ke = ho_so(P, None, 2.0, T - 15.0, ha=k)
        e, cho = dieu_khien("HS", P, ke, y, biet=b, lech=lech, nguong=V_DU)
        bc = e.SOC_giu - P.bat.SOC_min
        cat = bool(cho and du_H2(ke, b, bc) and du_ap(V_du_kien(P, ke, b[0], b[2], b[1], bc), V_DU) >= 0)
        for h in BAY:
            r = run_mission(y, ho_so(that, i, 2.0, T - 15.0, ha=h), e, record=False)[1]
            q[k, h] = (tuple(dat_nhiem_vu(P, r)), cat, r["V_cat_min"] / 6, 0.0 if r["t_bat_infeasible_s"] > 0 else r["V_ha_min"] / 6, e.SOC_giu, r["H2_g"])
    return q


def main():
    N, T = int(sys.argv[1]), float(sys.argv[2])
    ra = Ghi(f"nc10_ha_lan_hai_{T:.0f}C")
    kq = chay_song_song(mot, [(i, T) for i in chuyen(N)], 4)
    ra(f"{T:.0f} °C, chuyến 2 giờ, cùng {N} chuyến ngẫu nhiên với nc3 phần 6; ngưỡng điện áp dự kiến {V_DU[0]:.2f} V/cell lúc hạ, {V_DU[1]:.2f} lúc cất")
    ra("  kế hoạch bay            bay thật       | được cho bay | ĐẠT trong số được bay           hỏng vì | điện áp thấp nhất lúc hạ, các chuyến được bay: nhỏ nhất, phân vị 5% | mức chừa trung bình, cao nhất; H2 trung bình")
    for k, ten in KE.items():
        for h, kieu in BAY.items():
            t = [q[k, h] for q in kq if q[k, h][1]]
            dat = sum(not x[0] for x in t); lo, hi = khoang(dat, max(len(t), 1))
            V = np.array([x[3] for x in t]) if t else np.array([np.nan])
            ra(f"  {ten:23s} {kieu:14s} | {len(t):4d}/{N}     | {dat}/{len(t)} = {100 * dat / max(len(t), 1):5.1f}% ({100 * lo:.1f}–{100 * hi:.1f}) {dem_loi(t):8s} | {V.min():.2f}, {np.quantile(V, .05):.2f} | "
               f"{100 * np.mean([x[4] for x in t]):.0f}%, {100 * max(x[4] for x in t):.0f}%; {np.mean([x[5] for x in t]):.1f} g" if t else f"  {ten:23s} {kieu:14s} | 0/{N}")
    chung = [q for q in kq if q["thuc", "thuc"][1] and q["lai", "thuc"][1]]
    if chung:
        d = np.array([q["lai", "thuc"][5] - q["thuc", "thuc"][5] for q in chung]); g = np.mean([q["thuc", "thuc"][5] for q in chung])
        ra(f"  Trên {len(chung)} chuyến mà cả hai kế hoạch đều cho bay và hạ được ngay: tính cả lần hạ thứ hai tốn thêm trung bình {d.mean():.1f} g H2 ({100 * d.mean() / g:.0f}%), nhiều nhất {d.max():.1f} g")
    bo = [q for q in kq if q["thuc", "thuc"][1] and not q["lai", "thuc"][1]]
    ra(f"  {len(bo)} chuyến chỉ kế hoạch một lần hạ cho bay: nếu phải hạ lại thì {sum(bool(q['thuc', 'lai'][0]) for q in bo)} chuyến hỏng")
    mat = [q for q in kq if not q["lai", "lai"][1]]
    ra(f"  Kế hoạch tính cả lần hạ thứ hai từ chối {len(mat)} chuyến; nếu cứ bay và phải hạ lại thì {sum(not q['lai', 'lai'][0] for q in mat)} trong số đó vẫn đạt (từ chối thừa)")
    ra.luu()


if __name__ == "__main__":
    main()
