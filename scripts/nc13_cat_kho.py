"""NC13. Nên cất cả cụm nguồn ở nhiệt độ nào? Thống kê trên các hệ số lão hoá chưa chắc chắn.

Ba linh kiện nằm chung trên máy bay nên cùng một nhiệt độ cất, nhưng mỗi thứ già theo nhiệt độ một kiểu:
 - pin: mô hình LCO (§6.3), khớp số đo cất kho từ −40 tới 50 °C [PLN];
 - siêu tụ: luật 2^((T − 25)/θ0), ba bộ (tuổi thọ ở 2,52 V, 25 °C; θ0) theo ket_qua/kiem_lao_hoa_fc_sieu_tu.txt: 22,3 năm, 7,7 K [Kv15]; 5,8 năm, 9,4 K và 4,0 năm, 9,9 K (hai cách khớp [Ko10]);
 - fuel cell: CHƯA có số đo cất kho nào trên 24 °C. [Pa21] 20 °C và [Zh14] 24 °C cho cùng tốc độ (61–66 và 61 µV/cell/ngày). Coi là Arrhenius quanh 22 °C với năng lượng hoạt hoá chưa biết:
   0 (không phụ thuộc) tới 41 kJ/mol (quy từ tốc độ già KHI CHẠY ở 30 °C gấp 1,75 lần ở 20 °C của [Vi20]). Dưới 0 °C thì không cất được: [Pa21] chu kỳ −30 tới −2 °C mất 20% công suất sau hai năm, so với 12% ở 20 °C.
Cách tính: bảng chuyến bay (nc5, gió đo thật) cho hao mòn mỗi chuyến và điều kiện còn bay được theo (mức già FC, pin); cho cả cụm già dần 40 năm, mỗi bước 10 ngày. Luật thay: không còn bay được (hoặc ra ngoài
vùng có số đo) thì thay pin, nhưng nếu fuel cell đã dùng quá 90% mức già còn bay được với pin mới thì thay fuel cell. Mỗi bộ hệ số ngẫu nhiên được chạy ở mọi nhiệt độ, nên so sánh theo từng cặp.
Chi phí: H2, điện, linh kiện, 100 USD mỗi lần dừng thay; không chiết khấu; CHƯA tính điện làm mát kho. Pin được đưa về nhiệt độ ngoài trời 15 °C trước khi bay.
Chạy: nc13_cat_kho.py <ngày mỗi chuyến> <khong|co: siêu tụ> [số bộ, mặc định 1000]. Kết quả: ket_qua/nc13_cat_kho_<ngày>_<khong|co>.txt
"""
import sys
import numpy as np
from chung import GIA_FC, GIA_H2, GIA_PIN, Ghi
from nc5_thay_linh_kien import KY, X_DO, BaiToan, CanhBay, DK, noi
from uavsim.chi_phi import GIA_DIEN, GIA_SC
from uavsim.params import CAL_SETS, FC_SETS

R_GAS = 8.314
T_KHO = (5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0)
TU = ((22.3, 7.7), (5.8, 9.4), (4.0, 9.9))
NAM, CONG = 40.0, 100.0
BO_FC, BO_R = ("chuan", "vua_ra_kho", "chay_gia_nhanh"), (1.0, 2.8, 4.0, 7.0)


def arr(Ea, T, T0):
    return np.exp(-Ea / R_GAS * (1 / (T + 273.15) - 1 / (T0 + 273.15)))


def cong(q, k, x, z):
    return k * ((q / k) ** (1 / z) + x) ** z


class Bang:
    def __init__(self, ngay, bo, r, sc):
        kw = tuple(FC_SETS[bo].items()) + (("bata.he_so_r", r),)
        self.bt = BaiToan(CanhBay("HS", ngay, kw=kw, sc=(2, 1.0) if sc else ()))
        X = np.linspace(0, X_DO, 171)
        ok = self.duoc(X, np.zeros_like(X))
        self.x_max = X[ok].max() if ok.any() else 0.0

    def duoc(self, x, s):
        return (np.min([noi(self.bt.D, x, s, j) for j in range(len(DK))], axis=0) >= 0) & (x <= X_DO) & (s <= 20.0)


