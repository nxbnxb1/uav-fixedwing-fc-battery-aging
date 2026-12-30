"""NC5. Khi nào thay fuel cell, khi nào thay pin, để tổng chi phí thấp nhất mà lúc nào cũng còn bay được nhiệm vụ?

Trước v1.0 dùng ngưỡng cố định và luật "thay pin trước", nên ngưỡng tìm được chỉ là mép của lưới quét. Ở đây giải bằng quy hoạch động:
 - trạng thái: mức già FC x (theo 59,5 mV ở tải trung bình) và tuổi pin (ngày đã lắp); mỗi kỳ 10 ngày;
 - hành động đầu kỳ: giữ, thay pin, thay FC, thay cả hai; chỉ được bay ở trạng thái mà chuyến dự kiến (bay êm) giữ được mức chừa và điện áp pin ≥ 3,15 V/cell lúc hạ, 3,20 lúc cất, đúng như quy tắc cho bay (§5.5),
   và cả ba chuyến gió đo thật đều đạt (SOC ≥ 0,30 lúc bắt đầu hạ, ≥ 3,0 V/cell). Cùng một điều kiện cho mọi cách bay; gần hết H2 thì tắt FC, bay nốt bằng pin. Phần dư của từng điều kiện được nội suy trên lưới rồi mới xét dấu;
 - chi phí: H2, điện, tiền linh kiện, tiền công mỗi lần thay; chiết khấu 5% mỗi năm; giải lặp giá trị rồi chạy lại từ lúc mới. Báo cáo chi phí quy đều hằng năm
   (tổng đã chiết khấu của 150 năm, gồm cả bộ đầu tiên, nhân hệ số quy đều), cùng thước đo với hàm mục tiêu; tuổi thọ là khoảng cách trung bình giữa hai lần thay.
 - HS chừa 35% pin lúc bắt đầu hạ cánh, hoặc nhiều hơn khi điện áp hạ cánh dự kiến còn dưới ngưỡng (muc_chua);
 - fuel cell già theo giờ chạy, đổi tải (bảng mô phỏng) và theo ngày cất kho; pin già theo mô hình LCO với đúng độ sâu xả, số Ah và mức sạc khi cất của cách bay đó.
Phần:
 1 = bản đồ quyết định và lịch thay cho cách bay HS, E, A; 1 và 4 chuyến mỗi ngày, 1 chuyến mỗi tuần;
 2 = độ nhạy: giá, tiền công mỗi lần thay, bộ hệ số lão hoá FC, tuổi thọ pin bi quan, nhiệt độ, biên an toàn, tốc độ bay;
 3 = so các chính sách: tối ưu, thay cùng lúc, theo ngưỡng thông dụng (sụt 10% điện áp ở dòng định mức, pin mất 20%), ở vài mức giá fuel cell; và thay cùng lúc phí bao nhiêu nếu bỏ trần số đo;
 4 = như phần 3 nhưng đòi thêm: hỏng một stack ở giữa chuyến (phút 60) thì vẫn phải về được (SOC > 0,10 lúc hạ cánh, ≥ 3,0 V/cell) trong cả ba chuyến gió;
 5 = lắp siêu tụ, hoặc sấy pin trước khi bay, có làm lịch thay rẻ hơn không. HS, 1 chuyến mỗi ngày. Tham số: 5 <nhiệt độ ngoài trời>. Có siêu tụ thì kế hoạch bay (mức chừa pin, giới hạn dòng pin
     riêng cho lúc cất và lúc hạ) được dò bằng chính mô phỏng bay êm, cùng hai ngưỡng cho bay.
 6 = pin sạc đầy hơn (tới khi dòng còn C/40 thay vì C/5: già do sạc xả nhanh gấp 1,22 lần, [DOE], khop_lao_hoa_pin.txt mục B) và pin không có điểm gãy ([Di19b] Fig. 8: cell cùng loại dùng điện giải gel
     không gãy trong phép thử một tháng).
Kết quả: ket_qua/nc5_thay_linh_kien_<phần>.txt
"""
import functools
import sys
from dataclasses import dataclass
import numpy as np
from chung import GIA_FC, GIA_H2, GIA_PIN, V_BAY, V_CHO_BAY, V_CHO_CAT, Ghi, P_max_fc, Params, R_pack, chay_song_song, dieu_khien, du_ap, muc_chua, he, ho_so, r_Q, run_mission
from uavsim import with_supercap
from uavsim.battery import LCODegradation
from uavsim.chi_phi import GIA_DIEN, GIA_SC
from uavsim.fuelcell import FuelCellStack
from uavsim.params import FC_SETS

