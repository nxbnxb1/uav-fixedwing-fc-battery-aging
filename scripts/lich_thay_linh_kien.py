"""Lịch thay linh kiện rẻ nhất mà vẫn bay được nhiệm vụ 2 h (mo_hinh §8.15).

Cách làm:
 1. Lập bảng: với mỗi mức già (FC, pin), mô phỏng nhiệm vụ để biết H2 cần, SOC thấp nhất, điện áp pin thấp nhất, mức già thêm.
 2. Chạy 20 năm theo bước 5 ngày. Linh kiện được thay khi chạm ngưỡng đặt trước, hoặc khi nhiệm vụ không còn bay được
    (thay cái rẻ nhất đủ làm bay lại được). Mỗi linh kiện già làm linh kiện kia đổi cách làm việc, qua bảng ở bước 1.
 Vùng có số đo: FC tới khoảng 120% ngưỡng ([Vi20] 67 mV, [Pa21] 73 mV; [Zh14] tới 125–187 mV nhưng công suất cực đại đã mất 29–42%); pin tới 20%. Xa hơn là ngoại suy.
 3. Quét ngưỡng thay, lấy chi phí mỗi năm thấp nhất (linh kiện + H2).
Cách bay: A = bám tải; B = pin gánh 220 W suốt chuyến (§8.14); E = "FC êm" (§8.16). Có hoặc không có siêu tụ 10S2P giữ pin dưới 4C
(với E thì siêu tụ còn lọc dao động dưới 20 s). Mọi chuyến bay trong gió đo thật (RAAVEN vừa), ở 100 m.
Cả ba linh kiện đều già khi cất kho. FC: 96 µV/ngày ([Pa21], [Zh14] khi mới lấy ra) hoặc 61 ([Zh14] sau phục hồi).
Siêu tụ thay theo thời gian cất (V giữ 2,52 V, 25 °C), không tính ảnh hưởng của siêu tụ già lên chuyến bay (§8.14 mục 3: 4C vẫn đủ).
"""
import itertools
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
from bay_trong_gio import gio  # noqa: E402
from uavsim import Params, Scenario, System, build_profile, ems, run_mission, with_supercap  # noqa: E402
from uavsim.battery import LCODegradation  # noqa: E402
from uavsim.params import FC_SETS  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua", "lich_thay_linh_kien.txt")
FCX, BX = np.array([0, 0.5, 1.0, 1.5, 2.0]), np.array([0.0, 10.0, 20.0, 30.0])
r_Q, H2_MAX, SOC_MIN = 3.3, 104.0, 0.30
GIA_H2, GIA_PIN, GIA_SC = 35.47e-3, 579.82 * 1.1, 20 * 10.64      # USD/g, USD, USD
NAM_SC = (5.8, 22.3)                                                # tuổi thọ siêu tụ, §8.13


HO = {}


def o(a):
    cach, sc, x, s = a
    p = Params().with_(**{**FC_SETS["khong_cat_giu"], "fc.H2_mass": 400.0})      # đủ H2 để biết lượng cần
    p = with_supercap(p, 2, C_lim=4.0, tau_loc=20.0 if cach == "E" else 0.0) if sc else p
    if sc not in HO:
        HO[sc] = build_profile(p, Scenario(t_cruise=7200, h_cruise=100.0, gio=gio("RAAVEN vừa")))
    y = System(p)
    y.fc_dV, y.bat_aging.S_loss, y.bat_aging.R_inc = x * p.fca.dV_EoL, s, r_Q * s
    r = run_mission(y, HO[sc], ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=0.35) if cach == "E" else ems.ChiaTai(P_pin=220.0 if cach == "B" else 0.0), record=False)[1]
    return [r["H2_g"], r["SOC_min"], 0.0 if r["t_bat_infeasible_s"] else r["V_bat_min"] / 6, r["fc_dV_uV"], r["Ah_throughput"], r["T_eq_S_K"], r["fc_breakdown_uV"]["chuyen_tai"]]


