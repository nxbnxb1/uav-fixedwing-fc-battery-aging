"""Phân tích độ nhạy một biến một lúc (OAT) cho mọi siêu tham số 🔵 (mo_hinh.md §8.4).

Đã sửa lỗi hiển thị 'pin None' khi đạt max_missions và dùng nội suy tuyến tính N_EoL cho khối cuối,
hỗ trợ cả hệ 3 nguồn (FC + Pin + Siêu tụ) với AdaptiveHealthEMS hoặc 2 nguồn LoadFollowing.
Chạy: python scripts/do_nhay_mot_bien.py [giờ_hành_trình] [ems: adaptive|bam_tai]
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim import Params, HYPER, Scenario, build_profile, System, run_mission, run_lifetime, ems

t_cr = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
mode = sys.argv[2] if len(sys.argv) > 2 else "adaptive"
sc = Scenario(t_cruise=t_cr * 3600, u20=7.7, h_cruise=200.0)


def make_ems():
    return ems.AdaptiveHealthEMS() if mode == "adaptive" else ems.LoadFollowing()


def fmt_eol(sys_):
    if sys_.n_missions_eol is None:
        return f">{sys_.n_missions}"
    n_str = f"{sys_.n_missions_eol:.0f}"
    who = []
    if sys_.SOH_fc <= 0:
        who.append("FC")
    if sys_.SOH_bat <= 0:
        who.append("pin")
    if sys_.SOH_sc <= 0:
        who.append("SC")
    return f"{'/'.join(who) or 'EoL'} {n_str}"


def metrics(p):
    prof = build_profile(p, sc)
    E = make_ems()
    _, s = run_mission(System(p), prof, E, record=False)
    sys_, _ = run_lifetime(p, prof, E, missions_per_block=50)
    return s["SOC_min"], s["H2_g"], s["fc_dV_uV"], fmt_eol(sys_)


print(f"Hành trình {t_cr} h, h=200 m, u20=7.7 m/s, EMS={mode}. N_EoL nội suy theo khối 50 nhiệm vụ.")
print(f"{'tham số':18s} {'giá trị':>10s} {'SOC_min':>8s} {'H2 g':>6s} {'ΔV µV':>7s} {'N_EoL':>14s}")
base = metrics(Params())
print(f"{'danh nghĩa':18s} {'':>10s} {base[0]:8.3f} {base[1]:6.1f} {base[2]:7.2f} {base[3]:>14s}")
for key, (lo, hi, _) in HYPER.items():
    for v in (lo, hi):
        m = metrics(Params().with_(**{key: v}))
        print(f"{key:18s} {str(v):>10s} {m[0]:8.3f} {m[1]:6.1f} {m[2]:7.2f} {m[3]:>14s}")