GIO = (3, 11, 17)
XN, SN = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.4, 2.8, 3.2), (0.0, 1.25, 2.5, 3.75, 5.0, 7.5, 10.0, 12.5, 15.0, 17.5, 20.0, 25.0, 30.0)
X_DO = 1.7                                            # tới mức này còn có số đo: [Zh14] sau phục hồi 102 mV ở tải trung bình, mất 29% công suất lớn nhất
GIO_DO = 5165.0                                       # giờ chạy của phép đo stack hở catốt dài nhất ([Vi20])
KY = 10.0                                             # ngày mỗi kỳ
DK = ("SOC dự kiến", "V dự kiến", "SOC", "V", "SOC khi hỏng stack", "V khi hỏng stack")


@dataclass(frozen=True)
class CanhBay:
    cach: str = "HS"
    ngay: float = 1.0                                 # ngày mỗi chuyến
    kw: tuple = ()                                    # tham số mô hình khác danh nghĩa
    dT: float = 0.0                                   # K so với ngày chuẩn 15 °C
    V: float = None
    bien: float = 0.05
    T_kho: float = 25.0
    pin_kem: float = 1.0                              # nhân hệ số chu kỳ của pin (bi quan)
    hong_stack: bool = False                          # đòi chịu được hỏng một stack ở phút 60
    tu_chua: bool = True                              # HS chừa nhiều pin hơn 35% khi điện áp hạ cánh dự kiến quá thấp
    sc: tuple = ()                                    # siêu tụ: (số nhánh 10S, mức già SoA); () là không lắp
    trong_do: bool = True                             # chỉ dùng linh kiện trong vùng có số đo (FC x ≤ 1,7 và chạy ≤ 5165 giờ; pin mất ≤ 20%); False = ngoại suy tới khi không bay được


@dataclass(frozen=True)
class Gia:
    FC: float = GIA_FC
    PIN: float = GIA_PIN
    H2: float = GIA_H2
    cong: float = 100.0                               # USD mỗi lần dừng máy để thay (công, thử lại), ⚪ giả thiết, 🔵 0–1000
    lai: float = 0.05


def chuyen_sc(cb, w, x, s, a, b, bien, gio_bay, g=None):
    """Bay một chuyến có siêu tụ. a, b: giới hạn dòng pin (C) lúc cất và lúc hạ; FC phát hết sức lúc cất, hạ cánh."""
    nen = with_supercap(Params().with_(**dict(cb.kw)), cb.sc[0])                          # hồ sơ tải chỉ phụ thuộc khối lượng: dùng chung cho mọi giới hạn dòng
    p = with_supercap(nen, cb.sc[0], C_lim=float(a), C_lim_ha=float(b))
    y, ke = he(p, (x, w, s), soa=cb.sc[1]), ho_so(nen, None, gio_bay, cb.dT, cb.V)
    return run_mission(y, ke if g is None else ho_so(nen, g, gio_bay, cb.dT, cb.V), dieu_khien("HS", p, ke, y, bien=bien, tu_chua=False, deu_ca_vtol=False)[0], record=False)[1]