def tra(B, x, s):
    x, s = min(x, FCX[-1]), min(s, BX[-1])
    i, j = min(int(np.searchsorted(FCX, x, "right")) - 1, len(FCX) - 2), min(int(np.searchsorted(BX, s, "right")) - 1, len(BX) - 2)
    u, v = (x - FCX[i]) / (FCX[i + 1] - FCX[i]), (s - BX[j]) / (BX[j + 1] - BX[j])
    return (1 - u) * (1 - v) * B[i, j] + u * (1 - v) * B[i + 1, j] + (1 - u) * v * B[i, j + 1] + u * v * B[i + 1, j + 1]


def vong_doi(B, bo, ngay, tf, tb, gia_fc, V0=3.0, cung_luc=False, nam=20.0, xau=0.0, chg=1.0):
    """Trả (USD/năm tổng, linh kiện, số lần thay FC, pin mỗi 10 năm, tỉ lệ thời gian không bay được)."""
    p = Params().with_(**{**FC_SETS[bo], "bata.ngay_moi_chuyen": ngay})
    dt = max(5.0, ngay)
    n = dt / ngay
    fc, pin = 0.0, LCODegradation(p)
    nf, nb, h2, lk = 1, 1, 0.0, 0.0
    df, db = min(tf, 2.0), tb                                     # mức già lúc thay gần nhất, để tính giá trị còn lại
    t = 0.0
    be = lambda r: r[0] <= H2_MAX and r[1] >= SOC_MIN and r[2] >= V0
    while t < nam * 365:
        thay_f, thay_b = fc >= tf, pin.S_loss >= tb
        r = tra(B, 0.0 if thay_f else fc, 0.0 if thay_b else pin.S_loss)
        if not be(r):                                             # ngưỡng chưa tới nhưng không còn bay được
            for f2, b2 in ((thay_f, True), (True, thay_b), (True, True)):
                r = tra(B, 0.0 if f2 else fc, 0.0 if b2 else pin.S_loss)
                if be(r):
                    thay_f, thay_b = f2, b2
                    break
            else:
                return None                                       # mới tinh cũng không bay được
        if cung_luc and (thay_f or thay_b):
            thay_f = thay_b = True
            r = tra(B, 0.0, 0.0)
        if t > 0:
            nf, nb = nf + thay_f, nb + thay_b
            df, db = (fc if thay_f else df), (pin.S_loss if thay_b else db)
        if thay_f:
            fc = 0.0
        if thay_b:
            pin = LCODegradation(p)
        fc += (n * ((r[3] - (1 - chg) * r[6]) * p.fca.k_dung + xau) + dt * p.fca.v_ngay) / p.fca.dV_EoL
        pin.apply_mission(n * r[4], r[1], 0, 0, T=r[5], n=n)
        h2 += n * r[0] * GIA_H2
        t += dt
    y = t / 365
    # trừ phần giá trị còn lại của linh kiện đang dùng để các lịch so được với nhau
    lk = (nf - max(0, 1 - fc / max(df, 1e-9))) * gia_fc + (nb - max(0, 1 - pin.S_loss / max(db, 1e-9))) * GIA_PIN
    return (lk + h2) / y, lk / y, 10 * (nf - 1) / y, 10 * (nb - 1) / y


