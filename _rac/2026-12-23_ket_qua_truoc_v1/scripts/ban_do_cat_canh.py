"""Pin đã già thì cất cánh thế nào: bay luôn, sấy pin, dùng siêu tụ hay phải thay (mo_hinh §8.21).

Mô phỏng cất cánh (khởi động, cất, treo, chuyển tiếp) theo mức mất dung lượng của pin và nhiệt độ ngoài trời.
Cách xử lý: bay luôn; sấy pin tới 25 °C dưới đất; siêu tụ 10S2P giữ pin dưới 4C hoặc 3,5C (lấy mức tốt hơn; có tính khối lượng cell, chưa tính DC/DC); cả hai.
FC đã già (100% ngưỡng, 80% do cất kho). Điện trở pin tăng 3,3% cho mỗi 1% dung lượng mất (§6.3).
Phần 3: đo điện trở có sai số thì dự đoán điện áp sai bao nhiêu, cần biên bao nhiêu.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np  # noqa: E402
from uavsim import Params, Scenario, System, build_profile, ems, run_mission, with_supercap  # noqa: E402

P0 = Params()
CACH = ("bay luôn", "sấy 25 °C", "siêu tụ", "sấy + siêu tụ")
TT = (-10, -5, 0, 5, 10, 15, 20, 25, 30, 35)
MAT = np.arange(0, 41, 2.0)


def V_min(mat, T, cach, he_so_R=1.0, r_Q=3.3):
    kq = []
    for C in ((4.0, 3.5) if "siêu tụ" in cach else (None,)):
        p = with_supercap(P0, 2, C_lim=C) if C else P0
        if "sấy" in cach and T < 25:
            p = p.with_(**{"batt.dT0": 25.0 - T})
        y = System(p)
        y.fc_dV = p.fca.dV_EoL
        y.fc_kho, y.bat_aging.S_loss = 0.8 * y.fc_dV, mat
        y.bat_aging.R_inc = 100 * ((1 + r_Q * mat / 100) * he_so_R - 1)
        r = run_mission(y, build_profile(p, Scenario(t_cruise=60, dT=T - 15.0)), ems.ChiaTai(P_pin=0.0), record=False)[1]
        kq.append(0.0 if r["t_bat_infeasible_s"] else r["V_bat_min"] / 6)
    return max(kq)


def hang(a):
    T, cach, rq = a
    return [V_min(m, T, cach, r_Q=rq) for m in MAT]


def doan(i):
    r = np.random.default_rng(900 + i)
    m, T = r.uniform(2, 22), r.uniform(0, 30)
    v = V_min(m, T, "bay luôn")
    return [v] + [V_min(m, T, "bay luôn", he_so_R=1 + e) for e in (-0.05, -0.10, -0.15)]


def nguong(v, V0):
    """Mức mất dung lượng lớn nhất còn đạt V0 (nội suy)."""
    v = np.array(v)
    if v[0] < V0:
        return None
    k = np.argmax(v < V0) if (v < V0).any() else 0
    return float(MAT[-1]) if k == 0 else float(MAT[k - 1] + (v[k - 1] - V0) / (v[k - 1] - v[k]) * 2.0)


def main():
    L = []

    def ra(s=""):
        print(s, flush=True); L.append(s)
    viec = [(T, c, 3.3) for c in CACH for T in TT] + [(T, "bay luôn", rq) for rq in (2.5, 4.5) for T in TT]
    with ProcessPoolExecutor() as ex:
        B = dict(zip(viec, ex.map(hang, viec)))
        D = np.array(list(ex.map(doan, range(160), chunksize=8)))
    f = lambda x: "  – " if x is None else (" >40" if x >= 40 else f"{x:4.0f}")
    for V0 in (3.0, 3.2):
        ra(f"1. PIN ĐƯỢC PHÉP MẤT TỐI ĐA BAO NHIÊU % DUNG LƯỢNG mà cất cánh vẫn trên {V0} V/cell (– = pin mới cũng không đạt)")
        ra("   ngoài trời (°C):          " + " ".join(f"{T:4d}" for T in TT))
        for c in CACH:
            ra(f"   {c:25s} " + " ".join(f(nguong(B[(T, c, 3.3)], V0)) for T in TT))
        ra()
    ra("2. ĐỘ NHẠY VỚI TỈ LỆ TĂNG ĐIỆN TRỞ (bay luôn, 3,0 V/cell): điện trở tăng 2,5 / 3,3 / 4,5% cho mỗi 1% dung lượng mất")
    for rq in (2.5, 3.3, 4.5):
        ra(f"   {rq}: " + " ".join(f(nguong(B[(T, 'bay luôn', rq)], 3.0)) for T in TT))
    ra("\n3. ĐO ĐIỆN TRỞ THẤP HƠN THẬT: 160 trường hợp ngẫu nhiên (pin mất 2–22%, 0–30 °C), luật: bay nếu điện áp dự đoán ≥ 3,0 V + biên")
    for j, e in enumerate((5, 10, 15)):
        o = []
        for bien in (0.0, 0.05, 0.10, 0.15, 0.20, 0.30):
            bay = D[:, j + 1] >= 3.0 + bien
            o.append(f"biên {bien:.2f} V: bay {bay.sum()}, trong đó sụt dưới 3,0 V {(bay & (D[:, 0] < 3.0)).sum()}")
        ra(f"   đo thấp hơn {e}%: " + " | ".join(o))
    ra(f"   (thật sự đạt: {(D[:, 0] >= 3.0).sum()}/160)")
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "ban_do_cat_canh.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
