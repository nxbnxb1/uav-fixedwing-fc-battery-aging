"""Ước lượng khi nào phải thay từng linh kiện và chi phí mỗi năm (mo_hinh §8.13).

Tuổi thọ theo ngưỡng thông dụng: FC sụt 10% điện áp (59,5 mV/cell); pin mất 20% dung lượng; siêu tụ SoA = 1.
Đây là bước đầu: chưa xét linh kiện già làm linh kiện khác già nhanh hơn, chưa dùng tiêu chí "còn bay được không".
Giá: mo_hinh §8.10. FC tính giá trọn bộ vì không có giá stack rời. 1 EUR đổi ra USD để là tham số (mặc định 1,1, giả thiết).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from uavsim import Params, Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim.battery import LCODegradation  # noqa: E402
from uavsim.params import CAL_SETS, FC_SETS, V_SS_KHONG_KIEM_SOAT  # noqa: E402
from uavsim.supercap import rate_SoA  # noqa: E402

EUR = 1.1
GIA = {"FC": 3 * 2915.0, "pin": 579.82 * EUR, "siêu tụ": 20 * 10.64}
L = []


def ra(s=""):
    print(s); L.append(s)


def chay(p, h, dT):
    return run_mission(System(p), build_profile(p, Scenario(t_cruise=h * 3600, dT=dT)), ems.LoadFollowing(), record=False)[1]


def nam_fc(p, s, ngay):
    return p.fca.dV_EoL / (s["fc_dV_uV"] / ngay + p.fca.v_ngay) / 365


def nam_pin(p, s, ngay):
    p = p.with_(**{"bata.ngay_moi_chuyen": ngay})
    d, n, b = LCODegradation(p), 0, max(1, round(4 / ngay))
    while d.S_loss < p.bata.S_EoL and n * ngay < 365 * 40:
        d.apply_mission(b * s["Ah_throughput"], s["SOC_min"], 0, 0, T=s["T_eq_S_K"], n=b)
        n += b
    return n * ngay / 365


def khoang(v):
    return f"{min(v):4.1f}–{max(v):4.1f}"


KB = [("1 chuyến 2 h mỗi ngày, cất 25 °C", 2, 1.0, 25.0, 0.5, 0.0, False),
      ("4 chuyến 2 h mỗi ngày, cất 25 °C", 2, 0.25, 25.0, 0.5, 0.0, False),
      ("1 chuyến 2 h mỗi tuần, cất 25 °C", 2, 7.0, 25.0, 0.5, 0.0, False),
      ("1 chuyến 2 h mỗi ngày, trời nóng, cất 40 °C, pin sạc đầy", 2, 1.0, 40.0, 1.0, 15.0, False),
      ("1 chuyến 2 h mỗi ngày, tắt FC không kiểm soát", 2, 1.0, 25.0, 0.5, 0.0, True),
      ("4 chuyến 2 h mỗi ngày, tắt FC không kiểm soát", 2, 0.25, 25.0, 0.5, 0.0, True)]
ra(f"{'kịch bản':58s} | tuổi thọ (năm): {'FC':>9s} {'pin':>10s} {'siêu tụ':>10s} | USD/năm: {'FC':>11s} {'pin':>9s} {'siêu tụ':>8s} {'H2':>6s}")
for ten, h, ngay, T, soc, dT, xau in KB:
    fcv, pinv = [], []
    for bo in ("co_cat_giu", "cat_giu_phuc_hoi"):
        for v in (V_SS_KHONG_KIEM_SOAT if xau else (None,)):
            p = Params().with_(**FC_SETS[bo])
            s = chay(p, h, dT)
            if xau:                                        # v_ss đo trực tiếp, không nhân k_dung
                s = dict(s, fc_dV_uV=s["fc_dV_uV"] - s["fc_breakdown_uV"]["start_stop"] + v)
            fcv.append(nam_fc(p, s, ngay))
    for bo in CAL_SETS.values():
        for q in (8.0, 10.0, 14.0):
            p = Params().with_(**{**bo, "bata.q_knee": q, "bata.T_store": T, "bata.SOC_store": soc})
            pinv.append(nam_pin(p, s, ngay))
    sc = Params().sc
    # đầu dài [Kv15]; đầu ngắn: bộ khớp riêng 8 điểm [Ko10] trên BCAP0350 (ket_qua/kiem_lao_hoa_fc_sieu_tu.txt)
    scv = [1 / rate_SoA(sc, 2.52, T) / 8766, 883 * 2 ** (-(T - 65) / 9.4) * 2 ** (-(2.52 - 2.7) / 0.113) / 8766]
    c = lambda t, v: f"{GIA[t] / max(v):.0f}–{GIA[t] / min(v):.0f}"
    ra(f"{ten:58s} |                 {khoang(fcv):>9s}  {khoang(pinv):>9s}  {khoang(scv):>9s} |          {c('FC', fcv):>11s} {c('pin', pinv):>9s} {c('siêu tụ', scv):>8s} {s['H2_g'] / 1000 * 35.47 * 365 / ngay:6.0f}")
ra("\nKhoảng của mỗi linh kiện là do các bộ hệ số khớp ngang nhau, chưa gồm sai số giữa các cell và ngoại suy.")
ra("FC: đầu ngắn ứng với cất giữ 96 µV/ngày ([Pa21], [Zh14] khi mới lấy ra), đầu dài 61 µV/ngày ([Zh14] sau phục hồi).")
open(os.path.join(os.path.dirname(__file__), "..", "ket_qua", "khi_nao_thay.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
