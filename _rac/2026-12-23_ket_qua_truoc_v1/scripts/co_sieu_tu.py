"""Kiểm tra cỡ siêu tụ BCAP0350 chuỗi 10S khi cắt đỉnh dòng pin lúc cất cánh (mo_hinh §5.4).

Nhu cầu: phần công suất pin vượt ngưỡng 3C, 4C trong nhiệm vụ 2 h (EMS bám tải).
Siêu tụ: C nối tiếp ESR, xả công suất hằng qua DC/DC từ 25,2 V xuống 12,6 V (điện áp cực).
Hiệu suất DC/DC 0,9 là GIẢ THIẾT, chưa có nguồn (mục mở #13).
"""
import os
import sys

import numpy as np

GOC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, GOC)
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402

C0, ESR0, M_CELL, N_S = 350.0, 3.2e-3, 0.060, 10   # datasheet Maxwell BC 1017105.4
V_MAX, V_MIN, ETA = 25.2, 12.6, 0.9                # ETA: giả thiết

# (tên, hệ số điện dung, hệ số ESR)
MUC = [("mới", 1.0, 1.0),
       ("SoA = 1 theo [Kv15] Eq. 4-5", 0.80, 1 / 0.7),
       ("hết tuổi thọ theo datasheet", 0.80, 2.0)]


def xa(P, T, n_p, kC, kR, dt=0.01):
    """Trả (thời gian giữ được [s], dòng lớn nhất mỗi cell [A], tổn hao ESR [Wh])."""
    C, R = C0 * kC * n_p / N_S, ESR0 * kR * N_S / n_p
    p, V, t, Imax, ton = P / ETA, V_MAX, 0.0, 0.0, 0.0
    while t < T:
        d = V * V - 4 * R * p
        if d < 0:
            break
        i = (V - d ** 0.5) / (2 * R)
        if V - i * R < V_MIN:
            break
        Imax = max(Imax, i / n_p)
        ton += i * i * R * dt / 3600
        V -= i * dt / C
        t += dt
    return min(t, T), Imax, ton


def main():
    prof = build_profile(Params(), Scenario(t_cruise=2 * 3600))
    out, _ = run_mission(System(Params()), prof, ems.LoadFollowing())
    dong = ["Cỡ siêu tụ BCAP0350, chuỗi 10S, cắt đỉnh lúc cất cánh (mo_hinh §5.4)",
            "Hiệu suất DC/DC 0,9 là giả thiết.", ""]
    for c in (4, 3):
        vuot = np.clip(out["P_bat"] - c * 32 * out["V_bat"], 0, None)
        E, P = vuot.sum() / 3600, vuot.max()
        T = E * 3600 / P
        dong.append(f"Giữ pin dưới {c}C: cần {E:.2f} Wh, đỉnh {P:.0f} W, tương đương {T:.1f} s ở công suất đỉnh")
        for ten, kC, kR in MUC:
            for n in (1, 2, 3):
                t, i, ton = xa(P, T, n, kC, kR)
                kq = "ĐỦ " if t >= T - 0.02 else "HỤT"
                dong.append(f"  {ten:30s} 10S{n}P ({n * N_S * M_CELL:.1f} kg cell): {kq} giữ {t:4.1f} s, "
                            f"dòng max {i:4.0f} A/cell, tổn hao ESR {ton:.2f} Wh")
        dong.append("")
    s = "\n".join(dong)
    print(s)
    with open(os.path.join(GOC, "ket_qua", "co_sieu_tu.txt"), "w", encoding="utf-8") as f:
        f.write(s)


if __name__ == "__main__":
    main()