def doi(b, ngay, H, T_fc, T_pin, day=False):
    """Vòng đời của một nhóm mẫu cùng bảng chuyến bay b. H: từ điển mảng hệ số. Trả USD/năm (chưa kể siêu tụ), tuổi FC, tuổi pin (năm)."""
    m = len(H["Ea"]); p = b.bt.p; a = p.bata; n = KY / ngay
    x, qc, qy, s = np.zeros(m), np.zeros(m), np.zeros(m), np.zeros(m)
    tien, nF, nP = np.full(m, GIA_FC + GIA_PIN), np.zeros(m), np.zeros(m)
    kho = p.fca.v_ngay * arr(H["Ea"], T_fc, 22.0) * KY
    for _ in range(int(NAM * 365 / KY)):
        hong = ~b.duoc(x, s)
        fc = hong & (x > 0.9 * b.x_max)
        x = np.where(fc, 0.0, x)
        pin = (hong & ~fc) | (fc & ~b.duoc(x, s))
        qc, qy, s = (np.where(pin, 0.0, z) for z in (qc, qy, s))
        nF += fc; nP += pin
        tien += fc * GIA_FC + pin * GIA_PIN + (fc | pin) * CONG
        M = [noi(b.bt.M, x, s, j) for j in range(7)]
        tien += n * (M[0] * GIA_H2 + M[6] * 22.8 / 0.9 / 1000 * GIA_DIEN)
        x = x + (n * M[1] + kho) / p.fca.dV_EoL
        soc = 1.0 if day else M[5]
        k = H["kc"] * arr(H["Ec"], T_pin, 25.0) * np.exp(H["b"] * (soc - 0.5))
        qc = cong(qc, k, KY / 100, H["z"])
        dod = np.clip(p.bat.SOC0 - M[3], 0, 1)
        kc = H["kcyc"] * np.interp(M[4] - 273.15, a.T_cyc, a.k_cyc) * dod ** H["ndod"]
        qy = cong(qy, kc, n * M[2] / (2 * p.bat.Q0) / 100, a.z_cyc)
        q = qc + qy
        s = np.minimum(np.where(q <= H["qk"], q, H["qk"] + H["mk"] * (q - H["qk"])), 100.0)
    return tien / NAM, NAM / np.maximum(nF, 0.5), NAM / np.maximum(nP, 0.5)


