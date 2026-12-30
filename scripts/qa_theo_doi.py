"""Ý 2. Khi công suất thực hiện bị kẹp liên tiếp, dùng công suất quan sát được
để đặt lại dự trữ một lần. Bác bỏ nếu không tăng số chuyến đạt so với HS cùng cảm biến.
Không ép kích thích, không suy công suất cực đại từ một điểm chưa bão hoà.
"""
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from qa_bbsp import GIO, HAT, NHIET, TUOI, cau_hinh, chay
from qa_chuyen import gio
from chung import (P_max_fc, V_BAY, Scenario, build_profile, chi_phi_chuyen, dat_nhiem_vu,
                   dieu_khien, he, ho_so, pin_gia, quy_soc)
from nc3_chua_pin import biet
from uavsim.do_muc_gia import CAM_BIEN


class TheoDoi:
    """Tín hiệu kẹp là so sánh lệnh sau giới hạn tốc độ với phản hồi bộ công suất.
    Đây là giả thiết có cờ bão hoà chính xác. Chỉ số công suất đưa vào HS có sai số.
    """
    def __init__(self, e, he_so, dat_lai):
        self.e, self.he_so, self.dat_lai = e, he_so, dat_lai

    def reset(self):
        self.e.reset()
        self.lenh = self.dem = self.do = 0
        self.pha = ""

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        if not self.do:
            kep = P_prev > 0 and self.lenh > P_prev + 1e-6
            self.dem = self.dem+1 if kep and self.pha==pha else 0
            if self.dem >= 2:  # 🟡 cần hai bước trong cùng pha để xác nhận kẹp lặp lại
                self.do = P_prev*eta_dc*self.he_so
                self.e.SOC_giu = self.dat_lai(self.do)
                self.e._ke = self.e._t  # tính lại công suất ở bước hành trình kế tiếp
        self.pha = pha
        self.lenh = self.e(P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=pha, P_max=P_max)
        return self.lenh


def mot(v):
    g,i,T = v
    p = cau_hinh("HS")
    ke = ho_so(p, dT=T-15)
    h = build_profile(p, Scenario(t_cruise=7200., h_cruise=100., V_a=V_BAY, gio=gio(g,i,0)[0], dT=T-15))
    ds = []
    for a,tuoi in enumerate(TUOI):
        y = he(p, tuoi)
        that = P_max_fc(p,y.fc_dV,y.fc_kho)
        for cb in ("shunt","Hall, không chỉnh 0"):
            (q,pm,r),lech = biet(cb,y,i)
            def lap(P):
                return dieu_khien("HS",p,ke,y,biet=(q,P,r),lech=lech)[0]
            def sua(P):
                return lap(P).SOC_giu
            # Hai biên tương quan. Cùng sai số tương đối của lần đo trước, hoặc đo lại độc lập.
            sai = CAM_BIEN[cb].P_fc
            he_so = np.random.default_rng(31000+i).uniform(1-sai,1+sai)
            for ma in ("HS","chung","doclap"):
                e = lap(pm)
                if ma != "HS":
                    e = TheoDoi(e,pm/that if ma=="chung" else he_so,sua)
                _,s = chay(y,h,e,False)
                do = getattr(e,"do",0.)
                ds.append(dict(tuoi=a,gio=g,hat=i,nhiet=T,cam=cb,ma=ma,Qd=q,Q=y.bat_aging.Q(),
                    Pm=that,Pd=pm,do=do,cap_nhat=int(do>0),sai=abs((do or pm)-that),
                    dat=int(not dat_nhiem_vu(p,s) and not s["t_bat_empty_s"]),
                    H2=s["H2_g"],USD=chi_phi_chuyen(p,s)["tong"]+quy_soc(p,s),
                    SOC=s["SOC_min"]*100,U=s["V_bat_min"]/6,C=s["I_bat_peak_C"],
                    FC=s["fc_dV_uV"],pin=pin_gia(p,s)))
    return ds


if __name__=="__main__":
    viec = [(g,i,T) for T in NHIET for g in GIO for i in HAT]
    Path("bo_sung").mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex, open("bo_sung/do.csv","w",encoding="utf8") as f:
        for j,ds in enumerate(ex.map(mot,viec)):
            if j==0:
                w=csv.DictWriter(f,fieldnames=list(ds[0]))
                w.writeheader()
            w.writerows(ds)
            if j%10==0:
                print("Đã so",j+1,"nhóm",flush=True)