@functools.lru_cache(maxsize=2)
def ke_hoach_sc(cb, w, x, s):
    """Kế hoạch bay khi có siêu tụ: (giới hạn dòng lúc cất, lúc hạ, biên chừa pin, phần dư điện áp lớn nhất đạt được so với ngưỡng cho bay).

    Lúc cất không phụ thuộc phần sau của chuyến nên dò trên chuyến ngắn. Mức chừa: nhỏ nhất đạt ngưỡng, dò 35, 50, 65, 80% rồi chia đôi một lần, như tinh thần của muc_chua.
    """
    du = lambda r, k, V0: -1.0 if r["t_bat_infeasible_s"] > 0 else r[k] / 6 - V0
    a, d_cat = max(((c, du(chuyen_sc(cb, w, x, s, c, c, 0.05, 0.02), "V_cat_min", V_CHO_CAT)) for c in np.arange(3.0, 7.01, 0.25)), key=lambda z: z[1])
    tot = {}

    def ha(bien):
        z = {}
        thu = lambda c: z.setdefault(c, du(chuyen_sc(cb, w, x, s, a, c, bien, 2.0), "V_ha_min", V_CHO_BAY))
        for c in ((3.0, 3.5, 4.0, 4.5) if not tot else (tot[max(tot)][1],)):
            thu(c)
        for k in (0.25, 0.125):
            c0 = max(z, key=z.get)
            thu(c0 - k); thu(c0 + k)
        c0 = max(z, key=z.get)
        tot[bien] = (z[c0], c0)
        return z[c0]

    if d_cat < 0:
        ha(0.35)
        return a, tot[0.35][1], 0.05, min(d_cat, tot[0.35][0])
    truoc = None
    for bien in (0.05, 0.20, 0.35, 0.50):
        if ha(bien) >= (0.0 if bien == 0.05 else 0.01):
            if truoc is not None and ha(0.5 * (truoc + bien)) >= 0.01:
                bien = 0.5 * (truoc + bien)
            return a, tot[bien][1], bien, min(d_cat, max(z for z, _ in tot.values()))
        truoc = bien
    bien = max(tot, key=lambda k: tot[k][0])
    return a, tot[bien][1], bien, min(d_cat, tot[bien][0])


def nut_sc(v):
    """Như nut, khi có siêu tụ."""
    cb, w, x, s, g = v
    a, b, bien, d = ke_hoach_sc(cb, w, x, s)
    r, du = chuyen_sc(cb, w, x, s, a, b, bien, 2.0, g), [1.0] * len(DK)
    if g is None:
        du[0], du[1] = r["SOC_ha"] - 0.34, d
    else:
        du[2], du[3] = r["SOC_ha"] - 0.30, (2.0 if r["t_bat_infeasible_s"] > 0 else r["V_bat_min"] / 6) - 3.0
    return (r["H2_g"], r["fc_dV_uV"], r["Ah_throughput"] + r["Ah_nap"], r["SOC_min"], r["T_eq_S_K"], r["SOC_end"], r["Ah_nap"]), du


def nut(v):
    """Một nút của bảng. g = None: chuyến dự kiến, bay êm, để quyết định có cho bay; còn lại là chuyến gió đo thật.

    Trả (các đại lượng của chuyến, phần dư của từng điều kiện trong DK: dương là đạt; 1 nếu không áp dụng).
    """
    cb, w, x, s, g = v
    if cb.sc:
        return nut_sc(v)
    p = Params().with_(**dict(cb.kw))
    y, ke = he(p, (x, w, s)), ho_so(p, None, 2.0, cb.dT, cb.V)
    h = ke if g is None else ho_so(p, g, 2.0, cb.dT, cb.V)
    e = dieu_khien(cb.cach, p, ke, y, bien=cb.bien, tu_chua=cb.tu_chua)[0]
    bay = lambda h: run_mission(y, h, e, record=False)[1]
    V = lambda r: 2.0 if r["t_bat_infeasible_s"] > 0 else r["V_bat_min"] / p.bat.n_series
    r, du = bay(h), [1.0] * len(DK)
    if g is None:
        du[0], du[1] = r["SOC_ha"] - ((e.SOC_giu if cb.cach == "HS" else p.bat.SOC_min + cb.bien) - 0.01), -1.0 if r["t_bat_infeasible_s"] > 0 else du_ap((r["V_cat_min"] / 6, r["V_ha_min"] / 6))          # bớt 1 điểm %: sai số của lần chỉnh công suất cuối
        if cb.cach == "HS" and cb.tu_chua:                       # điện áp tốt nhất đạt được khi chừa nhiều pin hơn
            du[1] = muc_chua(p, ke, y.bat_aging.Q(), P_max_fc(p, y.fc_dV, y.fc_kho), y.bat_aging.R(), cb.bien)[1]
    else:
        du[2], du[3] = r["SOC_ha"] - p.bat.SOC_min, V(r) - 3.0
        if cb.hong_stack:
            q = bay(dict(h, su_co=(float(h["t"][h["phase"] == "hanh_trinh"][0]) + 3600.0, 2)))
            du[4], du[5] = q["SOC_ha"] - 0.10, V(q) - 3.0
    return (r["H2_g"], r["fc_dV_uV"], r["Ah_throughput"] + r["Ah_nap"], r["SOC_min"], r["T_eq_S_K"], r["SOC_end"], r["Ah_nap"]), du


