"""NC4. Pin đã già thì cất cánh và hạ cánh thẳng đứng còn an toàn không; khi nào phải thay pin; sấy pin và siêu tụ giúp tới đâu.

Tiêu chí: điện áp pin ≥ 3,0 V/cell ở mọi pha của chuyến 2 giờ (pin nguội dần khi bay, hạ cánh lúc pin gần cạn). Bay êm, cách bay HS chừa 35%, FC đã già (x = 1,2).
Siêu tụ: 10S2P đã già hết mức (SoA = 1), kèm DC/DC 0,52 kg ([Vic]), đỡ phần dòng pin vượt giới hạn C đặt trước.
Mọi dòng "siêu tụ" dùng giới hạn C TỐT NHẤT cho đúng điều kiện đó (dò trong LUOI_C), không phải một ngưỡng đặt tay; siêu tụ được nạp đầy lại trong hành trình.
Phần:
 1 = điện áp thấp nhất lúc cất và lúc hạ cánh theo nhiệt độ ngoài trời × mức mất dung lượng, và mức mất lớn nhất còn cho phép với từng biện pháp;
 2 = khoảng bất định của mức mất cho phép khi các hệ số điện trở và toả nhiệt chạy trong khoảng của chúng, và hệ số nào quyết định; tham số: 2 <số bộ> <nhiệt độ>;
 3 = số nhánh, khối lượng DC/DC và mức già của siêu tụ.
Kết quả: ket_qua/nc4_cat_ha_canh_<phần>.txt
"""
import sys
from dataclasses import replace
import numpy as np
from chung import Ghi, Params, chay_song_song, dieu_khien, he, ho_so, run_mission
from uavsim import with_supercap

BP = ("bay luôn", "sấy tới 25 °C", "sấy + bọc cách nhiệt", "siêu tụ")
KHONG = 40.0
LUOI_C = (3.5, 3.75, 4.0, 4.25, 4.5, 5.0)


def V(v):
    """(V/cell thấp nhất lúc cất, lúc hạ, SOC lúc hạ, công thức có cho bay)."""
    kw, T, s, bp, T_h, sc = v
    p = Params().with_(**dict(kw))
    if bp.startswith("sấy"):
        p = p.with_(**{"batt.dT0": max(25.0 - T, 0.0), **({"batt.h": 2.0} if "bọc" in bp else {})})
    if bp == "siêu tụ":
        C, m, soa, n = sc or (3.0, 0.52, 1.0, 2)
        p = with_supercap(p.with_(**{"sc.m_dcdc": m}), n, C_lim=C)
    y = he(p, (1.2, 0.8, s), soa=(sc or (0, 0, 1.0, 0))[2])
    h = ho_so(p, None, T_h, T - 15.0)
    e, cho = dieu_khien("HS", p, h, y)
    r = run_mission(y, h, e, record=False)[1]
    kho = r["t_bat_infeasible_s"] > 0
    return 0.0 if kho else r["V_cat_min"] / 6, 0.0 if kho else r["V_ha_min"] / 6, r["SOC_ha"], cho


def cho_phep(v):
    """% dung lượng mất lớn nhất mà điện áp vẫn ≥ V0 ở mọi pha; −1 nếu pin mới cũng không đạt; 40 nghĩa là ≥ 40."""
    kw, T, bp, V0, sc = v
    if bp == "siêu tụ":
        cau = sc or (0.52, 1.0, 2)                            # (kg DC/DC, SoA, số nhánh)
        ok = lambda s: any(min(V((kw, T, s, bp, 2.0, (C, *cau)))[:2]) >= V0 for C in LUOI_C)
    else:
        ok = lambda s: min(V((kw, T, s, bp, 2.0, None))[:2]) >= V0
    if not ok(0.0):
        return -1.0
    a, b = 0.0, KHONG
    if ok(b):
        return b
    for _ in range(5):
        giua = 0.5 * (a + b)
        a, b = (giua, b) if ok(giua) else (a, giua)
    return a


