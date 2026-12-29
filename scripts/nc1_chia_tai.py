"""NC1. Khi nguồn đã già thì chia tải giữa fuel cell và pin thế nào? So chín cách, kể cả các cách chuẩn, với mốc tối ưu biết trước tải.

Phần (tham số dòng lệnh):
 1 = bảng chính: 3 mức già × 6 chuyến gió đo thật, quy luật hại do đổi tải danh nghĩa;
 2 = như trên với quy luật già khác: đổi tải gần như không hại (theo kW), hại 3 µV mỗi chu kỳ đầy đủ (đầu trên của [Yo24], stack hở catốt, tải kiểu drone), 46 và 164 µV (tính từ ba cell tốt và từ cả năm cell của [Ph19], chu kỳ chậm),
     hại theo bình phương biên độ, vùng tải cao chuyển dần, phần khi chạy già nhanh hơn;
 3 = giới hạn tốc độ đổi công suất FC và hằng số lọc;
 4 = độ dài chuyến 1; 1,5; 2,5; 3 giờ;
 5 = HS nên chỉnh lại công suất FC mỗi bao lâu, có nên giữ đều cả khi cất và hạ cánh không, nếu đổi tải hại hơn nhiều so với [7]; và số lần đổi tải của từng cách.
 6 = như phần 1 nhưng bay 21 m/s (tốc độ của Q25): nguồn đã già thì không cách chia tải nào hoàn thành.
Các phần khác bay 19 m/s (chung.V_BAY).
Kết quả: ket_qua/nc1_chia_tai_<n>.txt
"""
import sys
import chung
import numpy as np
from chung import (X_THAY, GIA_FC, TT, Ghi, Params, bay_dp, can_H2, chay_song_song, chi_phi_chuyen, dat_nhiem_vu, dieu_khien, he, ho_so, quy_soc, run_mission)
from uavsim.params import FC_SETS

K_DUNG = Params().fca.k_dung                                       # mô hình nhân k_dung cho mọi mục; số đo trực tiếp trên stack thì phải chia lại
V0_CHG = Params().fca.v_chg * K_DUNG                               # µV mỗi chu kỳ đầy đủ mà mô hình danh nghĩa thật sự tính: 0,22
V_CAO = (("[Yo24]", 3.0), ("[Ph19], ba cell tốt", 46.0), ("[Ph19], cả năm cell", 164.0))      # µV mỗi chu kỳ đầy đủ, tự tính từ số đo trên stack (§6.1)
GIO = (3, 4, 8, 11, 17, 23)                                        # hạt giống: 6 chuyến gió đo khác nhau
CACH = ("A", "A60", "B", "E", "E*", "E*v", "HS", "NT", "ECMS", "DP")
MO = {"A": "bám tải", "A60": "bám tải có lọc 60 s", "B": "pin gánh đều 220 W", "E": "gánh 220 W + lọc", "E*": "gánh theo chuyến + lọc", "E*v": "như E*, tính lại khi bay",
      "HS": "FC công suất không đổi", "NT": "hai mức có trễ", "ECMS": "ECMS thích nghi", "DP": "tối ưu, biết trước tải"}


def mot(v):
    kw, tt, g, cach, T, them = v
    p = Params().with_(**dict(kw))
    y, h, ke = he(p, tt), ho_so(p, g, T), ho_so(p, None, T)
    if cach == "DP":
        r, bay = bay_dp(p, tt, h), True
    else:
        e, bay = dieu_khien(cach, p, ke, y, **dict(them))
        r = run_mission(y, h, e, record=False)[1]
    c = chi_phi_chuyen(p, r)
    return (c["tong"] + quy_soc(p, r) * (cach not in ("A", "A60")), r["H2_g"], r["fc_dV_uV"], r["fc_breakdown_uV"]["chuyen_tai"], r["SOC_ha"], r["V_bat_min"] / 6,
            c["pin"] + c["dien"], dat_nhiem_vu(p, r), bay, can_H2(r))