def main():
    ngay, sc = float(sys.argv[1]), sys.argv[2] == "co"
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    ra = Ghi(f"nc13_cat_kho_{sys.argv[1]}_{sys.argv[2]}")
    rng = np.random.default_rng(13)
    zs = [tuple(CAL_SETS[z][f"bata.{k}"] for k in ("z_cal", "kc", "Ea_cal", "b_soc")) for z in CAL_SETS]
    i = rng.integers(0, 3, N)
    H = {k: np.array([zs[j][c] for j in i]) for c, k in enumerate(("z", "kc", "Ec", "b"))}
    H.update(Ea=rng.uniform(0, 41300.0, N), qk=rng.uniform(8, 20, N), mk=rng.uniform(4, 17, N), ndod=rng.uniform(1, 3, N), kcyc=rng.uniform(1.0, 1.22, N))
    H["tu"], bo, r = rng.integers(0, 3, N), rng.integers(0, 3, N), rng.integers(0, 4, N)
    # có siêu tụ: bảng chuyến bay tốn gấp hơn chục lần nên chỉ dùng bộ FC và tỉ lệ điện trở danh nghĩa; chạy "khong" cũng in riêng nhóm này để so cùng điều kiện
    B = {}
    if sc:
        bo[:], r[:] = 0, 1
    for f in sorted(set(bo)):
        for c in sorted(set(r)):
            B[(f, c)] = Bang(ngay, BO_FC[f], BO_R[c], sc)
    L_tu = lambda T: np.array([TU[j][0] * 2 ** (-(T - 25) / TU[j][1]) for j in H["tu"]])
    tien_tu = (lambda T: GIA_SC / L_tu(T)) if sc else (lambda T: 0.0)

    def chay(T_fc, T_pin, T_tu, day=False, dn=False, Ea0=False):
        out = np.zeros((3, N))
        F, C = (np.zeros(N, int), np.ones(N, int)) if dn else (bo, r)
        G = dict(H, Ea=np.zeros(N)) if Ea0 else H
        for (f, c), b in B.items():
            k = (F == f) & (C == c)
            if k.any():
                out[:, k] = doi(b, ngay, {q: v[k] for q, v in G.items()}, T_fc, T_pin, day)
        out[0] += tien_tu(T_tu)
        return out

    ra(f"{N} bộ hệ số ngẫu nhiên; HS, 19 m/s, chuyến 2 giờ ở 15 °C, {ngay:g} ngày mỗi chuyến, {'CÓ siêu tụ 10S2P (kèm khối lượng, DC/DC; tiền cell, chưa có tiền DC/DC)' if sc else 'KHÔNG siêu tụ'}. USD/năm.")
    p0 = {k: np.array([v]) for k, v in dict(z=0.5, kc=2.358, Ec=27800.0, b=0.45, Ea=0.0, qk=10.0, mk=8.0, ndod=2.0, kcyc=1.0).items()}
    c = doi(B[(0, 1)], ngay, p0, 25.0, 25.0)
    ra(f"Kiểm tra: hệ số danh nghĩa, cất 25 °C, luật thay đơn giản: {c[0][0]:.0f} USD/năm, FC {c[1][0]:.1f} năm, pin {c[2][0]:.1f} năm (lời giải tối ưu của nc5, 1 chuyến/ngày, không chiết khấu: 2696; 3,6; 3,2)")
    q = lambda v: "{:.0f} ({:.0f}–{:.0f})".format(*np.quantile(v, (0.5, 0.05, 0.95)))
    q1 = lambda v: "{:.1f} ({:.1f}–{:.1f})".format(*np.quantile(v, (0.5, 0.05, 0.95)))

    def bang_T(ten, **k):
        K = np.array([chay(T, T, T, **k) for T in T_KHO])                       # [T, đại lượng, mẫu]
        nen = K[T_KHO.index(25.0), 0]
        tot = np.bincount(K[:, 0].argmin(0), minlength=len(T_KHO)) / N
        ra(f"\n{ten}\n  cất °C | USD/năm, trung vị (5–95%) | so với 25 °C, %            | rẻ hơn 25 °C | rẻ nhất | FC dùng, năm     | pin dùng, năm" + ("    | tụ dùng, năm" if sc else ""))
        for j, T in enumerate(T_KHO):
            d = 100 * (K[j, 0] / nen - 1)
            ra(f"  {T:5.0f}  | {q(K[j, 0]):25s} | {np.median(d):+5.1f} ({np.quantile(d, 0.05):+.1f} tới {np.quantile(d, 0.95):+.1f}) | {100 * (d < 0).mean():4.0f}%      | {100 * tot[j]:3.0f}%   | {q1(K[j, 1]):16s} | {q1(K[j, 2])}" + (f" | {q1(L_tu(T))}" if sc else ""))
        return K

    K = bang_T("A. Cả cụm cất chung một nhiệt độ, pin cất ở mức sạc lúc hạ cánh")
    bang_T("B. Như A nhưng fuel cell KHÔNG phụ thuộc nhiệt độ cất (chưa có số đo nào bác bỏ)", Ea0=True)
    bang_T("C. Như A nhưng pin sạc đầy ngay sau khi hạ cánh rồi mới cất (từ khoảng 30 °C trở lên mô hình pin cho kết quả quá tốt so với số đo)", day=True)
    if not sc:
        bang_T("D. Như A, chỉ bộ fuel cell và tỉ lệ điện trở danh nghĩa (để so với trường hợp có siêu tụ)", dn=True)
    ra("\nE. Chỉ đổi nhiệt độ cất của MỘT linh kiện, các thứ khác giữ 25 °C: đổi bao nhiêu USD/năm, trung vị (5–95%)")
    nen = K[T_KHO.index(25.0), 0]
    ra("  cất °C | fuel cell           | pin                 " + ("| siêu tụ" if sc else ""))
    for T in (5.0, 15.0, 35.0, 40.0):
        o = [chay(T, 25.0, 25.0)[0] - nen, chay(25.0, T, 25.0)[0] - nen] + ([chay(25.0, 25.0, T)[0] - nen] if sc else [])
        ra(f"  {T:5.0f}  | " + " | ".join("{:+.0f} ({:+.0f} tới {:+.0f})".format(*np.quantile(v, (0.5, 0.05, 0.95))).ljust(19) for v in o))
    from scipy.stats import spearmanr
    d = K[T_KHO.index(10.0), 0] / nen - 1
    ten = {"Ea": "năng lượng hoạt hoá FC khi cất", "qk": "điểm gãy pin", "mk": "độ gãy pin", "ndod": "mũ độ sâu xả", "kcyc": "tốc độ già chu kỳ", "Ec": "bộ hệ số cất kho pin"}
    v = sorted(((spearmanr(H[k], d)[0], t) for k, t in ten.items()), key=lambda z: -abs(z[0]))
    ra("\nF. Lợi ích của cất 10 °C so với 25 °C phụ thuộc gì (tương quan hạng; âm: hệ số lớn thì lợi nhiều hơn): " + "; ".join(f"{t} {c:+.2f}" for c, t in v[:4]))
    ra.luu()


if __name__ == "__main__":
    main()