def so(x):
    return "không" if x < 0 else "≥ 40" if x >= KHONG else f"{x:.0f}"


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    ra = Ghi(f"nc4_cat_ha_canh_{phan}")
    TT = (-10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 25.0, 35.0)
    if phan == "1":
        S = (0.0, 10.0, 20.0, 30.0)
        viec = [((), T, s, b, 2.0, None) for b in BP[:3] for s in S for T in TT]
        kq = dict(zip(viec, chay_song_song(V, viec, 4)))
        vs = [((), T, s, BP[3], 2.0, (C, 0.52, 1.0, 2)) for s in S for T in TT for C in LUOI_C]
        ks = dict(zip(vs, chay_song_song(V, vs, 6)))
        for s in S:
            for T in TT:
                kq[((), T, s, BP[3], 2.0, None)] = max((ks[((), T, s, BP[3], 2.0, (C, 0.52, 1.0, 2))] for C in LUOI_C), key=lambda x: min(x[:2]))
        ra("V/cell thấp nhất lúc cất cánh / lúc hạ cánh, chuyến 2 giờ. Cột: nhiệt độ ngoài trời " + ", ".join(f"{T:.0f}" for T in TT) + " °C")
        for b in BP:
            ra(f" {b}")
            for s in S:
                ra(f"   pin mất {s:2.0f}%: " + "  ".join(f"{kq[((), T, s, b, 2.0, None)][0]:.2f}/{kq[((), T, s, b, 2.0, None)][1]:.2f}" for T in TT))
        viec = [((), T, b, V0, None) for V0 in (3.0, 3.2) for b in BP for T in TT]
        kq = dict(zip(viec, chay_song_song(cho_phep, viec, 2)))
        for V0 in (3.0, 3.2):
            ra(f"\n% dung lượng mất lớn nhất còn giữ ≥ {V0} V/cell ở mọi pha (hệ số danh nghĩa; trên 20% là ngoài vùng có số đo)")
            for b in BP:
                ra(f"   {b:22s} " + "  ".join(f"{so(kq[((), T, b, V0, None)]):>6s}" for T in TT))
    elif phan == "2":
        from scipy.stats import qmc, spearmanr
        K = {"bat.R0": (0.007, 0.023), "batt.f_ct": (0.25, 0.80), "batt.n_bv": (1.0, 4.0), "bata.he_so_r": (1.0, 2.4), "batt.h": (8.0, 18.0), "batt.E_s": (5000.0, 8000.0)}
        N = int(sys.argv[2]) if len(sys.argv) > 2 else 200
        X = qmc.scale(qmc.LatinHypercube(len(K), seed=1).random(N), *zip(*K.values()))
        ra(f"{N} bộ hệ số (siêu khối Latin): " + "; ".join(f"{k} {a:g}–{b:g}" for k, (a, b) in K.items()))
        ra("% dung lượng mất lớn nhất còn giữ ≥ 3,0 V/cell: phân vị 10 / 50 / 90%, và tỉ lệ bộ hệ số mà pin mới cũng không đạt")
        Ts = tuple(float(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else (-5.0, 5.0, 15.0)
        if len(sys.argv) > 3:
            ra.ten += f"_{Ts[0]:.0f}C"
        viec = [(tuple(zip(K, map(float, x))), T, b, 3.0, None) for x in X for T in Ts for b in ("bay luôn", "sấy tới 25 °C", "siêu tụ")]
        kq = dict(zip(viec, chay_song_song(cho_phep, viec, 3)))
        for b in ("bay luôn", "sấy tới 25 °C", "siêu tụ"):
            for T in Ts:
                z = np.array([kq[(tuple(zip(K, map(float, x))), T, b, 3.0, None)] for x in X])
                rk = sorted(((abs(spearmanr(X[:, j], z)[0]), spearmanr(X[:, j], z)[0], k) for j, k in enumerate(K)), reverse=True)
                q = np.quantile(z, (0.1, 0.5, 0.9))
                ra(f"   {b:16s} {T:4.0f} °C: {so(q[0]):>6s} / {so(q[1]):>6s} / {so(q[2]):>6s} | pin mới không đạt {100 * (z < 0).mean():3.0f}% | quyết định nhất: " + ", ".join(f"{k} ({r:+.2f})" for _, r, k in rk[:3]))
        for T in Ts:                                          # so từng cặp cùng bộ hệ số, không chỉ so phân vị
            zl, zs = (np.array([kq[(tuple(zip(K, map(float, x))), T, b, 3.0, None)] for x in X]) for b in ("bay luôn", "siêu tụ"))
            ra(f"   {T:.0f} °C: siêu tụ cho phép pin già hơn bay luôn (từ 1 điểm % trở lên) ở {100 * (zs > zl + 1).mean():.0f}% số bộ, kém hơn ở {100 * (zs < zl - 1).mean():.0f}%, còn lại ngang nhau")
    else:
        ra("Siêu tụ 10S, giới hạn dòng tốt nhất cho từng ô (dò " + ", ".join(f"{c:g}" for c in LUOI_C) + "C): % dung lượng pin mất lớn nhất còn giữ ≥ 3,0 V/cell. Cột: " + ", ".join(f"{T:.0f}" for T in TT[:6]) + " °C")
        ra("   bay luôn, không siêu tụ                         " + "  ".join(f"{so(x):>6s}" for x in chay_song_song(cho_phep, [((), T, "bay luôn", 3.0, None) for T in TT[:6]])))
        cau = [(m, soa, n) for n in (1, 2, 3, 4) for m, soa in ((0.0, 0.0), (0.52, 0.0), (0.52, 1.0))]
        viec = [((), T, "siêu tụ", 3.0, c) for c in cau for T in TT[:6]]
        kq = dict(zip(viec, chay_song_song(cho_phep, viec, 1)))
        for c in cau:
            ra(f"   {c[2]}P, DC/DC {c[0]:.2f} kg, {'mới' if c[1] == 0 else 'già hết mức'}: ".ljust(52) + "  ".join(f"{so(kq[((), T, 'siêu tụ', 3.0, c)]):>6s}" for T in TT[:6]))
    ra.luu()


if __name__ == "__main__":
    main()