def bang(ra, kq, khoa, cach=CACH, goc="DP"):
    """khoa(cach) → danh sách kết quả của các chuyến."""
    d = np.mean([q[0] for q in khoa(goc)]) if goc in cach else None
    for c in cach:
        q = khoa(c)
        m = lambda i: float(np.mean([x[i] for x in q]))
        hong = [n for x in q for n in x[7]]
        ra(f"   {c:4s} {MO[c]:26s} {m(0):5.2f} USD" + (f" ({100 * (m(0) / d - 1):+4.0f}%)" if d else "") + f" | H2 {m(1):5.1f} g | FC già {m(2):4.1f} µV (đổi tải {m(3):4.1f}) | pin, điện {m(6):4.2f} USD"
           f" | SOC hạ cánh thấp nhất {min(x[4] for x in q):.2f} | {min(x[5] for x in q):.2f} V/cell | đạt {sum(not x[7] for x in q)}/{len(q)}"
           + (f" ({', '.join(f'{n} {hong.count(n)}' for n in sorted(set(hong)))})" if hong else "") + (f" | gần hết H2, tắt FC sớm {sum(x[9] for x in q)}/{len(q)}" if any(x[9] for x in q) else "")
           + ("" if all(x[8] for x in q) else " [công thức không cho bay]"))


def dem(P, nguong):
    """Số lần công suất đi một chiều ít nhất `nguong` W (đếm nửa chu kỳ theo điểm quay đầu)."""
    n, chieu, moc, xa = 0, 0, P[0], P[0]
    for x in P:
        if chieu >= 0 and x > xa or chieu <= 0 and x < xa or chieu == 0 and x != xa:
            if chieu == 0:
                chieu = 1 if x > xa else -1
            xa = x
        elif abs(x - xa) >= nguong:                       # quay đầu đủ xa: chốt nửa chu kỳ vừa rồi
            n += abs(xa - moc) >= nguong
            moc, xa, chieu = xa, x, -chieu
    return n + (abs(xa - moc) >= nguong)


def mot5(v):
    tt, g, cach, ck, deu, cuoi = v
    p = Params()
    y, h, ke = he(p, tt), ho_so(p, g, 2.0), ho_so(p, None, 2.0)
    e, _ = dieu_khien(cach, p, ke, y, chu_ky=ck, cuoi=cuoi, deu_ca_vtol=deu)
    o, r = run_mission(y, h, e, record=True)
    c, Pd = chi_phi_chuyen(p, r), p.fc.n_stack * p.fc.P_rated
    return (c["tong"] + quy_soc(p, r) * (cach not in ("A", "A60")), r["SOC_ha"], r["H2_g"], float(not dat_nhiem_vu(p, r)), r["V_ha_min"] / 6, r["fc_breakdown_uV"]["chuyen_tai"],
            dem(o["P_fc"], 0.02 * Pd), dem(o["P_fc"], 0.05 * Pd), dem(o["P_fc"], 0.15 * Pd))


