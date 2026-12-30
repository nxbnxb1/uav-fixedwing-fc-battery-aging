"""Ý 40, mở rộng NC12. Kiểm tra việc chỉ mang tụ khi không còn bay được bằng HS.
Nếu không giảm chi phí 60 tháng ngay cả khi miễn phí tụ, không đề nghị lắp theo kỳ.
So cùng chuỗi gió trong từng cặp. Không tìm tối ưu toàn cục của lịch thay.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import numpy as np
from qa_bbsp import GIO, HAT, NHIET, cau_hinh, chay, dat_dong
from qa_chuyen import gio
from chung import (GIA_H2, GIA_FC, GIA_PIN, P_max_fc, V_BAY, Scenario, build_profile,
                   dat_nhiem_vu, dieu_khien, du_ap, he, ho_so)
from uavsim.battery import LCODegradation
from uavsim.chi_phi import GIA_DIEN
from uavsim.supercap import rate_SoA

THANG = 365/12  # NC12, một chuyến mỗi ngày
SO_THANG = 60  # NC12
PIN_THAY, PIN_TOT = 18., 10.  # NC12


@lru_cache(maxsize=12)
def ho_so_gio(ma, T, g, i):
    p = cau_hinh(ma)
    return build_profile(p, Scenario(t_cruise=7200., h_cruise=100., V_a=V_BAY,
                                     gio=gio(g,i,0)[0], dT=T-15))


@lru_cache(maxsize=160)
def thu(ma,T,g,i,x,kho,s,soa):
    p = cau_hinh(ma)
    y = he(p,(x,kho/x if x else 0.,s),soa)
    ke = ho_so(p,dT=T-15)
    pm = P_max_fc(p,y.fc_dV,y.fc_kho)
    e,_ = dieu_khien("HS",p,ke,y,deu_ca_vtol=False if ma=="BB" else None)
    if ma=="BB":
        a,b = dat_dong(p,y,ke,T,soa,(y.bat_aging.Q(),pm,y.bat_aging.R()),e.SOC_giu)
        p = p.with_(**{"sc.C_lim":a,"sc.C_lim_ha":b})
        y = he(p,(x,kho/x if x else 0.,s),soa)
    _,s0 = chay(y,ke,e,p.sc.on)
    if (du_ap((s0["V_cat_min"]/6,s0["V_ha_min"]/6))<0 or
            s0["SOC_ha"] < e.SOC_giu-.01 or s0["t_bat_infeasible_s"] or s0.get("ngoai_cong",0)):
        return None
    _,r = chay(y,ho_so_gio(ma,T,g,i),e,p.sc.on)
    if dat_nhiem_vu(p,r) or r.get("ngoai_cong",0) or r["t_bat_empty_s"]:
        return None
    return r


def lich(v):
    T,g,i = v
    p = cau_hinh("HS")
    ds = []
    for linh_hoat in (False,True):
        d = LCODegradation(p)
        x = kho = soa = tong = h2 = 0.
        for t in range(SO_THANG):
            # Kiểm tra cùng kịch bản gió đã biết như một phép đối chiếu ngoại tuyến.
            def chon(x,kho,s):
                if s>=PIN_THAY:
                    return None,False
                a = thu("HS",T,g,i,x,kho,s,soa)
                if a is not None or not linh_hoat or s<PIN_TOT or soa>=1:
                    return a,False
                b = thu("BB",T,g,i,x,kho,s,soa)
                return b,b is not None
            r,lap = chon(x,kho,d.S_loss)
            pin = fc = 0
            if r is None:
                moi,_ = chon(x,kho,0.)
                if moi is not None and d.S_loss>=PIN_TOT:
                    d,r,pin = LCODegradation(p),moi,1
                else:
                    x = kho = 0.
                    fc = 1
                    r,lap = chon(x,kho,d.S_loss)
                    if r is None:
                        d,pin = LCODegradation(p),1
                        r,lap = chon(x,kho,0.)
            if r is not None:
                h2 += THANG*r["H2_g"]
                tong += pin*GIA_PIN + fc*GIA_FC + THANG*(r["H2_g"]*GIA_H2 + r["Ah_nap"]*22.8/0.9/1000*GIA_DIEN)
            ds.append(dict(nhiet=T,gio=g,hat=i,ma="LinhHoat" if linh_hoat else "HS",thang=t,
                           lap=int(lap),doi_pin=pin,doi_fc=fc,dat=int(r is not None),x=x,
                           mat=d.S_loss,soa=soa,USD=tong,H2=h2))
            if r is None:
                break
            them = p.fca.v_ngay*THANG/p.fca.dV_EoL
            x += THANG*r["fc_dV_uV"]/p.fca.dV_EoL + them
            kho += them
            d.apply_mission(THANG*r["Ah_throughput"],r["SOC_min"],1,0,T=r["T_eq_S_K"],n=THANG,
                            Ah_nap=THANG*r["Ah_nap"],SOC_end=r["SOC_end"])
            dat = 24-r["gio_bay"] if lap else 24
            soa += THANG*(r.get("sc_dSoA",0.)+dat*rate_SoA(p.sc,p.sc.V_store,p.sc.T_store))
    return ds


if __name__=="__main__":
    import sys
    T = int(sys.argv[1])
    assert T in NHIET
    Path("bo_sung").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex, open(f"bo_sung/lich{T}.csv","w",encoding="utf8") as f:
        for j,ds in enumerate(ex.map(lich,[(T,g,i) for g in GIO for i in HAT])):
            if j==0:
                w = csv.DictWriter(f,fieldnames=list(ds[0]))
                w.writeheader()
            w.writerows(ds)
            print("Đã so cặp lịch",j+1,flush=True)
