"""Tự đo mức già trước mỗi chuyến rồi đặt mức pin chừa lại: có sai số cảm biến thì còn bay an toàn không (mo_hinh §8.18).

Mỗi chuyến: lấy ngẫu nhiên mức già (FC 40–120% ngưỡng, 60–95% do cất kho; pin mất 2–18%), sai số đo, một trong bốn chuỗi gió đo thật.
"Không đo" = hệ thống tin pin còn 32 Ah. Đạt = SOC thật thấp nhất ≥ 0,30 và không hết H2. Các cách dùng chung một bộ chuyến.
Tham số: 1 = cách đặt dự trữ; 2 = loại cảm biến; 3 = độ nhạy với sai số đo và gió mạnh.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np  # noqa: E402
from bay_trong_gio import gio  # noqa: E402
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim.do_muc_gia import CAM_BIEN, CamBien, P_max_fc, do_pin, du_tru  # noqa: E402

P, N = Params(), 48
THAT = ["RAAVEN vừa", "RAAVEN mạnh", "BLUECAT5 vừa", "BLUECAT5 mạnh"]
PF = {}


def ho_so(g):
    if g not in PF:
        PF[g] = build_profile(P, Scenario(t_cruise=7200, h_cruise=100.0, gio=gio(g)))
    return PF[g]


def chuyen(a):
    """a = (số chuyến, cách, biên hoặc mức cố định, cảm biến, gió hoặc None)"""
    i, cach, bien, cb, g = a
    r0, rs = np.random.default_rng(1000 + i), np.random.default_rng(5000 + i)
    x, w, s = r0.uniform(0.4, 1.2), r0.uniform(0.6, 0.95), r0.uniform(2, 18)
    g = g or THAT[i % 4]
    y = System(P)
    y.fc_dV = x * P.fca.dV_EoL
    y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = w * y.fc_dV, s, 3.3 * s
    Q = y.bat_aging.Q()
    Pm = P_max_fc(P, y.fc_dV, y.fc_kho)
    if cach == "co_dinh":
        Qd, k, lech, R, bay = P.bat.Q0, 1.0, 0.0, bien, True
    else:
        if cb is None:
            Qd, k, lech, Pd = Q, 1.0, 0.0, Pm
        else:
            Qd, k, lech = do_pin(Q, cb, rs)
            Pd = Pm * (1 + rs.uniform(-1, 1) * cb.P_fc)
        R, bay = du_tru(P, ho_so("êm"), Qd, Pd, bien=bien)          # kế hoạch lập theo tải khi êm
    e = ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=R, sai_Q=Qd / (k * Q), lech_I=lech / Qd)
    r = run_mission(y, ho_so(g), e, record=False)[1]
    return r["SOC_min"], r["H2_g"], R, bay, Qd / Q - 1, r["t_h2_empty_s"] is not None


def main():
    L = []

    def ra(s=""):
        print(s, flush=True); L.append(s)
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    sh = CAM_BIEN["shunt"]
    if phan == "1":
        KB = [(f"không đo, chừa cố định {int(100 * c)}%", "co_dinh", c, None, None) for c in (0.35, 0.45, 0.55, 0.65)]
        KB += [(f"đo đúng tuyệt đối, biên {int(100 * b)}%", "do", b, None, None) for b in (0.0, 0.05)]
    elif phan == "2":
        KB = [(f"{t}, biên {int(100 * b)}%", "do", b, c, None) for t, c in CAM_BIEN.items() for b in (0.05, 0.10)]
    else:
        KB = [(f"shunt, sai số OCV ±{int(1e3 * v)} mV/cell, biên 5%", "do", 0.05, CamBien(sh.lech_I, sh.he_so_I, sh.P_fc, v), None) for v in (0.005, 0.02)]
        KB += [(f"shunt, sai số công suất FC ±{int(100 * v)}%, biên 5%", "do", 0.05, CamBien(sh.lech_I, sh.he_so_I, v), None) for v in (0.02, 0.10)]
        KB += [(f"shunt, gió Dryden vừa, biên {int(100 * b)}%", "do", b, sh, "Dryden vừa") for b in (0.05, 0.15)]
    with ProcessPoolExecutor() as ex:
        if phan == "1":
            ra("0. PIN HỤT Ở ĐÂU: FC êm chừa 35%, bay êm, FC 100% ngưỡng (80% do cất), pin mất 15%")
            y = System(P)
            y.fc_dV = P.fca.dV_EoL; y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc = 0.8 * y.fc_dV, 15.0, 49.5
            h = ho_so("êm")
            o, _ = run_mission(y, h, ems.ChiaTai(P_pin=220.0, tau=60.0, hoi=True, SOC_giu=0.35))
            c = np.where(h["phase"] == "hanh_trinh")[0]
            k = c[np.argmax(o["soc"][c] <= 0.35)]
            ra(f"   FC phát tối đa {P_max_fc(P, y.fc_dV, y.fc_kho):.0f} W trên bus, tải hành trình {h['P_load'][c].mean():.0f} W; SOC chạm 0,35 ở phút {h['t'][k] / 60:.0f}, "
               f"cuối hành trình {o['soc'][c[-1]]:.3f}, sau hạ cánh {o['soc'][-1]:.3f}")
        ra(f"\n{phan}. {N} CHUYẾN 2 h NGẪU NHIÊN MỖI DÒNG")
        ds = list(ex.map(chuyen, [(i, *kb[1:]) for kb in KB for i in range(N)], chunksize=4))
    for j, kb in enumerate(KB):
        v = np.array([d for d in ds[j * N:(j + 1) * N]], float)
        b = v[:, 3] > 0
        dat = (v[:, 0] >= P.bat.SOC_min) & (v[:, 5] == 0)
        ra(f"  {kb[0]:50s} cho bay {b.sum():2d}/{N} | đạt {(dat & b).sum():2d}/{b.sum():2d} | SOC thấp nhất {v[b, 0].min():.2f}, phân vị 5% {np.percentile(v[b, 0], 5):.2f} | "
           f"H2 tb {v[b, 1].mean():4.1f} g | mức chừa {v[b, 2].min():.2f}–{v[b, 2].max():.2f} (tb {v[b, 2].mean():.2f}) | sai số Q đo {100 * v[:, 4].min():+.1f}…{100 * v[:, 4].max():+.1f}%"
           + (f" | không cho bay: {(~b).sum()}, trong đó bay vẫn đạt {(dat & ~b).sum()}" if (~b).any() else ""))
    open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", f"tu_do_muc_gia_{phan}.txt"), "w", encoding="utf-8").write("\n".join(L).lstrip("\n") + "\n")


if __name__ == "__main__":
    main()
