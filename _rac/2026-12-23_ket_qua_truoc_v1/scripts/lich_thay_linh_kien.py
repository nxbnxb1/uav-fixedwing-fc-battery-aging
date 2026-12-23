"""Lịch thay linh kiện rẻ nhất mà vẫn bay được nhiệm vụ 2 h (mo_hinh §8.15).

Cách làm:
 1. Lập bảng: với mỗi mức già (FC, pin), mô phỏng nhiệm vụ để biết H2 cần, SOC thấp nhất, điện áp pin thấp nhất, mức già thêm.
 2. Chạy 20 năm theo bước 5 ngày. Linh kiện được thay khi chạm ngưỡng đặt trước, hoặc khi nhiệm vụ không còn bay được
    (thay cái rẻ nhất đủ làm bay lại được). Mỗi linh kiện già làm linh kiện kia đổi cách làm việc, qua bảng ở bước 1.
 Vùng có số đo: FC tới khoảng 120% ngưỡng ([Vi20] 67 mV, [Pa21] 73 mV; [Zh14] tới 125–187 mV nhưng công suất cực đại đã mất 29–42%); pin tới 20%. Xa hơn là ngoại suy.
 3. Quét ngưỡng thay, lấy chi phí mỗi năm thấp nhất (linh kiện + H2).
Cách bay: A = bám tải; E = "FC êm" (§8.16). Có hoặc không có siêu tụ 10S2P giữ pin dưới 4C
(với E thì siêu tụ còn lọc dao động dưới 20 s). Mọi chuyến bay trong gió đo thật (RAAVEN vừa), ở 100 m.
Cả ba linh kiện đều già khi cất kho. FC: 96 µV/ngày ([Pa21], [Zh14] khi mới lấy ra) hoặc 61 ([Zh14] sau phục hồi).
Từ v0.12 phần già do cất kho sụt nhiều hơn khi dòng lớn ([Zh14], §6.1). Bảng lập ở hai đầu (toàn bộ do chạy, toàn bộ do cất), nội suy theo tỉ lệ.
Tham số: 96 (mặc định) hoặc 61 = µV/cell/ngày khi cất; thêm "sc" = có siêu tụ. Kết quả: lich_thay_linh_kien[_61][_sieu_tu].txt.
"FC êm" thử bốn mức dự trữ pin; "dự trữ theo mức già" = ở mỗi thời điểm lấy mức thấp nhất còn đạt nhiệm vụ.
Cách B (pin gánh cố định) đã bỏ: kém ở v0.10–v0.11 và không đạt khi FC già do cất.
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

MUC = "61" if "61" in sys.argv[1:] else "96"
BO = {"96": "co_cat_giu", "61": "cat_giu_phuc_hoi"}[MUC]
OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua", "lich_thay_linh_kien" + ("_61" if MUC == "61" else "") + ("_sieu_tu" if "sc" in sys.argv[1:] else "") + ".txt")
SC, CACH = "sc" in sys.argv[1:], ("A", "E35", "E45", "E55", "E65")
FCX, BX = np.array([0, 0.5, 1.0, 1.5, 2.0]), np.array([0.0, 10.0, 20.0, 30.0])
r_Q, H2_MAX, SOC_MIN = 3.3, 104.0, 0.30
GIA_H2, GIA_PIN, GIA_SC = 35.47e-3, 579.82 * 1.1, 20 * 10.64      # USD/g, USD, USD
NAM_SC = (5.8, 22.3)                                                # tuổi thọ siêu tụ, §8.13


HO = {}


def o(a):
    cach, sc, w, x, s, bo = a
    p = Params().with_(**{**FC_SETS["khong_cat_giu"], "fc.H2_mass": 400.0, "fca.g_kho": Params().with_(**FC_SETS[bo]).fca.g_kho})      # đủ H2 để biết lượng cần
    p = with_supercap(p, 2, C_lim=4.0, tau_loc=20.0 if cach[0] == "E" else 0.0) if sc else p
    if sc not in HO:
        HO[sc] = build_profile(p, Scenario(t_cruise=7200, h_cruise=100.0, gio=gio("RAAVEN vừa")))
    y = System(p)
    y.fc_dV, y.bat_aging.S_loss, y.bat_aging.R_inc = x * p.fca.dV_EoL, s, r_Q * s
    y.fc_kho = w * y.fc_dV
    r = run_mission(y, HO[sc], ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=int(cach[1:]) / 100) if cach[0] == "E" else ems.ChiaTai(P_pin=0.0), record=False)[1]
    return [r["H2_g"], r["SOC_min"], 0.0 if r["t_bat_infeasible_s"] else r["V_bat_min"] / 6, r["fc_dV_uV"], r["Ah_throughput"], r["T_eq_S_K"], r["fc_breakdown_uV"]["chuyen_tai"]]


def be(r, V0=3.0):
    return r[0] <= H2_MAX and r[1] >= SOC_MIN and r[2] >= V0


def tra(B, x, s, w=0.0):
    B = (1 - w) * B[0] + w * B[1]
    x, s = min(x, FCX[-1]), min(s, BX[-1])
    i, j = min(int(np.searchsorted(FCX, x, "right")) - 1, len(FCX) - 2), min(int(np.searchsorted(BX, s, "right")) - 1, len(BX) - 2)
    u, v = (x - FCX[i]) / (FCX[i + 1] - FCX[i]), (s - BX[j]) / (BX[j + 1] - BX[j])
    return (1 - u) * (1 - v) * B[i, j] + u * (1 - v) * B[i + 1, j] + (1 - u) * v * B[i, j + 1] + u * v * B[i + 1, j + 1]


def chon(Bs, x, s, w, V0):
    """Kết quả của mức dự trữ thấp nhất còn đạt; không mức nào đạt thì trả mức cao nhất."""
    for B in Bs:
        r = tra(B, x, s, w)
        if be(r, V0):
            return r
    return r


def vong_doi(B, bo, ngay, tf, tb, gia_fc, V0=3.0, cung_luc=False, nam=20.0, xau=0.0, chg=1.0, deu=False, z=1.0, doi=None, B2=None):
    """Trả (USD/năm tổng, linh kiện, số lần thay FC, pin mỗi 10 năm, tỉ lệ thời gian không bay được)."""
    # z < 1: FC già chậm dần, mức già = D0·(phần tuyến tính/D0)^z, giữ nguyên ở D0 = 67 mV, nơi có số đo ([Vi20], [Pa21])
    D0 = 67.1e3 / Params().fca.dV_EoL
    cong = lambda a: D0 * (a / D0) ** z if a > 0 else 0.0
    thang = lambda x: D0 * (x / D0) ** (1 / z) if x > 0 else 0.0
    # doi: từ mức già FC này trở lên thì đổi sang bảng B2 (cách bay khác)
    bang = lambda x: B2 if doi is not None and x >= doi else B
    p = Params().with_(**{**FC_SETS[bo], "bata.ngay_moi_chuyen": ngay})
    dt = max(5.0, ngay)
    n = dt / ngay
    fc, fa, kho, pin = 0.0, 0.0, 0.0, LCODegradation(p)                   # kho: phần của fc do cất
    nf, nb, h2, lk = 1, 1, 0.0, 0.0
    df, db = min(tf, 2.0), tb                                     # mức già lúc thay gần nhất, để tính giá trị còn lại
    t = 0.0
    while t < nam * 365:
        thay_f, thay_b = fc >= tf, pin.S_loss >= tb
        w = 0.0 if deu or not fa else kho / fa
        r = chon(bang(0.0 if thay_f else fc), 0.0 if thay_f else fc, 0.0 if thay_b else pin.S_loss, w, V0)
        if not be(r, V0):                                             # ngưỡng chưa tới nhưng không còn bay được
            for f2, b2 in ((thay_f, True), (True, thay_b), (True, True)):
                r = chon(bang(0.0 if f2 else fc), 0.0 if f2 else fc, 0.0 if b2 else pin.S_loss, w, V0)
                if be(r, V0):
                    thay_f, thay_b = f2, b2
                    break
            else:
                return None                                       # mới tinh cũng không bay được
        if cung_luc and (thay_f or thay_b):
            thay_f = thay_b = True
            r = chon(bang(0.0), 0.0, 0.0, 0.0, V0)
        if t > 0:
            nf, nb = nf + thay_f, nb + thay_b
            df, db = (fc if thay_f else df), (pin.S_loss if thay_b else db)
        if thay_f:
            fc = fa = kho = 0.0
        if thay_b:
            pin = LCODegradation(p)
        fa += (n * ((r[3] - (1 - chg) * r[6]) * p.fca.k_dung + xau) + dt * p.fca.v_ngay) / p.fca.dV_EoL
        kho += dt * p.fca.v_ngay / p.fca.dV_EoL
        fc = cong(fa)
        pin.apply_mission(n * r[4], r[1], 0, 0, T=r[5], n=n)
        h2 += n * r[0] * GIA_H2
        t += dt
    y = t / 365
    # trừ phần giá trị còn lại của linh kiện đang dùng để các lịch so được với nhau
    lk = (nf - max(0, 1 - fa / max(thang(df), 1e-9))) * gia_fc + (nb - max(0, 1 - pin.S_loss / max(db, 1e-9))) * GIA_PIN
    return (lk + h2) / y, lk / y, 10 * (nf - 1) / y, 10 * (nb - 1) / y


def main():
    L = []

    def ra(x=""):
        print(x, flush=True); L.append(x)
    viec = [(c, SC, w, x, s, BO) for c in CACH for w in (0.0, 1.0) for x in FCX for s in BX if not (w and x == 0)]
    with ProcessPoolExecutor() as ex:
        kq = dict(zip([(v[0], v[2], v[3], v[4]) for v in viec], ex.map(o, viec, chunksize=3)))
    T = {c: np.array([[[kq[(c, w if x else 0.0, x, s)] for s in BX] for x in FCX] for w in (0.0, 1.0)]) for c in CACH}
    E = [T[c] for c in CACH[1:]]
    PA = {"bám tải": [T["A"]], **{f"FC êm, dự trữ cố định {c[1:]}%": [T[c]] for c in CACH[1:]}, "FC êm, dự trữ theo mức già": E}
    ra(f"FC già khi cất {MUC} µV/cell/ngày; {'CÓ' if SC else 'KHÔNG'} siêu tụ")
    ra("\n1. NHIỆM VỤ 2 h, theo mức già (hàng: FC % ngưỡng 10% điện áp; cột: pin mất 0 / 10 / 20 / 30%)")
    for w in (0, 1):
        ra(f"  FC già {('do chạy (trừ đều)', 'do cất kho (sụt nhiều khi dòng lớn)')[w]}")
        for ten, B in (("bám tải", [T["A"]]), ("FC êm, mức dự trữ thấp nhất còn đạt", E)):
            ra(f"   {ten}")
            for i, x in enumerate(FCX):
                o_ = []
                for j in range(4):
                    dat = [n for n, b in enumerate(B) if be(b[w, i, j])]
                    n = dat[0] if dat else len(B) - 1
                    h, s_, v = B[n][w, i, j, :3]
                    loi = ("H2 " if h > H2_MAX else "") + ("SOC " if s_ < SOC_MIN else "") + ("V" if v < 3.0 else "")
                    o_.append((f"dự trữ {CACH[n + 1][1:]}% " if B is E else "") + f"{h:4.0f} g {v:.2f} V {('x ' + loi) if loi else 'ok':8s}")
                ra(f"    FC {x * 100:3.0f}%: " + " | ".join(o_))
    TF, TB = (0.5, 0.75, 1.0, 1.2, 1.5, 2.0), (10.0, 15.0, 20.0, 25.0, 30.0)
    them = np.mean([GIA_SC / y for y in NAM_SC]) if SC else 0.0

    def quet(B, ngay, gia, tf=TF[:4], tb=TB[:3], bo=BO, **k):
        q = [(vong_doi(B, bo, ngay, f, b, gia, **k), f, b) for f, b in itertools.product(tf, tb)]
        q = [z for z in q if z[0]]
        return min(q, key=lambda z: z[0][0]) if q else None
    ra("\n2. LỊCH THAY (USD mỗi năm, gồm H2). Giá FC: 3 stack × 2.000 USD (stack rời) và 3 × 2.915 USD (trọn bộ)")
    for ngay, tn in ((1.0, "mỗi ngày 1 chuyến"), (0.25, "mỗi ngày 4 chuyến"), (7.0, "mỗi tuần 1 chuyến")):
        for gia in (6000.0, 8745.0):
            ra(f"\n  {tn}; FC {gia:.0f} USD")
            for ten, B in PA.items():
                q, qx, d0 = quet(B, ngay, gia), quet(B, ngay, gia, TF, TB), quet(B, ngay, gia, deu=True)
                c = vong_doi(B, BO, ngay, q[1], q[2], gia, cung_luc=True)
                ra(f"    {ten:30s} tốt nhất trong vùng có số đo {q[0][0] + them:6.0f} (FC {q[1] * 100:.0f}%, pin {q[2]:.0f}%; 10 năm thay FC {q[0][2]:.1f} lần, pin {q[0][3]:.1f} lần)"
                   f" | cùng ngưỡng nhưng thay cùng lúc {c[0] + them:6.0f} | nếu FC trừ đều như trước v0.12 {d0[0][0] + them:6.0f} | ngoại suy {qx[0][0] + them:6.0f} (FC {qx[1] * 100:.0f}%, pin {qx[2]:.0f}%)")
    ra("\n3. ĐỘ NHẠY (mỗi ngày 1 chuyến, 6000 USD), lịch tốt nhất, USD mỗi năm")
    for ten, B in PA.items():
        dong = []
        for t, k in (("ngưỡng 2,8 V/cell", dict(V0=2.8)), ("3,2 V/cell", dict(V0=3.2)), ("tắt FC sai cách (+80 µV mỗi chuyến)", dict(xau=80.0)),
                     ("đổi tải không hại FC", dict(chg=0.0)), ("đổi tải hại gấp đôi", dict(chg=2.0))):
            q = quet(B, 1.0, 6000.0, **k)
            dong.append(f"{t}: " + (f"{q[0][0] + them:.0f}" if q else "không bay được"))
        ra(f"  {ten:30s} " + " | ".join(dong))
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
