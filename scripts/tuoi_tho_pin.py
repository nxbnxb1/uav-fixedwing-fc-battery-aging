"""Tuổi thọ pack pin khi bay UAV, theo mô hình LCO khớp từ số đo (mo_hinh §6.3, §8.12).

Mỗi nhiệm vụ gồm phần sạc xả khi bay và phần cất giữ tới chuyến sau. Hết tuổi thọ: mất 20% dung lượng.
Trạng thái bay lấy từ một nhiệm vụ mô phỏng với pin mới (🟡: bỏ qua phản hồi của lão hoá lên cách pin làm việc).
Chạy: python scripts/tuoi_tho_pin.py → ket_qua/tuoi_tho_pin.txt
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim.battery import LCODegradation  # noqa: E402
from uavsim.params import CAL_SETS  # noqa: E402

P = Params()
L = []


def ra(s=""):
    print(s); L.append(s)


def tuoi_tho(s, efc_dod=None, **kw):
    """(số chuyến, số năm, tỉ lệ % do cất giữ, % tăng điện trở) khi mất 20% dung lượng."""
    p = P.with_(**{"bata." + k: v for k, v in kw.items()})
    d = LCODegradation(p)
    n, buoc = 0, max(1, int(round(5 / p.bata.ngay_moi_chuyen)))
    while d.S_loss < p.bata.S_EoL and n * p.bata.ngay_moi_chuyen < 365 * 40:
        if efc_dod:
            d.cat_kho(buoc * p.bata.ngay_moi_chuyen, p.bata.T_store, p.bata.SOC_store)
            d.chu_ky(buoc * efc_dod[0], efc_dod[1], 25.0)
        else:
            d.apply_mission(buoc * s["Ah_throughput"], s["SOC_min"], 0, 0, T=s["T_eq_S_K"], n=buoc)
        n += buoc
    return n, n * p.bata.ngay_moi_chuyen / 365, 100 * d.q_cal / (d.q_cal + d.q_cyc), d.R_inc


def dong(ten, r):
    ra(f"  {ten:58s} {r[0]:6d} chuyến  {r[1]:5.1f} năm   cất giữ {r[2]:3.0f}%   điện trở +{r[3]:.0f}%")


NV = {}
for ten, h in (("2 h", 2), ("3 h (pin gánh cuối chuyến)", 3)):
    _, NV[ten] = run_mission(System(P), build_profile(P, Scenario(t_cruise=h * 3600)), ems.LoadFollowing())
    s = NV[ten]
    ra(f"Nhiệm vụ {ten}: pin quay vòng {s['Ah_throughput'] / 2 / P.bat.Q0:.2f} chu kỳ đầy tương đương, xả sâu {100 * (1 - s['SOC_min']):.0f}%, nhiệt độ tương đương {s['T_eq_S_K'] - 273.15:.0f} °C")
s2, s3 = NV["2 h"], NV["3 h (pin gánh cuối chuyến)"]
ra("\nA. Mỗi ngày một chuyến 2 h, đổi cách cất giữ")
for T in (15, 25, 35, 45):
    for soc in (0.5, 1.0):
        dong(f"cất ở {T} °C, SOC {soc:.0%}", tuoi_tho(s2, T_store=float(T), SOC_store=soc))
ra("\nB. Đổi mật độ bay (cất 25 °C, SOC 50%)")
for ten, s in NV.items():
    for ng in (0.25, 1.0, 7.0):
        dong(f"nhiệm vụ {ten}, {ng:g} ngày một chuyến", tuoi_tho(s, ngay_moi_chuyen=ng))
ra("\nC. Độ bất định của mô hình (chuyến 2 h và 3 h, mỗi ngày một chuyến, cất 25 °C, SOC 50%)")
for ten, s in (("2 h", s2), ("3 h", s3)):
    for z, bo in CAL_SETS.items():
        dong(f"{ten}: bộ hệ số cất giữ z = {z}", tuoi_tho(s, **{k[5:]: v for k, v in bo.items()}))
    for k, v in (("q_knee", 8.0), ("q_knee", 20.0), ("n_dod", 1.0), ("n_dod", 3.0)):
        dong(f"{ten}: {k} = {v}", tuoi_tho(s, **{k: v}))
ra("\nD. Cách cất giữ có lợi bao nhiêu, theo từng bộ hệ số (chuyến 2 h, mỗi ngày một chuyến)")
for z, bo in CAL_SETS.items():
    for T, soc in ((25.0, 1.0), (25.0, 0.5), (15.0, 0.5), (40.0, 1.0)):
        dong(f"z = {z}: cất {T:.0f} °C, SOC {soc:.0%}", tuoi_tho(s2, T_store=T, SOC_store=soc, **{k[5:]: v for k, v in bo.items()}))
ra("\nGhi chú: dữ liệu cất kho chỉ dài 8 tháng, nên mọi tuổi thọ trên 1 năm ở đây là NGOẠI SUY.")
open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "tuoi_tho_pin.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
