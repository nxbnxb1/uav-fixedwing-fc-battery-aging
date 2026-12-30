"""§9.11. Thử mức phụ theo một vỏ Maxwell công nghiệp quy đổi trên mỗi cell.
Nếu lợi ích điện áp mất ở mức này thì kết luận nhạy với vỏ, không suy khối lượng gá thực.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from qa_bbsp import KG, SOA, TUOI, GIO, HAT, cau_hinh, chay
from qa_chuyen import gio
from chung import (V_BAY, Scenario, build_profile, chi_phi_chuyen, dat_nhiem_vu,
                   dieu_khien, he, ho_so, pin_gia, quy_soc)

# 🟢 Maxwell 3003212.2 tr. 3 và 5, 0,63 kg cho 6 cell, gồm vỏ, bảng và cân bằng.
# 🟡 Quy đổi theo số cell, trừ khối lượng cell đã tính. Không lắp module 16 V.
M_GOI, N = .63, 6


def mot(v):
    a,g,T,i=v
    p=cau_hinh("BB")
    phu=p.sc.n_p*p.sc.n_s*(M_GOI/N-p.sc.m_cell)
    p=p.with_(**{"plat.m_extra":p.sc.mass+phu})
    assert abs(p.plat.m_extra-(KG+p.sc.n_p*p.sc.n_s*M_GOI/N))<1e-9
    y=he(p,TUOI[a],SOA[a])
    w,ten=gio(g,i,0)
    h=build_profile(p,Scenario(t_cruise=7200.,h_cruise=100.,V_a=V_BAY,gio=w,dT=T-15))
    e,cho=dieu_khien("HS",p,ho_so(p,dT=T-15),y)
    o,r=chay(y,h,e,True)
    u=r["V_bat_min"]/6
    dat=not dat_nhiem_vu(p,r) and not r["ngoai_cong"] and not r["t_bat_empty_s"]
    return dict(tuoi=a,gio=g,nhiet=T,hat=i,chuyen=ten,ma="Vo",kg=p.plat.m_extra,cho=int(cho),
                dat=int(dat),dat335=int(dat and u>=3.35),H2=r["H2_g"],USD=chi_phi_chuyen(p,r)["tong"]+quy_soc(p,r),
                SOC=r["SOC_min"]*100,U=u,C=r["I_bat_peak_C"],FC=r["fc_dV_uV"],pin=pin_gia(p,r),
                Ucat=r["V_cat_min"]/6,Uha=r["V_ha_min"]/6)


if __name__=="__main__":
    Path("vo").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex, open("vo/vo.csv","w",encoding="utf8") as f:
        for j,r in enumerate(ex.map(mot,[(a,g,T,i) for a in range(len(TUOI)) for g in GIO for T in (15,-5) for i in HAT])):
            if not j:
                w=csv.DictWriter(f,fieldnames=list(r))
                w.writeheader()
            w.writerow(r)