def bang(cb, w):
    """(bảng [x, s, đại lượng] trung bình các chuyến gió; bảng [x, s, điều kiện] phần dư xấu nhất)."""
    G = (None, *GIO)
    viec = [(cb, w, x, s, g) for x in XN for s in SN for g in G]
    kq = chay_song_song(nut, viec, len(G))
    B = np.array([k[0] for k in kq], float).reshape(len(XN), len(SN), len(G), 7)[:, :, 1:].mean(2)
    return B, np.array([k[1] for k in kq], float).reshape(len(XN), len(SN), len(G), len(DK)).min(2)


def noi(M, x, s, j):
    """Nội suy song tuyến tính đại lượng j theo (x, s), mảng."""
    a = np.clip(np.searchsorted(XN, x, "right") - 1, 0, len(XN) - 2); b = np.clip(np.searchsorted(SN, s, "right") - 1, 0, len(SN) - 2)
    XA, SA = np.array(XN), np.array(SN)
    u = np.clip((x - XA[a]) / (XA[a + 1] - XA[a]), 0, 1); v = np.clip((s - SA[b]) / (SA[b + 1] - SA[b]), 0, 1)
    return (1 - u) * (1 - v) * M[a, b, j] + u * (1 - v) * M[a + 1, b, j] + (1 - u) * v * M[a, b + 1, j] + u * v * M[a + 1, b + 1, j]


