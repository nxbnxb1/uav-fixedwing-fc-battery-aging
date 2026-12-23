"""Phân tích độ nhạy một biến một lúc (OAT) cho mọi siêu tham số 🔵 (mo_hinh.md §8.4).

Mỗi siêu tham số được đặt ở hai đầu khoảng, các tham số khác giữ danh nghĩa. Chỉ số:
SOC thấp nhất, H₂ dùng, ΔV_FC mỗi nhiệm vụ, và tuổi thọ (số nhiệm vụ đến EoL của FC / pin).
Chạy: python scripts/do_nhay_mot_bien.py [giờ_hành_trình]
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim import Params, HYPER, Scenario, build_profile, System, run_mission, run_lifetime, ems

t_cr = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
sc = Scenario(t_cruise=t_cr * 3600)
E = ems.LoadFollowing()


def metrics(p):
    prof = build_profile(p, sc)
    _, s = run_mission(System(p), prof, E, record=False)
    sys_, _ = run_lifetime(p, prof, E, missions_per_block=50)
    n_fc = sys_.n_missions if sys_.SOH_fc <= 0 else None
    n_bat = sys_.n_missions if sys_.SOH_bat <= 0 else None
    return s["SOC_min"], s["H2_g"], s["fc_dV_uV"], n_fc, n_bat


print(f"Hành trình {t_cr} h, EMS bám tải. N_EoL: số nhiệm vụ đến khi FC hoặc pin chạm EoL (khối 50 nhiệm vụ)")
print(f"{'tham số':18s} {'giá trị':>10s} {'SOC_min':>8s} {'H2 g':>6s} {'ΔV µV':>7s} {'N_EoL':>12s}")
from uavsim.params import FC_SETS  # noqa: E402
GOC = {"bata.model": "CA15", **FC_SETS["cu"]}   # kết quả đã lưu tính với CA15
base = metrics(Params().with_(**GOC))
print(f"{'danh nghĩa':18s} {'':>10s} {base[0]:8.3f} {base[1]:6.1f} {base[2]:7.2f} "
      f"{('FC ' + str(base[3])) if base[3] else ('pin ' + str(base[4])):>12s}")
for key, (lo, hi, _) in HYPER.items():
    for v in (lo, hi):
        m = metrics(Params().with_(**{**GOC, key: v}))
        n = ("FC " + str(m[3])) if m[3] else ("pin " + str(m[4]))
        print(f"{key:18s} {str(v):>10s} {m[0]:8.3f} {m[1]:6.1f} {m[2]:7.2f} {n:>12s}")
