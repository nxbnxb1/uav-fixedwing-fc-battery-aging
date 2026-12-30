"""NC7. Kết luận chính có đứng vững khi mọi siêu tham số cùng chạy trong khoảng của chúng không?

Siêu khối Latin N bộ, 30 siêu tham số cùng đổi. Mỗi bộ: chuyến 2 giờ trong gió đo thật, nguồn mới / già vừa / già, so HS (FC công suất không đổi) với A (bám tải),
cùng bay 19 m/s, và HS ở 19 so với 21 m/s. Báo cáo: tỉ lệ bộ mà HS rẻ hơn, khoảng chênh lệch, tỉ lệ còn bay được, siêu tham số nào chi phối (tương quan hạng Spearman).
Tham số: [số bộ]. Kết quả: ket_qua/nc7_do_nhay.txt
"""
import sys
import numpy as np
from scipy.stats import qmc, spearmanr
from chung import KHOANG_R, KHOANG_TREO, KHOANG_V, TT, Ghi, Params, can_H2, chay_song_song, chi_phi_chuyen, dat_R, dat_nhiem_vu, dieu_khien, he, ho_so, run_mission
from uavsim.chi_phi import GIA_DIEN

K = {"aero.e": (0.60, 0.77), "aero.eta_cr": (0.60, 0.70), "aero.P_avionics": (15.0, 45.0), "fc.P_aux": (10.0, 30.0), "fc.k_purge": (0.0, 0.056), "fc.gamma_alt": (1.0, 2.0),
     "fc.k_amb": (0.97, 1.02), "fc.V_min": (22.0, 24.0), **KHOANG_TREO, "aero.t_tiep": (0.0, 10.0), "aero.t_ha_dinh": (0.0, 24.0), **KHOANG_R, **KHOANG_V,
     "batt.h": (8.0, 18.0), "bata.he_so_r": (1.0, 7.0), "bata.n_dod": (1.0, 3.0),
     "bata.q_knee": (8.0, 20.0), "bata.m_knee": (4.0, 17.0), "fca.v_mid": (1.0, 6.0), "fca.k_env": (1.0, 1.72), "fca.be_rong": (0.0, 0.15),
     "log:doi_tai": (-3.0, 1.14), "log:toc_do": (-1.0, 1.0), "log:gia_H2": (1.0, 2.3), "gia_FC": (1500.0, 8745.0), "gia_PIN": (400.0, 1000.0)}


def mot(v):
    i, x = v
    d = dict(zip(K, x))
    kw = {k: float(z) for k, z in d.items() if "." in k}
    kw["fca.v_chg"] = 0.4185 * 10 ** d["log:doi_tai"]
    p = Params().with_(**dat_R({**kw, "R_cell": float(d["R_cell"]), "R_day": float(d["R_day"])}))
    gia = {"H2": 10 ** d["log:gia_H2"] / 1e3, "FC": d["gia_FC"], "PIN": d["gia_PIN"], "DIEN": GIA_DIEN}
    ra = []
    for tt in TT:
        y = he(p, tt)
        for c, V in (("A", 19.0), ("HS", 19.0), ("HS", 21.0)):
            e, cho = dieu_khien(c, p, ho_so(p, None, 2.0, V=V), y, toc_do=10 ** d["log:toc_do"] / 30)
            r = run_mission(y, ho_so(p, i, 2.0, V=V), e, record=False)[1]
            ra.append((chi_phi_chuyen(p, r, gia=gia)["tong"], float(not dat_nhiem_vu(p, r)), r["H2_g"], r["SOC_ha"], float(can_H2(r))))
    return ra


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    X = qmc.scale(qmc.LatinHypercube(len(K), seed=7).random(N), *zip(*K.values()))
    R = np.array(chay_song_song(mot, list(enumerate(X)), 2)).reshape(N, len(TT), 3, 5)
    ra = Ghi("nc7_do_nhay")
    ra(f"{N} bộ, {len(K)} siêu tham số: " + "; ".join(f"{k} {a:g}…{b:g}" for k, (a, b) in K.items()))
    ra("(log: là số mũ cơ số 10: hại do đổi tải nhân 10^x so với danh nghĩa 0,22 µV mỗi chu kỳ đầy đủ, 10^1,14 ứng với 3 µV ([Yo24]); giới hạn đổi công suất FC nhân 10^x; giá H2 10^x USD/kg)")
    for j, tt in enumerate(TT):
        a, h, c = R[:, j, 0], R[:, j, 1], R[:, j, 2]
        for ten, u, w in (("HS so với bám tải, 19 m/s", h, a), ("HS ở 19 so với 21 m/s", h, c)):
            t = 100 * (u[:, 0] / w[:, 0] - 1)
            q = np.quantile(t, (0.05, 0.5, 0.95))
            rk = sorted(((abs(spearmanr(X[:, k], t)[0]), spearmanr(X[:, k], t)[0], n) for k, n in enumerate(K)), reverse=True)[:4]
            ra(f"\n  nguồn {tt.upper()}, {ten}: rẻ hơn ở {100 * (t < 0).mean():.0f}% số bộ ({(t < 0).sum()}/{len(t)}); chênh lệch 5 / 50 / 95%: {q[0]:+.0f} / {q[1]:+.0f} / {q[2]:+.0f}%")
            ok = (u[:, 1] > 0) & (w[:, 1] > 0)                      # tính riêng các bộ mà cả hai cùng hoàn thành
            q = np.quantile(t[ok], (0.05, 0.5, 0.95)) if ok.any() else (np.nan,) * 3
            ra("     không bộ nào cả hai cùng hoàn thành" if not ok.any() else f"     chỉ các bộ cả hai cùng hoàn thành ({100 * ok.mean():.0f}% số bộ): rẻ hơn ở {100 * (t[ok] < 0).mean():.0f}% ({(t[ok] < 0).sum()}/{ok.sum()}); {q[0]:+.0f} / {q[1]:+.0f} / {q[2]:+.0f}%")
            ra("     chi phối: " + ", ".join(f"{n} ({r:+.2f})" for _, r, n in rk))
        ra(f"     còn bay được nhiệm vụ 2 giờ: bám tải {100 * a[:, 1].mean():.0f}%, HS 19 m/s {100 * h[:, 1].mean():.0f}%, HS 21 m/s {100 * c[:, 1].mean():.0f}% số bộ; gần hết H2 phải tắt FC sớm: {100 * a[:, 4].mean():.0f} / {100 * h[:, 4].mean():.0f} / {100 * c[:, 4].mean():.0f}% số bộ")
        k0 = spearmanr(X, h[:, 1])[0][:-1, -1] if 0 < h[:, 1].mean() < 1 else None
        if k0 is not None:
            o = np.argsort(-np.abs(k0))[:3]
            ra("     HS 19 m/s không bay được chủ yếu do: " + ", ".join(f"{list(K)[i]} ({k0[i]:+.2f})" for i in o))
    ra.luu()


if __name__ == "__main__":
    main()