def phan5(ra):
    usd = GIA_FC / (X_THAY * Params().fca.dV_EoL)                               # USD cho mỗi µV/cell già thêm
    ra(f"Danh nghĩa: đổi tải hại {V0_CHG:.2f} µV mỗi chu kỳ đầy đủ. Các cột sau: tính lại phần này với " + ", ".join(f"{v:g} µV ({b}, gấp {v / V0_CHG:.0f} lần)" for b, v in V_CAO) + ", cùng chuyến bay (ECMS không được chỉnh lại theo mức hại mới).")
    ra("Mọi bản HS đều có thêm một lần chỉnh cuối khi còn 10 phút, trừ bản đặt một lần và bản ghi rõ là bỏ.")
    ra("Số lần đổi: công suất cả cụm FC đi một chiều ít nhất 2 / 5 / 15% công suất định mức, trung bình mỗi chuyến 2 giờ. Biên độ nhỏ nhất đã thử trong các bài đo: 15% ([Ph19]).")
    CAU = [("HS", ck, False, 600.0 if ck < 1e6 else 0.0, f"HS, chỉnh mỗi {ck / 60:.0f} phút" if ck < 1e6 else "HS, đặt một lần cho cả hành trình") for ck in (300.0, 600.0, 1200.0, 1800.0, 3600.0, 1e9)] + \
          [("HS", 1800.0, True, 600.0, "HS 30 phút, đều cả khi cất, hạ"), ("HS", 1800.0, True, 0.0, "như trên, bỏ lần chỉnh cuối"), ("HS", 1e9, True, 0.0, "HS một lần, đều cả khi cất, hạ")] + \
          [(c, 1800.0, False, 600.0, c) for c in ("ECMS", "E", "A60", "B", "A")]
    viec = [(tt, g, *k[:4]) for tt in TT for g in GIO for k in CAU]
    kq = dict(zip(viec, chay_song_song(mot5, viec, 3)))
    for tt in TT:
        ra(f"\nnguồn {tt.upper()}")
        for *k, ten in CAU:
            q = np.array([kq[(tt, g, *k)] for g in GIO]); m = q.mean(0)
            ra(f"   {ten:33s} {m[0]:5.2f} USD | " + " | ".join(f"{v:g} µV: {m[0] + (v / V0_CHG - 1) * m[5] * usd:6.2f}" for _, v in V_CAO) + f" | SOC hạ cánh {q[:, 1].min():.2f}–{q[:, 1].max():.2f} | {q[:, 4].min():.2f} V/cell lúc hạ | H2 {m[2]:5.1f} g"
               f" | đạt {q[:, 3].sum():.0f}/{len(GIO)} | số lần đổi {m[6]:5.0f} / {m[7]:5.0f} / {m[8]:5.0f}")


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    ra = Ghi(f"nc1_chia_tai_{phan}")
    ra("USD mỗi chuyến = H2 + FC già thêm khi chạy + pin già thêm do sạc xả + điện sạc lại, pin dùng quá mức chừa 0,35 thì cộng thêm H2 tương ứng; 15 °C, trung bình " + ("3" if phan == "4" else "6") + " chuyến gió đo thật. Trong ngoặc: đắt hơn mốc tối ưu bao nhiêu.")
    ra(f"Mức già (FC ở tải trung bình theo ngưỡng 59,5 mV; phần do cất; pin mất %): " + "; ".join(f"{k} {v}" for k, v in TT.items()) + f". FC {GIA_FC:.0f} USD, thay khi x = {X_THAY:g}.")
    if phan == "6":
        chung.V_BAY = 21.0                                         # đặt trước khi mở các tiến trình con
    ra(f"Tốc độ bay {chung.V_BAY:.0f} m/s.")
    if phan == "5":
        phan5(ra); ra.luu(); return
    if phan in ("1", "6"):
        nhom = [("", (), 2.0, ())]
    elif phan == "2":
        nhom = [("đổi tải gần như không hại (theo kW, đầu dưới)", (("fca.chg_mode", "kW"),), 2.0, ()), *[(f"đổi tải hại {v:g} µV mỗi chu kỳ đầy đủ ({b}), gấp {v / V0_CHG:.0f} lần danh nghĩa", (("fca.v_chg", v / K_DUNG),), 2.0, ()) for b, v in V_CAO],
                ("hại theo bình phương biên độ (m = 2)", (("fca.m_chg", 2.0),), 2.0, ()),
                ("tốc độ già chuyển dần từ tải trung bình sang tải cao (±0,1 quanh 0,8)", (("fca.be_rong", 0.1),), 2.0, ()),
                ("phần khi chạy già nhanh hơn (k_dung 0,84)", tuple(FC_SETS["chay_gia_nhanh"].items()), 2.0, ())]
    elif phan == "3":
        nhom = [(f"giới hạn đổi công suất FC × {k:g}", (), 2.0, (("toc_do", k / 30),)) for k in (0.1, 0.3, 3.0, 10.0)] + [(f"hằng số lọc {t:.0f} s", (), 2.0, (("tau", t),)) for t in (10.0, 30.0, 120.0, 300.0, 600.0)]
    else:
        nhom = [(f"hành trình {T:g} giờ", (), T, ()) for T in (1.0, 1.5, 2.5, 3.0)]
    cach = CACH if phan in ("1", "4", "6") else ("A", "A60", "B", "E", "E*v", "HS", "ECMS") + (("DP",) if phan == "2" else ())
    tts = tuple(TT) if phan in ("1", "4", "6") else ("mới", "già")
    viec = [(kw, tt, g, c, T, th) for _, kw, T, th in nhom for tt in tts for g in (GIO if phan != "4" else GIO[:3]) for c in cach]
    if phan == "2":                                               # DP chỉ đúng khi hại tuyến tính theo biên độ
        viec = [v for v in viec if not (v[3] == "DP" and dict(v[0]).get("fca.m_chg"))]
    kq = dict(zip(viec, chay_song_song(mot, viec, 4)))
    for ten, kw, T, th in nhom:
        for tt in tts:
            ra(f"\n{ten + ', ' if ten else ''}nguồn {tt.upper()}")
            cc = tuple(c for c in cach if not (c == "DP" and dict(kw).get("fca.m_chg")))
            bang(ra, kq, lambda c: [kq[(kw, tt, g, c, T, th)] for g in (GIO if phan != "4" else GIO[:3])], cc)
    ra.luu()


if __name__ == "__main__":
    main()