class BaiToan:
    def __init__(self, cb):
        p = self.p = Params().with_(**{**dict(cb.kw), "bata.ngay_moi_chuyen": cb.ngay, "bata.T_store": cb.T_kho,
                                       **({"bata.k_cyc": tuple(cb.pin_kem * k for k in Params().bata.k_cyc)} if cb.pin_kem != 1 else {})})
        self.cb, w = cb, 0.8
        for _ in range(2):                                      # phần già do cất tự khớp với tần suất bay
            self.M, self.D = bang(cb, round(w, 2))
            chay = noi(self.M, np.array([0.6]), np.array([8.0]), 1)[0]
            w = p.fca.v_ngay * cb.ngay / (p.fca.v_ngay * cb.ngay + chay)
        self.w = w
        m = [noi(self.M, np.array([0.6]), np.array([8.0]), j)[0] for j in range(7)]
        d, self.S = LCODegradation(p), [0.0]                    # dung lượng mất theo tuổi pin với đúng cách dùng này
        n = KY / cb.ngay
        while self.S[-1] < SN[-1] and len(self.S) < 900:
            d.apply_mission(n * (m[2] - m[6]), m[3], 1, 0, T=m[4], n=n, Ah_nap=n * m[6], SOC_end=m[5])
            self.S.append(min(d.S_loss, SN[-1]))
        self.S = np.array(self.S)
        self.X = np.linspace(0, XN[-1], 129)
        X, S = np.meshgrid(self.X, self.S, indexing="ij")
        self.h2, self.nap = noi(self.M, X, S, 0), noi(self.M, X, S, 6)
        self.dx = n * (noi(self.M, X, S, 1) + p.fca.v_ngay * cb.ngay) / p.fca.dV_EoL
        self.ok = np.min([noi(self.D, X, S, j) for j in range(len(DK))], axis=0) >= 0
        self.ok[-1, :] = False; self.ok[:, -1] = False          # hết vùng bảng
        a = int(np.argmin(np.abs(self.S - 8.0)))                # giờ chạy của FC từ lúc mới tới mức già x, với tần suất bay này
        gio = len(ho_so(p, None, 2.0, cb.dT, cb.V)["t"]) / 3600 * n
        self.gio = np.concatenate([[0.0], np.cumsum(np.diff(self.X) / (0.5 * (self.dx[1:, a] + self.dx[:-1, a])))]) * gio
        if cb.trong_do:
            self.ok[(self.X > X_DO + 1e-9) | (self.gio > GIO_DO), :] = False; self.ok[:, self.S > 20.0] = False
        self.n = n

    def chay_ky(self, g):
        return self.n * (self.h2 * g.H2 + self.nap * 22.8 / 0.9 / 1000 * GIA_DIEN)

    def giai(self, g=Gia(), hd=("giu", "pin", "fc", "ca")):
        """Lặp giá trị. Trả (V, hành động tốt nhất [x, b])."""
        gam = np.exp(-g.lai * KY / 365)
        nx, nb = len(self.X), len(self.S)
        c = np.where(self.ok, self.chay_ky(g), 1e6)
        x2 = np.clip(self.X[:, None] + self.dx, 0, self.X[-1])
        i = np.clip((x2 / (self.X[1] - self.X[0])).astype(int), 0, nx - 2); u = x2 / (self.X[1] - self.X[0]) - i
        b2 = np.minimum(np.arange(nb) + 1, nb - 1)[None, :].repeat(nx, 0)
        V = np.zeros((nx, nb))
        for k in range(6000):
            Q = c + gam * ((1 - u) * V[i, b2] + u * V[i + 1, b2])           # bay một kỳ từ trạng thái này
            L = {"giu": Q, "pin": g.PIN + g.cong + Q[:, :1].repeat(nb, 1), "fc": g.FC + g.cong + Q[:1, :].repeat(nx, 0), "ca": np.full((nx, nb), g.PIN + g.FC + g.cong + Q[0, 0])}
            A = np.stack([L[h] if h in hd else np.full((nx, nb), 1e12) for h in ("giu", "pin", "fc", "ca")])
            W = A.min(0)
            if np.max(np.abs(W - V)) < 1e-3:
                break
            V = W
        return W, A.argmin(0), Q[0, 0]

    def doi_may(self, D, g=Gia(), nam=150.0):
        """Chạy từ lúc mới theo bản đồ quyết định D. Trả (USD quy đều mỗi năm, gồm bộ đầu tiên; các lần thay)."""
        x, b, t, lan = 0.0, 0, 0.0, []
        gam, he_so, tong = np.exp(-g.lai * KY / 365), 1.0, g.FC + g.PIN
        ck, mau = self.chay_ky(g), 0.0
        while t < nam * 365:
            i = int(round(x / (self.X[1] - self.X[0])))
            a = int(D[i, b])
            if a:
                lan.append((t / 365, ("", "pin", "FC", "cả hai")[a], x, self.S[b]))
                tong += he_so * (g.cong + (g.PIN if a in (1, 3) else 0) + (g.FC if a in (2, 3) else 0))
                b, x = (0 if a in (1, 3) else b), (0.0 if a in (2, 3) else x)
                i = int(round(x / (self.X[1] - self.X[0])))
            if not self.ok[i, b]:
                return np.inf, lan
            tong += he_so * ck[i, b]
            mau += he_so * KY / 365
            x, b, t, he_so = x + self.dx[i, b], min(b + 1, len(self.S) - 1), t + KY, he_so * gam
        return tong / mau, lan

    def P_mat(self, x):
        """% công suất dùng được đã mất (theo giới hạn điện áp của hãng), % điện áp sụt ở dòng định mức, và % công suất lớn nhất đã mất nếu bỏ giới hạn đó, khi FC ở mức x."""
        p = self.p; y = he(p, (x, self.w, 0.0))
        s = FuelCellStack(p)
        mat = lambda q: 100 * (1 - P_max_fc(q, y.fc_dV, y.fc_kho) / P_max_fc(q, 0, 0))
        return mat(p), 100 * y.dV_dinh_muc * 1e-6 / (float(s.V0(p.fc.I_max)) / p.fc.n_cell), mat(p.with_(**{"fc.V_min": 0.0}))


