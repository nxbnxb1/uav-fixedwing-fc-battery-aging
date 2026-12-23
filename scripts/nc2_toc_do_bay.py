"""NC2. Nguồn đã già: bay chậm lại có giúp không, và còn bay được bao lâu?

Tốc độ bay là thứ người vận hành đổi được dễ nhất. Trong mô hình (C_D0 suy từ 690 W ở 21 m/s, hiệu suất chong chóng–động cơ không đổi) bay chậm hơn thì tốn ít công suất hơn.
Phần:
 1 = quét tốc độ 17–24 m/s cho chuyến 2 giờ (giữ thời gian) và chuyến 151 km (giữ quãng đường), 3 mức già, 4 chuyến gió đo thật;
 2 = thời gian hành trình dài nhất còn đạt nhiệm vụ, theo mức già × cách chia tải × tốc độ, gió thật; mọi cách được bay nốt bằng pin sau khi gần hết H2;
 3 = như phần 1 (cùng 2 giờ) với e và hiệu suất đẩy ở hai đầu khoảng, vì kết quả khi lệch điểm thiết kế phụ thuộc hai số này, và với luật hao mòn FC không nhảy bậc.
Kết quả: ket_qua/nc2_toc_do_bay_<n>.txt
"""
import sys
import numpy as np
from chung import TT, Ghi, Params, can_H2, chay_song_song, chi_phi_chuyen, dat_nhiem_vu, dieu_khien, he, ho_so, quy_soc, run_mission
from uavsim import aero

GIO = (3, 4, 11, 17)


def bay(p, tt, g, cach, T, V):
    y, h, ke = he(p, tt), ho_so(p, g, T, V=V), ho_so(p, None, T, V=V)
    e, cho = dieu_khien(cach, p, ke, y)
    r = run_mission(y, h, e, record=False)[1]
    return chi_phi_chuyen(p, r)["tong"] + quy_soc(p, r) * (cach != "A"), r["H2_g"], r["fc_dV_uV"], r["SOC_ha"], r["V_bat_min"] / 6, dat_nhiem_vu(p, r), cho, r["P_fc_max_bus"], float(ke["P_load"][ke["phase"] == "hanh_trinh"].mean()), can_H2(r)


def mot(v):
    return bay(Params().with_(**dict(v[0])), *v[1:])


def dai_nhat(v):
    kw, tt, g, cach, V = v
    p = Params().with_(**dict(kw))
    a, b = 0.25, 5.0
    dat = lambda T: not bay(p, tt, g, cach, T, V)[5]
    if not dat(a):
        return 0.0
    for _ in range(7):
        m = round(0.5 * (a + b), 3)
        a, b = (m, b) if dat(m) else (a, m)
    return a


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    ra = Ghi(f"nc2_toc_do_bay_{phan}")
    P = Params()
    if phan == "2":
        ra("THỜI GIAN HÀNH TRÌNH DÀI NHẤT CÒN ĐẠT (giờ; nhỏ nhất trong 4 chuyến gió đo thật; 15 °C; sai số ±0,04 h). HS = FC công suất không đổi, chỉnh lại mỗi 30 phút. Gần hết H2 thì tắt FC, bay nốt bằng pin tới SOC 0,30. km tính trong không khí, chưa kể gió nền.")
        VS, CA = (18.0, 19.0, 20.0, 21.0), ("A", "E", "HS")
        viec = [((), tt, g, c, V) for tt in TT for c in CA for V in VS for g in GIO]
        kq = dict(zip(viec, chay_song_song(dai_nhat, viec, 1)))
        ra("   " + " " * 22 + "  ".join(f"{V:.0f} m/s: giờ (km)" for V in VS))
        for tt in TT:
            for c in CA:
                t = [min(kq[((), tt, g, c, V)] for g in GIO) for V in VS]
                ra(f"   {tt:8s} {c:4s}         " + "   ".join(f"{x:5.2f} ({x * 3.6 * V:4.0f})" for x, V in zip(t, VS)))
        ra.luu()
        return
    VS = (17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 24.0)
    bien = [("danh nghĩa (e 0,7; η 0,60)", ())] if phan == "1" else [("e = 0,60", (("aero.e", 0.60),)), ("e = 0,77", (("aero.e", 0.77),)), ("η = 0,70", (("aero.eta_cr", 0.70),)), ("luật hao mòn FC chuyển dần (±0,1 quanh 0,8 công suất lớn nhất) thay cho nhảy bậc", (("fca.be_rong", 0.10),))]
    ra(f"Tốc độ thất tốc {P.plat.V_stall:.0f} m/s. USD mỗi chuyến | H2 | FC già thêm | SOC lúc hạ cánh thấp nhất | điện áp thấp nhất | số chuyến đạt trên {len(GIO)}. Cách bay HS; A = bám tải.")
    KIEU = ("cùng 2 giờ", "cùng 151 km") if phan == "1" else ("cùng 2 giờ",)
    viec = [(kw, tt, g, c, 2.0 if k == "cùng 2 giờ" else round(151.2 / 3.6 / V, 3), V) for _, kw in bien for k in KIEU for tt in TT for c in ("HS", "A") for V in VS for g in GIO]
    viec = list(dict.fromkeys(viec))
    kq = dict(zip(viec, chay_song_song(mot, viec, 2)))
    for ten, kw in bien:
        p = P.with_(**dict(kw))
        ra(f"\n{ten}: công suất trên bus khi bay êm ở " + ", ".join(f"{V:.0f} m/s {aero.P_cruise(p, V)[0] + p.aero.P_avionics:.0f} W" for V in VS))
        for k in KIEU:
            for tt in TT:
                for c in ("HS", "A"):
                    ra(f"  {k}, nguồn {tt.upper()}, {c}")
                    for V in VS:
                        q = [kq[(kw, tt, g, c, 2.0 if k == "cùng 2 giờ" else round(151.2 / 3.6 / V, 3), V)] for g in GIO]
                        m = lambda i: float(np.mean([x[i] for x in q]))
                        loi = sorted({n for x in q for n in x[5]})
                        ra(f"    {V:4.0f} m/s ({V / P.plat.V_stall:.2f} V_thất tốc): {m(0):5.2f} USD | {m(1):5.1f} g | {m(2):4.1f} µV | {min(x[3] for x in q):5.2f} | {min(x[4] for x in q):.2f} V | {sum(not x[5] for x in q)}/{len(q)}"
                           + (" " + "+".join(loi) if loi else "") + (f" | gần hết H2, tắt FC sớm {sum(x[9] for x in q)}/{len(q)}" if any(x[9] for x in q) else "") + f" | tải {m(8):.0f} W, FC lớn nhất {m(7):.0f} W")
    ra.luu()


if __name__ == "__main__":
    main()
