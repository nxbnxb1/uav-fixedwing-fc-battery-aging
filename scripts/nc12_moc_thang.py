"""NC12. Linh kiện già tới đâu theo từng tháng, và ở mỗi mốc thì bay thế nào?

NC5 tìm lịch thay rẻ nhất nhưng chỉ in tuổi thọ trung bình. Ở đây cho máy bay dùng từ lúc mọi thứ còn mới, mỗi bước một tháng (365/12 ngày):
 - cuối mỗi tháng lấy đúng trạng thái đang có (mức già FC, phần do cất kho, % pin mất), bay thử một chuyến êm và ba chuyến gió đo thật (như nc5), rồi cộng hao mòn của cả tháng: do bay, do cất kho;
 - "bay được" dùng cùng điều kiện cho bay của nc5 (SOC và điện áp dự kiến, và cả ba chuyến gió đều đạt);
 - bảng A: không thay gì, để thấy linh kiện già tự nhiên tới đâu; dừng ở tháng đầu tiên không bay được ở 19 m/s;
 - bảng B: có thay. Chỉ thay khi không bay được nữa (hoặc pin mất 20%, hết vùng có số đo). Lúc đó thử ba cách: thay pin, thay FC, thay cả hai; với mỗi cách cho già tiếp tới lần kẹt sau, rồi chọn cách có (tiền linh kiện + 100 USD một lần dừng) / (số tháng bay thêm được) nhỏ nhất. Đây là luật đơn giản nhìn trước một bước, không phải lời giải tối ưu của nc5.
Siêu tụ (phương án lắp thêm) chỉ tính phần già do giữ điện áp 2,52 V ở 25 °C, hai đầu của khoảng trong kiem_lao_hoa_fc_sieu_tu.txt: 22 năm ([Kv15]) và 4,0 năm (khớp số đo [Ko10], lấy 1600 h ở phần chữ của bài cho điểm 2,5 V, 70 °C). SoA = 1 là hết đời (điện dung còn 80% định mức).
Chạy: nc12_moc_thang.py [số tháng, mặc định 60]. Kết quả: ket_qua/nc12_moc_thang.txt
"""
import copy
import sys
import numpy as np
from chung import GIA_FC, GIA_PIN, Ghi, P_max_fc, Params, R_pack, chay_song_song, dieu_khien, he, ho_so, r_Q
from nc5_thay_linh_kien import GIO, CanhBay, nut
from uavsim.battery import LCODegradation
from uavsim.do_muc_gia import P_pin_theo_chuyen
from uavsim.params import FC_SETS
from uavsim.supercap import rate_SoA

THANG = 365 / 12
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
PIN_THAY, DUNG = 20.0, 100.0
BI_QUAN = tuple(("fca." + k if "." not in k else k, v) for k, v in FC_SETS["vua_ra_kho"].items())
CA = {"1 chuyến/ngày": dict(ngay=1.0), "1 chuyến/tuần": dict(ngay=7.0), "4 chuyến/ngày": dict(ngay=0.25),
      "1 chuyến/ngày, hệ số fuel cell bi quan": dict(ngay=1.0, kw=BI_QUAN)}


def bay_thu(cb, w, x, s):
    """(đại lượng trung bình ba chuyến gió, phần dư xấu nhất của các điều kiện)."""
    k = [nut((cb, w, x, s, g)) for g in (None, *GIO)]
    return np.array([z[0] for z in k[1:]], float).mean(0), min(min(z[1]) for z in k)


def dong(cb, w, x, s, t, m, du, du21):
    p = Params().with_(**dict(cb.kw))
    y, ke = he(p, (x, w, s)), ho_so(p, None, 2.0, cb.dT, cb.V)
    e = dieu_khien("HS", p, ke, y, bien=cb.bien)[0]
    Pm, P0 = P_max_fc(p, y.fc_dV, y.fc_kho), P_max_fc(p, 0, 0)
    Pp = P_pin_theo_chuyen(p, ke, y.bat_aging.Q(), Pm, bien=e.SOC_giu - p.bat.SOC_min, R=y.bat_aging.R())[0]
    tb = float(ke["P_load"][ke["phase"] == "hanh_trinh"].mean())
    return dict(t=t, x=x, Pm=Pm, mat=100 * (1 - Pm / P0), s=s, R=1e3 * R_pack(p, r_Q(p) * s), giu=100 * e.SOC_giu, Pfc=tb - Pp, Ppin=Pp, H2=m[0], ok=du >= 0, ok21=None if du21 is None else du21 >= 0)