def main():
    L = []

    def ra(x=""):
        print(x, flush=True); L.append(x)
    K = [(c, sc) for c in "ABE" for sc in (False, True)]
    viec = [(c, sc, x, s) for c, sc in K for x in FCX for s in BX]
    with ProcessPoolExecutor() as ex:
        kq = list(ex.map(o, viec, chunksize=4))
    T = {k: np.array(kq[i * 20:(i + 1) * 20]).reshape(5, 4, 7) for i, k in enumerate(K)}
    ten = {k: f"{dict(A='bám tải', B='pin gánh 220 W', E='FC êm')[k[0]]}, {'có' if k[1] else 'không'} siêu tụ" for k in K}
    ra("1. NHIỆM VỤ 2 h CÒN BAY ĐƯỢC KHÔNG, theo mức già (hàng: FC % ngưỡng 10% điện áp; cột: pin mất 0 / 10 / 20 / 30%)")
    for k in K:
        ra(f"  {ten[k]}")
        for i, x in enumerate(FCX):
            o_ = []
            for j in range(4):
                h, s, v = T[k][i, j, :3]
                loi = ("H2 " if h > H2_MAX else "") + ("SOC " if s < SOC_MIN else "") + ("V" if v < 3.0 else "")
                o_.append(f"{h:5.0f} g {v:.2f} V {('x ' + loi) if loi else 'ok':8s}")
            ra(f"    FC {x * 100:3.0f}%: " + " | ".join(o_))
    TF, TB = (0.5, 0.75, 1.0, 1.2, 1.5, 2.0), (10.0, 15.0, 20.0, 25.0, 30.0)
    ra("\n2. LỊCH THAY (USD mỗi năm, gồm H2). Giá FC: 3 stack × 2.000 USD (stack rời) và 3 × 2.915 USD (trọn bộ)")
    for ngay, tn in ((1.0, "mỗi ngày 1 chuyến"), (0.25, "mỗi ngày 4 chuyến"), (7.0, "mỗi tuần 1 chuyến")):
        for bo, tb_ in (("co_cat_giu", "FC già khi cất 96 µV/ngày"), ("cat_giu_phuc_hoi", "FC già khi cất 61 µV/ngày (đã phục hồi)")):
            for gia in (6000.0, 8745.0):
                ra(f"\n  {tn}; {tb_}; FC {gia:.0f} USD")
                for k in K:
                    B = T[k]
                    sc = np.mean([GIA_SC / y for y in NAM_SC]) if k[1] else 0.0
                    quet = [(vong_doi(B, bo, ngay, f, b, gia), f, b) for f, b in itertools.product(TF, TB)]
                    quet = [q for q in quet if q[0]]
                    chuan, cung = vong_doi(B, bo, ngay, 1.0, 20.0, gia), vong_doi(B, bo, ngay, 1.0, 20.0, gia, cung_luc=True)
                    q = min([z for z in quet if z[1] <= 1.2 and z[2] <= 20.0], key=lambda z: z[0][0])     # vùng có số đo
                    qx = min(quet, key=lambda z: z[0][0])                                                  # ngoại suy
                    ra(f"    {ten[k]:32s} thay cùng lúc {cung[0] + sc:6.0f} | ngưỡng chung 100%/20% {chuan[0] + sc:6.0f} | tốt nhất trong vùng có số đo {q[0][0] + sc:6.0f} "
                       f"(FC {q[1] * 100:.0f}%, pin {q[2]:.0f}%; linh kiện {q[0][1] + sc:5.0f}; 10 năm thay FC {q[0][2]:.1f} lần, pin {q[0][3]:.1f} lần) "
                       f"| nếu tin ngoại suy {qx[0][0] + sc:6.0f} (FC {qx[1] * 100:.0f}%, pin {qx[2]:.0f}%)")
    ra("\n3. ĐỘ NHẠY (mỗi ngày 1 chuyến, FC có già khi cất, 6000 USD), lịch tốt nhất, USD mỗi năm")
    for k in K:
        dong = []
        for V0 in (2.8, 3.0, 3.2):
            q = [vong_doi(T[k], "co_cat_giu", 1.0, f, b, 6000.0, V0=V0) for f, b in itertools.product(TF[:4], TB[:3])]
            q = [z for z in q if z]
            dong.append(f"ngưỡng {V0} V/cell: " + (f"{min(z[0] for z in q):.0f}" if q else "không bay được"))
        q = [vong_doi(T[k], "co_cat_giu", 1.0, f, b, 6000.0, xau=80.0) for f, b in itertools.product(TF[:4], TB[:3])]
        dong.append(f"tắt FC sai cách (+80 µV mỗi chuyến): {min(z[0] for z in q if z):.0f}")
        for t, bo, chg in (("đổi tải không hại FC", "co_cat_giu", 0.0), ("đổi tải hại gấp đôi", "co_cat_giu", 2.0), ("FC già khi cất 61 µV/ngày", "cat_giu_phuc_hoi", 1.0), ("FC không già khi cất (trái số đo)", "khong_cat_giu", 1.0)):
            q = [vong_doi(T[k], bo, 1.0, f, b, 6000.0, chg=chg) for f, b in itertools.product(TF[:4], TB[:3])]
            dong.append(f"{t}: " + (f"{min(z[0] for z in q if z):.0f}" if any(q) else "không bay được"))
        ra(f"  {ten[k]:32s} " + " | ".join(dong))
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