def ta(bt, D, g, ra, le="   "):
    c, lan = bt.doi_may(D, g)
    if not np.isfinite(c):
        ra(le + "không bay được dù linh kiện còn mới"); return c
    F, B = [z for z in lan if z[1] in ("FC", "cả hai")], [z for z in lan if z[1] in ("pin", "cả hai")]
    nam = lambda z: float(np.mean(np.diff([0.0] + [q[0] for q in z]))) if z else np.nan      # khoảng cách trung bình giữa hai lần thay
    tb = lambda z, k: float(np.mean([q[k] for q in z])) if z else np.nan
    Pm, dV, Pt = bt.P_mat(tb(F, 2)) if F else (np.nan,) * 3
    ra(le + f"{c:6.0f} USD/năm ({c / 365 * bt.cb.ngay:.2f} USD/chuyến) | FC dùng {nam(F):.1f} năm ({np.interp(tb(F, 2), bt.X, bt.gio):.0f} giờ chạy), thay khi mất {Pm:.0f}% công suất dùng được (x = {tb(F, 2):.2f}, sụt {dV:.0f}% điện áp ở dòng định mức, mất {Pt:.0f}% công suất lớn nhất nếu không có giới hạn 24 V)"
       f" | pin dùng {nam(B):.1f} năm, thay khi mất {tb(B, 3):.0f}% dung lượng, pack {1e3 * R_pack(bt.p, r_Q(bt.p) * tb(B, 3)):.0f} mΩ | thay cùng lúc {sum(z[1] == 'cả hai' for z in lan)}/{len(lan)} lần")
    return c


def ban_do(bt, D, ra):
    KH = "·BFX"
    b = [int(np.argmin(np.abs(bt.S - s))) for s in (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 28)]
    ra("      bản đồ quyết định (· giữ, B thay pin, F thay FC, X thay cả hai); hàng: FC mất % công suất dùng được; cột: pin mất " + " ".join(f"{bt.S[k]:.0f}" for k in b) + " %")
    for x in np.arange(0, 3.01, 0.25):
        i = int(round(x / (bt.X[1] - bt.X[0])))
        ra(f"      {bt.P_mat(x)[0]:4.0f}%  " + "  ".join(KH[int(D[i, k])] for k in b))


