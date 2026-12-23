"""Bay thử 2 h trong gió: gió đo thật (RAAVEN, BLUECAT5) và Dryden (MIL-F-8785C) nhẹ/vừa/mạnh ở 100 m (mo_hinh §8.16).

So ba cách chia tải: A bám tải; B pin gánh 220 W, FC bám phần còn lại; E "FC êm": như B nhưng FC chỉ bám phần đổi chậm hơn 60 s,
và khi pin xuống tới mức dự trữ 0,35 thì FC phát dư để nạp lại.
Thử thêm: nguồn đã già, bộ quản lý pin tin sai dung lượng, độ chặt của bộ điều khiển bay.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np  # noqa: E402
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim.gio import TECS, bay_ngang, chuoi_dryden  # noqa: E402
from uavsim.atmosphere import isa  # noqa: E402

G = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
KT = 0.5144
P, H, GIO = Params(), 7200, ["êm", "RAAVEN vừa", "RAAVEN mạnh", "BLUECAT5 vừa", "BLUECAT5 mạnh", "Dryden nhẹ", "Dryden vừa", "Dryden mạnh"]
L = []


def ra(s=""):
    print(s, flush=True); L.append(s)


def gio(ten):
    if ten == "êm":
        return None
    if ten.startswith("Dryden"):
        return chuoi_dryden(100.0, {"nhẹ": 15, "vừa": 30, "mạnh": 45}[ten.split()[1]] * KT, P.plat.V_cruise, H * 10 + 10, seed=1)
    d = np.load(os.path.join(G, f"gio_{ten.split()[0]}.npz"))
    k = ten.split()[0] + "_" + {"vừa": "vua", "mạnh": "manh"}[ten.split()[1]]
    return d[k + "_u"][:H * 10 + 10] / 100.0, d[k + "_w"][:H * 10 + 10] / 100.0


def pho(ten):
    """(σ_u, σ_w, các số liệu công suất và bám độ cao) với bộ điều khiển mặc định, chặt ×3, ×10."""
    g = gio(ten) or (np.zeros(H * 10 + 10),) * 2
    kq = []
    for hs in (1, 3, 10):
        r = bay_ngang(P, *g, isa(100.0)[2], k=TECS(he_so=hs))
        p = r["P"][60:]
        kq.append((p.mean(), p.std(), np.percentile(p, 99.9), np.abs(r["h"][60:]).max(), r["Va"][60:].min(), np.abs(np.diff(p)).mean()))
    return ten, g[0].std(), g[1].std(), kq


def bay(a):
    ten, cach, fc, s, sai, *kho = a
    y = System(P)
    y.fc_dV, y.bat_aging.S_loss, y.bat_aging.R_inc = fc * P.fca.dV_EoL, s, 3.3 * s
    y.fc_kho = (kho[0] if kho else 0.0) * y.fc_dV
    e = ems.ChiaTai(P_pin=220.0, tau=60.0, sai_Q=sai, hoi=True, SOC_giu=float(cach[1:] or 35) / 100) if cach[0] == "E" else ems.ChiaTai(P_pin=0.0 if cach == "A" else 220.0, sai_Q=sai)
    r = run_mission(y, build_profile(P, Scenario(t_cruise=H, h_cruise=100.0, gio=gio(ten))), e, record=False)[1]
    loi = [x for x, c in ((f"hết H2 phút {(r['t_h2_empty_s'] or 0) / 60:.0f}", r["t_h2_empty_s"] is not None), (f"SOC {r['SOC_min']:.2f}", r["SOC_min"] < 0.30),
                          (f"{r['V_bat_min'] / 6:.2f} V/cell", r["V_bat_min"] / 6 < 3.0)) if c]
    return a, r, loi


def dong(k):
    a, r, loi = k
    b = r["fc_breakdown_uV"]
    return (f"H2 {r['H2_g']:5.1f} g | SOC {r['SOC_min']:.2f} | {r['V_bat_min'] / 6:.2f} V | pin quay vòng {r['Ah_throughput']:5.1f} Ah | "
            f"FC già thêm {r['fc_dV_uV']:5.1f} µV (do đổi tải {b['chuyen_tai']:4.1f}) | {'ĐẠT' if not loi else 'KHÔNG: ' + ', '.join(loi)}")


def main():
    with ProcessPoolExecutor() as ex:
        ra("1. GIÓ VÀ CÔNG SUẤT ĐẨY KHI HÀNH TRÌNH (W; giữ độ cao 100 m, 21 m/s; ba độ chặt của bộ điều khiển TECS)")
        for ten, su, sw, kq in ex.map(pho, GIO):
            ra(f"  {ten:14s} σ_u {su:4.2f} σ_w {sw:4.2f} m/s | " + " | ".join(f"×{h}: tb {k[0]:4.0f}, σ {k[1]:4.0f}, đỉnh {k[2]:5.0f}, lệch cao {k[3]:4.1f} m, V thấp nhất {k[4]:4.1f}" for h, k in zip((1, 3, 10), kq)))
        ra("\n2. BA CÁCH CHIA TẢI, NGUỒN CÒN MỚI")
        for t, k in zip([(g, c) for g in GIO for c in "ABE"], ex.map(bay, [(g, c, 0.0, 0.0, 1.0) for g in GIO for c in "ABE"])):
            ra(f"  {t[0]:14s} {t[1]}: " + dong(k))
        ra("\n3. NGUỒN ĐÃ GIÀ (FC 100% ngưỡng, pin mất 15%)")
        ds = ["êm", "RAAVEN mạnh", "BLUECAT5 mạnh", "Dryden vừa", "Dryden mạnh"]
        for t, k in zip([(g, c) for g in ds for c in "ABE"], ex.map(bay, [(g, c, 1.0, 15.0, 1.0) for g in ds for c in "ABE"])):
            ra(f"  {t[0]:14s} {t[1]}: " + dong(k))
        ra("\n4. BIẾT SAI DUNG LƯỢNG PIN (RAAVEN mạnh, FC 50% ngưỡng, pin thật đã mất 15%)")
        S = [(1 / 0.85, "tin là pin còn mới"), (1.10, "tin cao hơn thật 10%"), (1.05, "cao hơn 5%"), (1.0, "biết đúng"), (0.95, "thấp hơn 5%"), (0.90, "thấp hơn 10%")]
        v = [(c, x, t) for c in "BE" for x, t in S]
        for (c, x, t), k in zip(v, ex.map(bay, [("RAAVEN mạnh", c, 0.5, 15.0, x) for c, x, _ in v])):
            ra(f"  {c} {t:22s}: " + dong(k))
        ra("\n5. NHƯ MỤC 3 NHƯNG 80% MỨC GIÀ CỦA FC LÀ DO CẤT KHO (sụt nhiều hơn khi dòng lớn, [Zh14]); FC 100% ngưỡng, pin mất 15%")
        ra("  (E45, E55, E65: FC êm với mức dự trữ pin 45, 55, 65% thay cho 35%)")
        C5 = ("A", "B", "E", "E45", "E55", "E65")
        for t, k in zip([(g, c) for g in ds for c in C5], ex.map(bay, [(g, c, 1.0, 15.0, 1.0, 0.8) for g in ds for c in C5])):
            ra(f"  {t[0]:14s} {t[1]:3s}: " + dong(k))
    open(os.path.join(G, "bay_trong_gio.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
