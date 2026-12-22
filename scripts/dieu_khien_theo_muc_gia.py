"""Khi nguồn đã già thì bay thế nào: so ba cách chia tải ở nhiều mức lão hoá (mo_hinh §8.14).

A. bám tải: FC gánh hết khi hành trình (EMS cơ sở).
B. pin gánh cố định: mức gánh chọn một lần khi hệ còn mới, không đổi khi hệ già.
C. theo mức già: trước mỗi chuyến chọn lại mức gánh của pin theo dung lượng và điện trở hiện tại.
Giả thiết: biết đúng mức già của nguồn (chưa làm phần ước lượng trong lúc bay).
Điều kiện hoàn thành: không hết H2, SOC ≥ 0,30, pin cấp đủ công suất, điện áp pin ≥ 3,0 V/cell (⚪ chưa có ngưỡng của hãng).
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim import Params, Scenario, System, build_profile, ems, run_mission, with_supercap  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua", "dieu_khien_theo_muc_gia.txt")
r_Q = 3.3                                    # % điện trở mỗi 1% dung lượng (§6.3, 25 °C)
MUC = [("mới", 0.0, 0.0), ("FC 50% EoL", 0.5, 0.0), ("FC 100% EoL", 1.0, 0.0), ("pin mất 10%", 0.0, 10.0),
       ("pin mất 20%", 0.0, 20.0), ("cả hai nửa đời (50%, 10%)", 0.5, 10.0), ("cả hai hết đời (100%, 20%)", 1.0, 20.0)]


def he(fc, s, soa=0.0, p=None):
    y = System(p or Params())
    y.fc_dV, y.bat_aging.S_loss, y.bat_aging.R_inc, y.sc_SoA = fc * y.p.fca.dV_EoL, s, r_Q * s, soa
    return y


def bay(y, gio, dieu_khien, **kw):
    return run_mission(y, build_profile(y.p, Scenario(t_cruise=gio * 3600, dt=1.0, **kw)), dieu_khien, record=False)[1]


def dat(s, V=3.0):
    loi = []
    if s["t_h2_empty_s"] is not None: loi.append(f"hết H2 phút {s['t_h2_empty_s'] / 60:.0f}")
    if s["SOC_min"] < 0.30: loi.append(f"SOC {s['SOC_min']:.2f}")
    if s["t_bat_infeasible_s"] > 0: loi.append("pin không đủ công suất")
    if s["V_bat_min"] / 6 < V: loi.append(f"{s['V_bat_min'] / 6:.2f} V/cell")
    return loi


def chon(y, gio, **kw):
    return ems.tim_P_pin(lambda P: bay(y, gio, ems.ChiaTai(P_pin=P), **kw))


def mot_muc(a):
    ten, fc, s, gio, kw, P_co_dinh = a
    y = he(fc, s)
    kq = []
    for c, P in (("A", 0.0), ("B", P_co_dinh), ("C", chon(y, gio, **kw))):
        r = bay(y, gio, ems.ChiaTai(P_pin=P), **kw)
        kq.append((c, P, r, dat(r)))
    return ten, kq


def tam_bay(a):
    """Thời gian hành trình dài nhất (phút) còn hoàn thành nhiệm vụ."""
    ten, fc, s, cach, P_co_dinh = a
    y = he(fc, s)
    lo, hi = 0.25, 5.0

    def duoc(g):
        P = {"A": 0.0, "B": P_co_dinh}.get(cach)
        P = chon(y, g) if P is None else P
        return not dat(bay(y, g, ems.ChiaTai(P_pin=P)), V=0.0)      # bỏ tiêu chí điện áp lúc cất cánh: không phụ thuộc thời gian bay
    if not duoc(lo):
        return ten, cach, 0.0
    for _ in range(8):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if duoc(m) else (lo, m)
    return ten, cach, lo * 60


def cat_canh(a):
    ten, s, soa, n_p, C = a
    p = with_supercap(Params(), n_p, C_lim=C) if n_p else Params()
    r = bay(he(0.0, s, soa, p), 0.1, ems.LoadFollowing())
    return ten, n_p, C, r["V_bat_min"] / 6, r.get("t_sc_short_s", 0)


def main():
    L = []

    def ra(x=""):
        print(x, flush=True); L.append(x)
    NV = [("2 h, ngày chuẩn", 2.0, {}), ("2 h, ngày nóng +15 K", 2.0, {"dT": 15.0}), ("2 h, bay cao 1000 m", 2.0, {"h_cruise": 1000.0}), ("2,5 h, ngày chuẩn", 2.5, {})]
    with ProcessPoolExecutor() as ex:
        P0 = list(ex.map(chon, [he(0, 0)] * len(NV), [n[1] for n in NV]))
        P2h = P0[0]
        ra(f"Mức pin gánh khi hệ còn mới, chuyến 2 h: {P2h:.0f} W trên bus (tải hành trình khoảng 715 W)")
        viec = [(m[0], m[1], m[2], g, kw, P0[i]) for i, (_, g, kw) in enumerate(NV) for m in MUC]
        kq = list(ex.map(mot_muc, viec))
        for i, (nv, _, _) in enumerate(NV):
            ra(f"\n1.{i + 1} Nhiệm vụ {nv}")
            for ten, k in kq[i * len(MUC):(i + 1) * len(MUC)]:
                ra(f"  {ten}")
                for c, P, r, loi in k:
                    ra(f"     {c}: pin gánh {P:4.0f} W | H2 {r['H2_g']:5.1f} g | SOC thấp nhất {r['SOC_min']:.2f} | {r['V_bat_min'] / 6:.2f} V/cell | FC già thêm {r['fc_dV_uV']:4.1f} µV | {'ĐẠT' if not loi else 'KHÔNG: ' + ', '.join(loi)}")
        ra("\n2. Thời gian hành trình dài nhất (phút), không xét điện áp lúc cất cánh")
        tb = {}
        for ten, c, t in ex.map(tam_bay, [(m[0], m[1], m[2], c, P2h) for m in MUC for c in "ABC"]):
            tb.setdefault(ten, {})[c] = t
        for ten, d in tb.items():
            ra(f"  {ten:28s} A {d['A']:4.0f}   B {d['B']:4.0f}   C {d['C']:4.0f}")
        ra("\n3. Cất cánh khi pin già: điện áp pin thấp nhất (V/cell) theo giới hạn dòng pin, siêu tụ 10S2P (tính cả 1,2 kg)")
        Cs = (3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0)
        for ten, s, soa in (("pin mới, siêu tụ mới", 0, 0.0), ("pin mất 10%", 10, 0.0), ("pin mất 20%", 20, 0.0), ("pin mất 20%, siêu tụ già (SoA 1)", 20, 1.0), ("pin mất 30%, siêu tụ già (SoA 1)", 30, 1.0)):
            r = list(ex.map(cat_canh, [(ten, s, soa, 0, 0)] + [(ten, s, soa, 2, C) for C in Cs]))
            tot = max(r[1:], key=lambda x: x[3])
            ra(f"  {ten:34s} không siêu tụ {r[0][3]:.2f} | " + "  ".join(f"{x[2]:.1f}C {x[3]:.2f}{'*' if x[4] else ''}" for x in r[1:]) + f" | tốt nhất ở {tot[2]:.1f}C")
        ra("  (* siêu tụ cạn trước khi hết đỉnh tải)")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