def main():
    phan = sys.argv[1] if len(sys.argv) > 1 else "1"
    ra = Ghi(f"nc5_thay_linh_kien_{phan}")
    g0 = Gia()
    ra(f"FC {g0.FC:.0f} USD (3 stack), pin {g0.PIN:.0f} USD, H2 {1e3 * g0.H2:.1f} USD/kg, {g0.cong:.0f} USD mỗi lần dừng thay, chiết khấu {100 * g0.lai:.0f}%/năm; nhiệm vụ 2 giờ, chỉ bay khi điện áp pin dự kiến từ {V_CHO_BAY:.2f} V/cell lúc hạ, {V_CHO_CAT:.2f} lúc cất và SOC lúc hạ đủ mức chừa; bay ở 15 °C, cất ở 25 °C trừ khi ghi khác. Tính cả bộ đầu tiên.")
    TS = ((1.0, "1 chuyến/ngày"), (0.25, "4 chuyến/ngày"), (7.0, "1 chuyến/tuần"))
    if phan == "1":
        for ngay, tn in TS:
            ra(f"\n{tn}")
            for cach, V, td in (("HS", None, True), ("HS", None, False), ("HS", 21.0, True), ("HS", 21.0, False), ("E", None, True), ("A", None, True), ("A", None, False), ("A", 21.0, True)):
                bt = BaiToan(CanhBay(cach, ngay, V=V, trong_do=td)); W, D, _ = bt.giai(g0)
                ra(f"  {cach}, bay {V or V_BAY:.0f} m/s{', chỉ trong vùng có số đo' if td else ', ngoại suy tới khi không bay được hoặc hết bảng (x = 3,2)'} (phần FC già do cất kho {100 * bt.w:.0f}%)")
                ta(bt, D, g0, ra)
                if cach in ("HS", "A") and ngay == 1.0 and not td and V is None:
                    ban_do(bt, D, ra)
                    ra("      không bay được vì: " + "; ".join(f"FC x={x} pin −{s:.0f}%: {', '.join(t for t, d in zip(DK, bt.D[i, j]) if d < 0)}" for i, x in enumerate(XN) for j, s in enumerate(SN) if x in (0.0, 0.8, 1.6, 2.4, 3.2) and s in (0.0, 15.0, 25.0) and min(bt.D[i, j]) < 0))
        ra(f"\nSiêu tụ (nếu lắp) thay theo thời gian cất, không theo số chuyến: 5,8–22 năm (§5.4), tức {GIA_SC / 22:.0f}–{GIA_SC / 5.8:.0f} USD mỗi năm tiền cell, chưa kể DC/DC và H2 cho khối lượng thêm.")
    elif phan == "2":
        bt = BaiToan(CanhBay()); 
        ra(f"\nHS, 1 chuyến/ngày, {V_BAY:.0f} m/s. Chỉ đổi giá (không phải mô phỏng lại):")
        for ten, g in [("danh nghĩa", g0)] + [(f"FC {k:.0f} USD", Gia(FC=k)) for k in (1500.0, 3000.0, 8745.0)] + [(f"pin {k:.0f} USD", Gia(PIN=k)) for k in (400.0, 1000.0)] + \
                      [(f"H2 {k:.0f} USD/kg", Gia(H2=k / 1e3)) for k in (10.0, 100.0, 200.0)] + [(f"mỗi lần dừng thay {k:.0f} USD", Gia(cong=k)) for k in (0.0, 300.0, 1000.0)] + [("không chiết khấu", Gia(lai=1e-3))]:
            ra(f"  {ten}"); ta(bt, bt.giai(g)[1], g, ra)
        ra("\nĐổi mô hình hoặc điều kiện bay (mô phỏng lại bảng), HS và A:")
        for ten, k in [("FC: hệ số bi quan, vừa lấy ra khỏi kho", dict(kw=tuple(FC_SETS["vua_ra_kho"].items()))), ("FC: phần khi chạy già nhanh hơn", dict(kw=tuple(FC_SETS["chay_gia_nhanh"].items()))),
                       ("FC: không già khi cất kho (trái số đo)", dict(kw=tuple(FC_SETS["khong_cat_giu"].items()))), ("đổi tải gần như không hại FC", dict(kw=(("fca.chg_mode", "kW"),))),
                       ("pin già do sạc xả nhanh gấp 2,5", dict(pin_kem=2.5)),
                       ("điện trở pin tăng chậm, 3,3% mỗi 1% ([DOE])", dict(kw=(("bata.he_so_r", 1.0),))), ("điện trở pin tăng nhanh, 13% mỗi 1% ([Wg13] cell B)", dict(kw=(("bata.he_so_r", 4.0),))),
                       ("điện trở pin tăng rất nhanh, 23% mỗi 1% ([Wg13] cell C)", dict(kw=(("bata.he_so_r", 7.0),))), ("điểm gãy của pin chỉ tính phần sạc xả", dict(kw=(("bata.gay_o", "chu_ky"),))),
                       ("ngày lạnh 5 °C", dict(dT=-10.0)), ("ngày lạnh 0 °C", dict(dT=-15.0)), ("ngày lạnh −5 °C", dict(dT=-20.0)), ("ngày lạnh −5 °C, điện trở pin tăng 23% mỗi 1%", dict(dT=-20.0, kw=(("bata.he_so_r", 7.0),))), *[(f"ngày lạnh {t} °C, luôn chừa 35%", dict(dT=d, tu_chua=False)) for t, d in (("5", -10.0), ("0", -15.0), ("−5", -20.0))], ("ngày nóng 30 °C, cất 35 °C", dict(dT=15.0, T_kho=35.0)), ("biên chừa pin 10%", dict(bien=0.10))]:
            ra(f"  {ten}")
            for c in ("HS",) if k.get("tu_chua") is False else ("HS", "A"):
                q = BaiToan(CanhBay(c, 1.0, **k)); ta(q, q.giai(g0)[1], g0, ra, f"   {c:2s} ")
    elif phan == "6":
        ra(f"\n{V_BAY:.0f} m/s, 15 °C, chỉ trong vùng có số đo")
        for ngay, tn in TS:
            for ten, k in (("danh nghĩa (sạc tới C/5, điểm gãy 10%)", {}), ("sạc tới C/40", dict(pin_kem=1.22)), ("không có điểm gãy", dict(kw=(("bata.m_knee", 1.0),)))):
                ra(f"  {tn}, {ten}")
                for c in ("HS", "A") if ngay == 1.0 else ("HS",):
                    q = BaiToan(CanhBay(c, ngay, **k)); ta(q, q.giai(g0)[1], g0, ra, f"   {c:2s} ")
    elif phan == "5":
        T = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
        ra.ten += f"_{T:.0f}C"
        ra(f"\nHS, 1 chuyến/ngày, {V_BAY:.0f} m/s, bay ở {T:.0f} °C, cất ở 25 °C, chỉ trong vùng có số đo. Siêu tụ 10S kèm DC/DC 0,325 kg; chưa tính tiền cell ({GIA_SC:.0f} USD cho 2 nhánh, dùng 5,8–22 năm) và tiền DC/DC. Sấy pin: điện dưới đất, không nặng thêm.")
        for ten, k in (("không biện pháp nào", {}), ("sấy pin tới 25 °C trước khi bay", dict(kw=(("batt.dT0", max(25.0 - T, 0.0)),))), ("siêu tụ 1 nhánh, già hết mức", dict(sc=(1, 1.0))),
                       ("siêu tụ 2 nhánh, mới", dict(sc=(2, 0.0))), ("siêu tụ 2 nhánh, già hết mức", dict(sc=(2, 1.0)))):
            ra(f"  {ten}")
            q = BaiToan(CanhBay("HS", 1.0, dT=T - 15.0, **k)); ta(q, q.giai(g0)[1], g0, ra)
    else:
        CB = [("HS", None)] if phan == "3" else [("HS", None), ("HS", 21.0), ("A", None), ("A", 21.0)]
        for ngay, tn in TS:
            for cach, V in CB:
                bt = BaiToan(CanhBay(cach, ngay, V=V, hong_stack=phan == "4"))
                ra(f"\n{cach}, {tn}" + (f", bay {V or V_BAY:.0f} m/s, chịu được hỏng một stack" if phan == "4" else ""))
                for cg in (0.0, 100.0, 300.0, 1000.0) if phan == "3" else (100.0,):
                    g = Gia(cong=cg)
                    ra(f"  mỗi lần dừng thay {cg:.0f} USD")
                    ta(bt, bt.giai(g)[1], g, ra, "   tối ưu, thay lệch nhau    ")
                    ta(bt, bt.giai(g, ("giu", "ca"))[1], g, ra, "   luôn thay cả hai một lượt ")
                x10 = np.interp(10.0, [bt.P_mat(x)[1] for x in np.linspace(0, 2.1, 43)], np.linspace(0, 2.1, 43))
                fc, pin = bt.X[:, None] >= x10, bt.S[None, :] >= 20.0
                D = np.where(fc & pin, 3, np.where(fc, 2, np.where(pin, 1, 0)))
                # tới ngưỡng thì thay đúng linh kiện đó; nếu làm vậy mà vẫn chưa bay được nhiệm vụ thì thay thêm linh kiện kia
                sau = {0: bt.ok, 1: bt.ok[:, :1].repeat(len(bt.S), 1), 2: bt.ok[:1, :].repeat(len(bt.X), 0), 3: np.ones_like(bt.ok)}
                for d0, thu in ((0, (0, 1, 2, 3)), (1, (1, 3)), (2, (2, 3))):
                    chon = np.full(D.shape, 3)
                    for a in thu[::-1]:
                        chon = np.where(sau[a], a, chon)
                    D = np.where((np.where(fc & pin, 3, np.where(fc, 2, np.where(pin, 1, 0)))) == d0, chon, D)
                ra(f"  ngưỡng thông dụng: FC sụt 10% điện áp ở dòng định mức (x = {x10:.2f}), pin mất 20%, hoặc khi hết bay được"); ta(bt, D, g0, ra)
                if phan == "3":
                    for k in (1500.0, 3000.0, 8745.0):
                        g = Gia(FC=k); a, b = bt.doi_may(bt.giai(g)[1], g)[0], bt.doi_may(D, g)[0]
                        ra(f"  giá FC {k:.0f} USD: tối ưu {a:.0f}, ngưỡng thông dụng {b:.0f} USD/năm, gấp {b / a:.1f} lần")
                    bt = BaiToan(CanhBay(cach, ngay, V=V, trong_do=False))
                    ra(f"\n{cach}, {tn}, bỏ trần số đo (ngoại suy tới khi không bay được hoặc hết bảng, x = 3,2)\n  mỗi lần dừng thay {g0.cong:.0f} USD")
                    ta(bt, bt.giai(g0)[1], g0, ra, "   tối ưu, thay lệch nhau    ")
                    ta(bt, bt.giai(g0, ("giu", "ca"))[1], g0, ra, "   luôn thay cả hai một lượt ")
    ra.luu()


if __name__ == "__main__":
    main()
