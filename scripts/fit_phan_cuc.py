"""Fit đường phân cực một stack 300 W trên 12 điểm đọc từ Q25 Fig. 6 (25 °C, RH 50%, H₂ 0,7 bar).

Dạng Larminie–Dicks ([Do24] Eq. 25), thay ln(i) bằng ln(1 + i/i0) để V(0) hữu hạn (mo_hinh.md §5.1).
Chú ý: nghiệm tự do chạm biên R = 0 do hạng tử ln và exp hấp thụ độ dốc tuyến tính; có thể đặt
ràng buộc R >= 0.05 để giữ ý nghĩa vật lý điện trở ohmic. Chạy: python scripts/fit_phan_cuc.py
"""
import numpy as np
from scipy.optimize import least_squares

I = np.array([0.0, 0.7, 1.3, 2.0, 3.0, 4.0, 5.3, 6.7, 8.2, 9.8, 10.6, 12.2])
V = np.array([34.0, 33.0, 31.4, 30.5, 29.6, 29.2, 28.8, 27.9, 26.7, 25.6, 25.0, 23.8])


def f(p, i):
    E0, A, i0, R, m, n = p
    return E0 - A * np.log(1.0 + i / i0) - R * i - m * np.exp(n * i)


def res(p):
    return f(p, I) - V


def fit_curve(R_min=0.0):
    p0 = [34.0, 0.5, 0.1, max(0.2, R_min), 1.97e-4, 0.5]
    r = least_squares(res, p0, bounds=([25, 0, 1e-4, R_min, 0, 0], [40, 5, 10, 2, 5, 2]))
    p = r.x
    e = res(p)
    rmse = np.sqrt(np.mean(e ** 2))
    print(f"[R_min={R_min}] params E0,A,i0,R,m,n =", np.round(p, 5))
    print("  RMSE V=%.4f  max|err|=%.4f" % (rmse, np.abs(e).max()))
    ig = np.linspace(0.01, 12.2, 5000)
    P = ig * f(p, ig)
    k = np.argmin(np.abs(P - 237.0))
    print("  237W at I=%.2f A, V=%.2f V | Pmax=%.1f W" % (ig[k], f(p, ig[k]), P.max()))
    return p, e


if __name__ == "__main__":
    p_free, e_free = fit_curve(R_min=0.0)
    for i, v, ee in zip(I, V, e_free):
        print(f"  I={i:5.1f}  V={v:5.1f}  err={ee:+.2f}")
    print("-" * 55)
    fit_curve(R_min=0.05)

    # So sánh: bộ tham số Aerostack ([Do24] Table 3), chỉ với i > 0
    E0, A, R, m, n = 30.48, 0.4947, 0.5002, 1.972e-4, 0.5002
    ii = I[1:]
    va = E0 - A * np.log(ii) - R * ii - m * np.exp(n * ii)
    print("Aerostack RMSE (i>0) = %.3f" % np.sqrt(np.mean((va - V[1:]) ** 2)))