def mot_thang(p, cb, x, kho, d, m):
    """Cộng hao mòn của một tháng: do bay (m là đại lượng của một chuyến) và do cất kho."""
    n, them = THANG / cb.ngay, p.fca.v_ngay * THANG / p.fca.dV_EoL
    d.apply_mission(n * (m[2] - m[6]), m[3], 1, 0, T=m[4], n=n, Ah_nap=n * m[6], SOC_end=m[5])
    return x + n * m[1] / p.fca.dV_EoL + them, kho + them


def bay_them(p, cb, x, kho, d, toi_da=24):
    """Số tháng còn bay được kể từ trạng thái này, đếm tối đa toi_da."""
    d = copy.deepcopy(d)
    for k in range(toi_da):
        m, du = bay_thu(cb, kho / x if x > 0 else 0.0, x, d.S_loss)
        if du < 0 or d.S_loss >= PIN_THAY:
            return k
        x, kho = mot_thang(p, cb, x, kho, d, m)
    return toi_da


def chay(v):
    ten, thay = v
    kw = CA[ten]
    cb = CanhBay(**kw)
    p = Params().with_(**{**dict(cb.kw), "bata.ngay_moi_chuyen": cb.ngay, "bata.T_store": cb.T_kho})
    x, kho, d, D, lan = 0.0, 0.0, LCODegradation(p), [], []
    for t in range(N + 1):
        w = kho / x if x > 0 else 0.0
        m, du = bay_thu(cb, w, x, d.S_loss)
        if thay and (du < 0 or d.S_loss >= PIN_THAY):
            ung = {"pin": (GIA_PIN, x, kho, LCODegradation(p)), "FC": (GIA_FC, 0.0, 0.0, d), "cả hai": (GIA_FC + GIA_PIN, 0.0, 0.0, LCODegradation(p))}
            diem = {c: (gia + DUNG) / max(bay_them(p, cb, xx, kk, dd), 1e-9) for c, (gia, xx, kk, dd) in ung.items()}
            c = min(diem, key=diem.get)
            if diem[c] > 1e9:                                                             # kể cả mới hoàn toàn cũng không bay được
                D.append(dong(cb, w, x, d.S_loss, t, m, du, None)); break
            lan.append((t, c, x, d.S_loss)); _, x, kho, d = ung[c]
            w = kho / x if x > 0 else 0.0
            m, du = bay_thu(cb, w, x, d.S_loss)
        du21 = None if thay else bay_thu(CanhBay(**kw, V=21.0), w, x, d.S_loss)[1]
        D.append(dong(cb, w, x, d.S_loss, t, m, du, du21))
        if du < 0:
            break
        x, kho = mot_thang(p, cb, x, kho, d, m)
    return D, lan


if __name__ == "__main__":
    ra = Ghi("nc12_moc_thang")
    viec = [(t, th) for t in CA for th in (False, True)]
    kq = dict(zip(viec, chay_song_song(chay, viec, 1)))
    ra("Nhiệm vụ 2 giờ, cách bay HS, bay ở 15 °C, cất ở 25 °C, mọi thứ còn mới ở tháng 0. 'Bay được' cùng điều kiện với nc5. FC W: công suất dùng được của ba stack trên bus (giữ stack từ 24 V).")
    for ten in CA:
        for th in (False, True):
            D, lan = kq[(ten, th)]
            ra(f"\n{ten} — {'có thay linh kiện' if th else 'không thay gì'}")
            ra("  tháng | FC W   mất%   x    | pin mất%  mΩ   | chừa pin%  FC gánh W  pin gánh W  H2 g | bay được 19 m/s" + ("" if th else "  21 m/s"))
            for r in D:
                ra(f"  {r['t']:5d} | {r['Pm']:4.0f}  {r['mat']:4.1f}  {r['x']:.2f}  | {r['s']:5.1f}  {r['R']:5.1f}  | {r['giu']:5.0f}      {r['Pfc']:5.0f}      {r['Ppin']:5.0f}     {r['H2']:5.1f} | {'có' if r['ok'] else 'KHÔNG'}" + ("" if th else f"   {'có' if r['ok21'] else 'KHÔNG'}"))
            if th:
                ra("  các lần thay: " + ("; ".join(f"tháng {t} {c} (FC x = {x:.2f}, pin mất {s:.0f}%)" for t, c, x, s in lan) or "không có"))
    sc = Params().sc
    v1, v2 = rate_SoA(sc, 2.52, 25.0) * 24 * THANG, 1 / (4.0 * 12)
    ra("\nSiêu tụ (nếu lắp), giữ 2,52 V ở 25 °C: % tuổi thọ đã dùng, [Kv15] – khớp [Ko10] (đầu xấu)")
    ra("  " + "; ".join(f"tháng {t}: {100 * v1 * t:.0f}–{100 * v2 * t:.0f}%" for t in range(0, N + 1, 6)))
    ra.luu()
