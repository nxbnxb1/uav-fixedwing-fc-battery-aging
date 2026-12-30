"""Giả thuyết: luật đặt dòng theo pha bảo toàn tỉ lệ đạt và giảm đỉnh dòng so với BB cố định.
Nếu giảm số chuyến đạt hoặc không giảm trung vị đỉnh dòng thì không đề nghị thay luật.
Đối chứng chính HS tự chừa pin. Mọi phương án ghép theo cùng hạt và cùng chuỗi gió.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

from qa_bbsp import (BoDoi, CHINH, GIO, HAT, NHIET, SOA, TUOI, cau_hinh,
                     chay, dat_dong, nang_luong)
from chung import (KT, V_BAY, Scenario, build_profile, chi_phi_chuyen,
                   chuoi_dryden, dat_nhiem_vu, dieu_khien, gio_ngau_nhien,
                   he, ho_so, pin_gia, quy_soc)
from nc3_chua_pin import biet
from nc6_su_co import KhanCap


def gio(g, i, loc):
    n = 72030  # số mẫu như NC9
    if g.startswith("D"):
        w, ten = chuoi_dryden(100., int(g[1:])*KT, 21., n, seed=i), g
    else:
        w, ten = gio_ngau_nhien(i, n, g)
    if loc:
        s = butter(4, 4.2/loc, output="sos")  # NC9, bước không gian 2,1 m
        w = tuple(sosfiltfilt(s, x) for x in w)
    return w, ten


def mot(v):
    a, g, T, i, thu = v
    ha = "lai" if thu == "ha_lai" else "thuc"
    w, ten = gio(g, i, {"loc17": 17.4, "loc150": 150.}.get(thu, 0))
    thu_do = {"Hall": "Hall, không chỉnh 0", "shunt": "đo cả hai (shunt)"}
    cach = CHINH if thu == "goc" else ("HS", "BB", "Pha")
    if thu == "khoi":
        cach = ("Tai", "M0", "M52", "M100", "Bu", "Tumo", "Tugia")
    kq, hos = [], {}
    for ma in cach:
        p = cau_hinh(ma, thu == "R20")
        if ma == "Bu":  # 🟡 giả sử bớt tải khác bằng đúng khối lượng lắp, kiểm tra riêng tác dụng điện
            p = p.with_(**{"plat.m_extra": 0.})
        soa = {"Tumo": 0., "Tugia": 1.}.get(ma, SOA[a])
        y = he(p, TUOI[a], soa=soa)
        ke = ho_so(p, dT=T-15)
        b, lech = biet(thu_do.get(thu, "biết đúng"), y, i)
        e, cho = dieu_khien("HS", p, ke, y, biet=b, lech=lech, deu_ca_vtol=False if ma == "Pha" else None)
        if ma == "Pha":
            cat, ha_c = dat_dong(p, y, ke, T, soa, b, e.SOC_giu)
            p = p.with_(**{"sc.C_lim": cat, "sc.C_lim_ha": ha_c})
            y = he(p, TUOI[a], soa=soa)
        if p.plat.m_extra not in hos:
            hos[p.plat.m_extra] = build_profile(p, Scenario(t_cruise=7200., h_cruise=100.,
                                                   dT=T-15, V_a=V_BAY, gio=w, ha_canh=ha))
        h = dict(hos[p.plat.m_extra])
        if thu == "hong":
            t0 = h["t"][np.argmax(h["phase"] == "hanh_trinh")] + 3600
            h["su_co"] = (t0, 2)  # NC6, hỏng ở điểm xa nhất, quay về mất đúng một giờ
            e = KhanCap(e, t0)
        o, r = chay(y, h, e, p.sc.on and ma != "Cu")
        u = r["V_bat_min"]/p.bat.n_series
        ok = not dat_nhiem_vu(p, r)
        loi = r.get("ngoai_cong", 0)
        dat = ok and not loi and not r["t_bat_empty_s"]
        sc = BoDoi(p, soa)
        pha = h["phase"]
        def xa(nhom):
            return np.maximum(o["P_sc"][np.isin(pha, nhom)], 0).sum()*h["dt"]/3600
        kq.append(dict(tuoi=a, gio=g, nhiet=T, hat=i, thu=thu, ma=ma, chuyen=ten,
            kg=p.plat.m_extra, soa=soa, dat=int(dat), cho=int(cho), loi_cong=loi,
            dat335=int(dat and u >= 3.35), ve_nc6=int(r["SOC_ha"] >= .10 and r["V_ha_min"]/6 >= 3.),
            H2=r["H2_g"], USD=chi_phi_chuyen(p, r)["tong"]+quy_soc(p, r),
            SOC=100*r["SOC_min"], U=u, C=r["I_bat_peak_C"], FC=r["fc_dV_uV"], pin=pin_gia(p, r),
            Ucat=r["V_cat_min"]/6, Uha=r["V_ha_min"]/6, SOC_ha=100*r["SOC_ha"],
            hut=r["t_bat_infeasible_s"], tat=int(r["t_h2_empty_s"] is not None),
            Ccat=p.sc.C_lim, Cha=p.sc.C_lim_ha or p.sc.C_lim,
            Etran=nang_luong(sc) if p.sc.on else 0., Ecat=xa(["khoi_dong","cat_canh","hover","chuyen_tiep"]),
            Eha=xa(["chuyen_ve","ha_canh"]), Ethieu_s=r.get("t_sc_short_s",0.),
            dSoA=r.get("sc_dSoA",0.), I_tu=r.get("I_sc_cell_max",0.)*p.sc.n_p))
    return kq


def viec(a, g):
    for T in NHIET:
        for i in HAT:
            yield a, g, T, i, "goc"
            if T in (15,-5):
                yield a, g, T, i, "khoi"
            if T == -5:
                for thu in ("hong", "Hall", "shunt", "ha_lai", "R20", "loc17", "loc150"):
                    yield a, g, T, i, thu


if __name__ == "__main__":
    a, g = int(sys.argv[1]), sys.argv[2]
    assert g in GIO
    Path("mau").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex, open(f"mau/{a}-{g}.csv", "w", encoding="utf8") as f:
        for j, ds in enumerate(ex.map(mot, viec(a, g))):
            if not j:
                w = csv.DictWriter(f, fieldnames=list(ds[0]))
                w.writeheader()
            w.writerows(ds)
            if j % 10 == 0:
                print("Đã chạy nhóm", j+1, flush=True)
