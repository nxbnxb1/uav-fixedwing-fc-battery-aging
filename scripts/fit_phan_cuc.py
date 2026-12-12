"""Fit đường phân cực một stack 300 W trên 12 điểm đọc từ Q25 Fig. 6 (25 °C, RH 50%, H₂ 0,7 bar).

Dạng Larminie–Dicks ([Do24] Eq. 25), thay ln(i) bằng ln(1 + i/i0) để V(0) hữu hạn (mo_hinh.md §5.1).
Kết quả được ghi vào uavsim/params.py (FuelCell.E0 ... n_conc). Chạy: python scripts/fit_phan_cuc.py
"""
import numpy as np
from scipy.optimize import least_squares
I=np.array([0,0.7,1.3,2.0,3.0,4.0,5.3,6.7,8.2,9.8,10.6,12.2])
V=np.array([34.0,33.0,31.4,30.5,29.6,29.2,28.8,27.9,26.7,25.6,25.0,23.8])
def f(p,i):
    E0,A,i0,R,m,n=p
    return E0-A*np.log(1+i/i0)-R*i-m*np.exp(n*i)
def res(p): return f(p,I)-V
p0=[34.0,0.5,0.1,0.5,1.97e-4,0.5]
r=least_squares(res,p0,bounds=([25,0,1e-4,0,0,0],[40,5,10,2,5,2]))
p=r.x; e=res(p)
print("params E0,A,i0,R,m,n =",np.round(p,5))
print("RMSE V=%.3f  max|err|=%.3f"%(np.sqrt(np.mean(e**2)),np.abs(e).max()))
for i,v,ee in zip(I,V,e): print(f"{i:5.1f} {v:5.1f} {ee:+.2f}")
# So sánh: bộ tham số Aerostack ([Do24] Table 3), chỉ với i > 0
E0,A,R,m,n=30.48,0.4947,0.5002,1.972e-4,0.5002
ii=I[1:];va=E0-A*np.log(ii)-R*ii-m*np.exp(n*ii)
print("Aerostack RMSE (i>0) = %.3f"%np.sqrt(np.mean((va-V[1:])**2)))
# Điểm làm việc 237 W (kiểm tra H₂, mo_hinh.md §8.2)
ig=np.linspace(0.01,12.2,5000);P=ig*f(p,ig);k=np.argmin(abs(P-237));print("237W at I=%.2f V=%.2f"%(ig[k],f(p,ig[k])))
print("Pmax on 0..12.2 A = %.1f W"%P.max())
