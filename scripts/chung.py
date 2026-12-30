"""Phần dùng chung cho các nghiên cứu nc*.py: trạng thái già, gió, các cách chia tải, mốc tối ưu, chạy song song.

Mỗi chuyến: cất cánh thẳng đứng, leo, hành trình ở 100 m, hạ độ cao, hạ cánh thẳng đứng thật (uavsim/mission.py).
Đạt nhiệm vụ: SOC lúc bắt đầu hạ cánh ≥ 0,30 ([Ku18]), điện áp pin ≥ 3,0 V/cell ở mọi pha. Mọi cách bay cùng một luật khi gần hết H2 (bình còn 3%): tắt fuel cell, pin bay nốt; vẫn tính là đạt nếu đủ hai điều trên.
"""
import functools
import os
import sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np  # noqa: E402
from uavsim import Scenario, System, build_profile, ems, run_mission  # noqa: E402
from uavsim import Params as _Params  # noqa: E402
from uavsim.atmosphere import isa  # noqa: E402
from uavsim.battery import BatteryPack, v_oc_cell  # noqa: E402
from uavsim.chi_phi import GIA_FC, GIA_H2, GIA_PIN, X_THAY, chi_phi_chuyen, pin_gia, q_tho  # noqa: E402
from uavsim.do_muc_gia import V_CHO_BAY, V_CHO_CAT, du_ap, P_max_fc, P_pin_theo_chuyen, R_cho_phep, R_tu_cat_canh, V_du_kien, du_tru  # noqa: E402
from uavsim.fuelcell import FuelCellStack, phan_tai_cao  # noqa: E402
from uavsim.gio import chuoi_dryden, gio_ngau_nhien, thu_vien  # noqa: E402
from uavsim.sim import can_H2, dat_nhiem_vu  # noqa: E402



def _doc_ghi_de(chu):
    """'bat.R0=0.02; aero.tai=Q25' → từ điển tham số."""
    ra = {}
    for x in filter(None, (z.strip() for z in chu.split(";"))):
        k, v = (z.strip() for z in x.split("=", 1))
        try:
            ra[k] = float(v)
        except ValueError:
            ra[k] = v
    return ra


# Tham số mô hình đặt từ ngoài cho cả nghiên cứu (biến môi trường GHI_DE), để chạy lại cùng một script ở mức tham số khác mà không sửa code
GHI_DE = _doc_ghi_de(os.environ.get("GHI_DE", ""))


def Params():
    return _Params().with_(**GHI_DE)


KQ = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
KT = 0.5144
# (mức già FC theo dV_EoL ở tải trung bình, phần do cất kho, pin mất % dung lượng). Trong vùng có số đo: FC tới −29% công suất ([Zh14]), pin tới 20%
TT = {"mới": (0.0, 0.0, 0.0), "già vừa": (0.6, 0.8, 8.0), "già": (1.2, 0.8, 15.0)}


def r_Q(p):
    """% tăng điện trở của phần cell cho mỗi 1% mất dung lượng ở 25 °C."""
    return p.bata.he_so_r * float(np.interp(25.0, p.bata.T_cyc, p.bata.r_Q))


def _phan_cell(p):
    return 1 - p.batt.f_day if p.batt.on else 1.0


def R_pack(p, tang):
    """Ω của cả pack ở 25 °C khi phần cell đã tăng `tang` %."""
    return p.bat.R0 * (1 + _phan_cell(p) * tang / 100)


def tang_tu_R(p, R):
    """Ngược của R_pack: % tăng của phần cell khi cả pack đo được R (Ω)."""
    return 100 * (R / p.bat.R0 - 1) / _phan_cell(p)


# Khoảng của các hệ số pin (mo_hinh §5.2, §5.3), dùng chung cho nc3 phần 6–7, nc4 phần 2 và nc7. R_cell, R_day: Ω của sáu cell và của dây nối khi pack còn mới
KHOANG_R = {"R_cell": (0.009, 0.026), "R_day": (0.0005, 0.003)}
KHOANG_V = {"batt.f_ct": (0.37, 0.79), "batt.n_bv": (3.0, 5.5), "batt.E_ct": (50000.0, 70000.0), "batt.E_s": (5000.0, 15000.0), "batt.k_soc": (0.10, 0.27), "batt.k_cao": (0.0, 0.86)}
# Công suất treo thật so với 2850 W: −3 tới +7% theo khoảng hiệu suất cánh quạt và động cơ (mo_hinh §4), nới đầu trên tới +10% cho sai khối lượng và việc giữ thăng bằng khi có gió (⚪)
KHOANG_TREO = {"aero.P_hover": (0.97 * 2850.0, 1.10 * 2850.0)}
# Phần sụt áp hình thành chậm của pin (§5.3): làm điện trở đo được trong đỉnh 10 s lúc cất cánh thấp hơn lúc hạ cánh
KHOANG_CHAM = {"batt.f_cham": (0.0, 0.5), "batt.tau_cham": (10.0, 40.0)}


def dat_R(kw):
    """Đổi cặp R_cell, R_day trong từ điển tham số thành bat.R0 và batt.f_day."""
    kw = dict(kw)
    c, d = kw.pop("R_cell"), kw.pop("R_day")
    return {**kw, "bat.R0": c + d, "batt.f_day": d / (c + d)}


def he(p, tt, soa=0.0, R=None):
    """Hệ nguồn ở mức già tt = tên trong TT hoặc (x FC, phần do cất, % pin mất). R: đặt thẳng điện trở pack (Ω ở 25 °C) thay cho luật tăng theo dung lượng."""
    x, w, s = TT[tt] if isinstance(tt, str) else tt
    y = System(p)
    y.fc_dV = x * p.fca.dV_EoL
    y.fc_kho, y.bat_aging.S_loss, y.bat_aging.R_inc, y.sc_SoA = w * y.fc_dV, s, r_Q(p) * s if R is None else tang_tu_R(p, R), soa
    return y


# Tốc độ bay khi nghiên cứu không tự đặt V. 19 m/s = 1,27 lần tốc độ thất tốc. Trước 29/12/2026 dùng 21 m/s của Q25; từ khi áp giới hạn 24 V của stack, nguồn đã già (x = 1,2)
# không bay nổi 2 giờ ở 21 m/s dù chia tải kiểu nào (nc1 phần 6, nc2, nc11), nên mọi so sánh ở nguồn già phải làm ở tốc độ còn bay được.
V_BAY = float(os.environ.get("V_BAY") or 0) or 19.0


@functools.lru_cache(maxsize=24)
def ho_so(p, gio=None, gio_bay=2.0, dT=0.0, V=None, h=100.0, ha="thuc"):
    """Hồ sơ tải. gio: None = êm; số nguyên = hạt giống chọn ngẫu nhiên một chuyến đo thật; ("Dryden", u20 kt, hạt giống)."""
    V, n = V or V_BAY, int(gio_bay * 36000) + 10
    if gio is None:
        g = None
    elif isinstance(gio, tuple):
        g = chuoi_dryden(100.0, gio[1] * KT, 21.0, n, seed=gio[2])
    else:
        g = gio_ngau_nhien(gio, int(n * (V or 21.0) / 21.0) + 20)[0]
    return build_profile(p, Scenario(t_cruise=gio_bay * 3600, h_cruise=h, dT=dT, V_a=V, gio=g, ha_canh=ha))


def dieu_khien(ten, p, ke, y, bien=0.05, tau=60.0, biet=None, P_co_dinh=220.0, toc_do=ems.RATE_FRAC, lech=(1.0, 0.0), chu_ky=1800.0, cuoi=600.0, deu_ca_vtol=None, nguong=(V_CHO_BAY, V_CHO_CAT), chinh_tiep=True, tu_chua=True):
    """(chiến lược, có nên bay). ke: hồ sơ dự kiến (bay êm). biet = (Q, P_max, R) mà bộ điều khiển tin; mặc định biết đúng.

    A bám tải; A60 bám tải có lọc; B pin gánh đều, không lọc; E = B + lọc ("FC êm"); E* mức gánh tính theo chuyến; E*v tính lại liên tục khi bay;
    HS công suất không đổi, chỉnh lại mỗi chu_ky giây (30 phút) và lần cuối khi còn `cuoi` giây (10 phút); deu_ca_vtol = None: giữ đều cả khi cất và hạ cánh nếu điện áp dự kiến khi làm vậy vẫn đạt nguong = (lúc hạ, lúc cất),
    không thì FC phát hết sức ở các pha đó; tu_chua: chừa thêm pin khi điện áp hạ cánh dự kiến quá thấp (muc_chua), biên không nhỏ hơn `bien`. NT hai mức có trễ; ECMS thích nghi. Trừ A và A60, mọi cách dùng cùng mức chừa và được nạp lại pin.
    """
    Q, Pm, R = biet or (y.bat_aging.Q(), P_max_fc(p, y.fc_dV, y.fc_kho), y.bat_aging.R())
    k = dict(toc_do=toc_do, sai_Q=lech[0], lech_I=lech[1])
    ht = ke["phase"] == "hanh_trinh"
    het, tb = ke["t"][ht][-1] / 3600, float(ke["P_load"][ht].mean())
    if ten == "A":
        return ems.ChiaTai(P_pin=0.0, SOC_giu=0.0, **k), True
    if ten == "A60":
        return ems.ChiaTai(P_pin=0.0, SOC_giu=0.0, tau=tau, **k), True
    if ten in ("B", "E"):
        S, bay = du_tru(p, ke, Q, Pm, P_pin=P_co_dinh, bien=bien, R=R)
        return ems.ChiaTai(P_pin=P_co_dinh, tau=tau if ten == "E" else 0.0, hoi=True, SOC_giu=S, **k), bay
    if ten == "HS" and tu_chua:
        bien = muc_chua(p, ke, Q, Pm, R, bien, nguong)[0]
    Pp, L, bay, E = P_pin_theo_chuyen(p, ke, Q, Pm, bien=bien, R=R)
    if ten == "E*":
        return ems.ChiaTai(P_pin=Pp, tau=tau, hoi=True, SOC_giu=L, **k), bay
    k.update(SOC_giu=L, ke_hoach=(het, E, 0.6 * tb))
    if ten == "E*v":
        return ems.ChiaTai(P_pin=Pp, tau=tau, hoi=True, **k), bay
    if ten == "HS":
        if deu_ca_vtol is None:
            deu_ca_vtol = du_ap(V_du_kien(p, ke, Q, R, Pm, bien, deu_ca_vtol=True, toc_do=toc_do), nguong) >= 0
        return ems.HangSo(P_tb=tb, chu_ky=chu_ky, cuoi=cuoi, deu_ca_vtol=deu_ca_vtol, chinh_tiep=chinh_tiep, **k), bay
    if ten == "NT":
        return ems.NguongTre(muc=(max(tb - 2.0 * Pp, 150.0), min(tb, Pm)), **k), bay
    if ten == "ECMS":
        P, h2 = duong_H2(p, y)
        doc = float(np.interp((tb - Pp) / p.fc.eta_dc, P, np.gradient(h2, P))) * 3600 / p.fc.eta_dc      # g H2 mỗi Wh trên bus quanh điểm dự kiến
        return ems.AECMS(duong_H2=(P, h2), phat=usd_moi_W(p), gia_H2=GIA_H2, s0=doc, **k), bay
    raise ValueError(ten)


def duong_H2(p, y, n=61):
    """(công suất net của cả cụm W, H2 g/s) ở mức già hiện tại, độ cao 100 m."""
    s = FuelCellStack(p)
    s.dV_cell_uV, s.dV_kho_uV = y.fc_dV, y.fc_kho
    P = np.linspace(0.0, p.fc.n_stack * s.build_table(isa(100.0)[1]), n)
    return P, np.array([p.fc.n_stack * s.h2_rate(s.current_for(x / p.fc.n_stack)) for x in P])


@functools.lru_cache(maxsize=64)
def _duong_H2(p, x, w):
    return duong_H2(p, he(p, (x, w, 0.0)))


def H2_du_kien(p, ke, P_pin, tt):
    """Gam H2 dự kiến cho cả chuyến (bay êm) nếu FC ở mức già tt = (x, phần do cất) và pin gánh đều P_pin khi hành trình. Dùng để quyết định có bay hay không."""
    P, h2 = _duong_H2(p, *tt)
    ht, dung = ke["phase"] == "hanh_trinh", np.isin(ke["phase"], ems.VTOL)
    leo = ~dung & (np.arange(len(ht)) < np.argmax(ht))
    bay = ht | leo                                            # HS giữ công suất đều từ lúc leo; phần pin dành cho hành trình phải gánh cả phần leo
    x = np.where(dung, ke["P_load"], ke["P_load"][bay].mean() - P_pin * ht.sum() / bay.sum()) / p.fc.eta_dc
    return float(np.interp(np.clip(x, 0.0, P[-1]), P, h2).sum() * ke["dt"])


@functools.lru_cache(maxsize=8)
def _bang_P_max(p, w):
    X = np.linspace(0.0, 2.4, 25)
    return X, np.array([P_max_fc(p, x * p.fca.dV_EoL, w * x * p.fca.dV_EoL) for x in X])


def x_tu_P_max(p, P_max, w=0.8):
    """Suy mức già FC từ công suất lớn nhất đo được dưới đất, coi phần do cất chiếm w."""
    X, Y = _bang_P_max(p, w)
    return float(np.interp(-P_max, -Y, X))


BIEN_MAX = 0.55                                            # chừa nhiều nhất 85% pin


def du_nguon(p, ke, Q, Pm, R, bien):
    """Chừa SOC 0,30 + bien thì FC có đủ công suất cho phần còn lại và bình có đủ H2 (theo số đo trước chuyến) không."""
    Pp, _, du, _ = P_pin_theo_chuyen(p, ke, Q, Pm, bien=bien, R=R)
    return bool(du and H2_du_kien(p, ke, Pp, (round(x_tu_P_max(p, Pm), 4), 0.8)) <= (1 - p.fc.H2_giu) * p.fc.H2_mass)


def muc_chua(p, ke, Q, Pm, R, bien=0.05, nguong=(V_CHO_BAY, V_CHO_CAT)):
    """Biên chừa pin nhỏ nhất, từ `bien` trở lên, để điện áp dự kiến lúc hạ cánh đạt ngưỡng (cộng 0,01 V cho sai số của công thức). Pin già hoặc trời lạnh thì phải chừa nhiều hơn: SOC cao thì điện áp hở mạch
    cao hơn và điện trở chuyển điện tích thấp hơn. Bị chặn bởi công suất FC và lượng H2; không giúp được lúc cất cánh. Trả (biên, phần dư V/cell lớn nhất có thể đạt, có bay được không)."""
    D = lambda b: du_ap(V_du_kien(p, ke, Q, R, Pm, b), nguong)
    d0 = D(bien)
    if not du_nguon(p, ke, Q, Pm, R, bien):
        return bien, d0, False
    if d0 >= 0.15:                                         # dư nhiều: khỏi dò
        return bien, d0, True
    a, b = bien, BIEN_MAX
    if not du_nguon(p, ke, Q, Pm, R, b):
        for _ in range(7):
            m = 0.5 * (a + b)
            a, b = (m, b) if du_nguon(p, ke, Q, Pm, R, m) else (a, m)
        b = a
    db = max(D(b), d0)
    if d0 >= 0 or db < 0:
        return bien, db, d0 >= 0
    a, can = bien, min(0.01, db - 1e-4)
    for _ in range(6):
        m = 0.5 * (a + b)
        a, b = (a, m) if D(m) >= can else (m, b)
    return b, db, True


def usd_moi_W(p, T_C=15.0):
    """USD cho mỗi W đổi công suất của cả cụm FC (hao mòn do đổi tải, m = 1)."""
    a = p.fca
    k = a.k_env * a.k_dung * (1 + a.k_T * max(T_C - 20.0, 0.0)) * GIA_FC / (X_THAY * a.dV_EoL)
    v = a.v_chg / (2 * p.fc.P_rated) if a.chg_mode == "tuong_doi" else a.v_chg_kW / (1000 * p.fc.n_cell)
    return v * k / p.fc.n_stack


class DP(ems.LoadFollowing):
    """Mốc tối ưu: quy hoạch động biết trước toàn bộ tải, giải lùi rồi bay lại trong cùng mô phỏng. Trạng thái: SOC và công suất FC.

    Cùng hàm chi phí, cùng mức chừa lúc bắt đầu hạ cánh và cùng giới hạn tốc độ đổi công suất như các cách khác.
    """

    def __init__(self, p, y, h, san=0.35, usd_Ah=0.0, nS=241, nP=61, buoc=10):
        super().__init__()
        self.p, self.buoc, self.soc0 = p, buoc, 0.20
        f, a = p.fc, p.fca
        self.Pg, h2 = duong_H2(p, y, nP)
        T = float(np.mean([isa(z, h["dT"])[0] for z in h["z_msl"][::600]])) - 273.15
        k = a.k_env * a.k_dung * (1 + a.k_T * max(T - 20.0, 0.0)) * GIA_FC / (X_THAY * a.dV_EoL)
        r = self.Pg / (self.Pg[-1] if a.vung == "P_max" else f.n_stack * f.P_rated)
        cao = np.array([phan_tai_cao(a, x) for x in r])
        v = np.where(r < a.low_frac, a.v_low, cao * a.v_high + (1 - cao) * a.v_mid)
        self.gio = h2 * GIA_H2 + v / 3600 * k                                               # USD mỗi giây khi FC ở mức này
        self.doi = usd_moi_W(p, T) * np.abs(self.Pg[:, None] - self.Pg[None, :])            # [trước, mới]
        b = BatteryPack(p, isa(0.0, h["dT"])[0])
        b.Q, b.R25 = y.bat_aging.Q(), y.bat_aging.R()
        b.T += 3.0                                                                          # pin ấm lên vài độ khi bay
        b.soc = 0.6                                                                         # giữa hành trình
        self.Rb, self.Q, self.usd_Ah = b.sut_ap(15.0) / 15.0, b.Q, usd_Ah
        self.S = np.linspace(self.soc0, 1.0, nS)
        n = int(np.ceil(len(h["P_load"]) / buoc))
        self.L = np.resize(h["P_load"], n * buoc).reshape(n, buoc)
        self.L[-1] = h["P_load"][-1]
        ha = int(np.argmax(np.isin(h["phase"], ("chuyen_ve", "ha_canh")))) // buoc
        self.san = np.where(np.arange(n) < ha, san, 0.05)
        self.V = np.zeros((n + 1, nS, nP), dtype=np.float32)
        self.V0 = p.bat.n_series * v_oc_cell(self.S, p.bat.ocv)
        for i in range(n - 1, -1, -1):
            W = self._W(i, self.S, self.V0)
            self.V[i] = np.min(W[:, None, :] + self.doi[None], axis=2)
        self.reset()

    def reset(self):
        self.t, self.gan = 0, 0

    def _W(self, i, soc, V0):
        """[soc, công suất FC]: chi phí từ bước i tới hết, chưa kể phần đổi tải ở đầu bước i. Tải trung bình trong bước, bình phương dòng tính cả dao động."""
        p, V0 = self.p, V0[:, None, None]
        Pb = self.L[i][None, None, :] - p.fc.eta_dc * self.Pg[None, :, None]
        D = np.maximum(V0 ** 2 - 4 * self.Rb * Pb, 0.0)
        Ib = (V0 - np.sqrt(D)) / (2 * self.Rb)
        ds = np.where(Ib >= 0, Ib, p.bat.eta_charge * Ib).sum(axis=2) / (3600 * self.Q)
        s2 = soc[:, None] - ds
        c = self.gio[None] * self.buoc + np.abs(Ib).sum(axis=2) / 3600 * self.usd_Ah
        c = c + 200.0 * np.maximum(self.san[i] - s2, 0) + 200.0 * np.maximum(s2 - np.maximum(soc[:, None], p.bat.SOC_max), 0)
        j = np.clip((s2 - self.soc0) / (self.S[1] - self.S[0]), 0, len(self.S) - 1.001)
        k = j.astype(int); u = j - k
        a = np.arange(len(self.Pg))[None]
        return c + (1 - u) * self.V[i + 1][k, a] + u * self.V[i + 1][k + 1, a]

    def __call__(self, P_load, soc, P_prev, dt, P_rated_total, eta_dc, pha=None, P_max=None):
        if self.t % self.buoc == 0:
            i = min(self.t // self.buoc, len(self.L) - 1)
            s = np.array([soc])
            self.gan = int(np.argmin(self._W(i, s, self.p.bat.n_series * v_oc_cell(s, self.p.bat.ocv))[0] + self.doi[self.gan]))
        self.t += 1
        return self._gioi_han(self.Pg[self.gan], P_prev, dt, P_rated_total)


def bay_dp(p, tt, h, san=0.35, **k):
    """Bay theo mốc tối ưu; thử ba mức giá cho mỗi Ah quay vòng của pin, giữ lời giải rẻ nhất còn đạt."""
    y = he(p, tt)
    r0 = run_mission(y, h, ems.ChiaTai(P_pin=200.0, tau=60.0, hoi=True, SOC_giu=san), record=False)[1]
    c0 = pin_gia(p, r0) / q_tho(p.bata) * GIA_PIN / max(r0["Ah_throughput"], 1.0)
    kq = [run_mission(y, h, DP(p, y, h, san, m * c0, **k), record=False)[1] for m in (0.5, 1.0, 1.5)]
    dat = [r for r in kq if r["SOC_ha"] >= san - 0.006] or kq
    return min(dat, key=lambda r: chi_phi_chuyen(p, r)["tong"])


def quy_soc(p, r, san=0.35):
    """USD cộng thêm cho cách dùng pin quá mức chừa chung: đổi phần dùng lố thành H2 (0,075 g/Wh, độ dốc đường H2 ở tải hành trình).

    Còn dư pin thì không được cộng điểm: pin dư chỉ bớt được lần sạc dưới đất, phần đó đã tính trong điện và hao mòn pin.
    """
    return max(san - r["SOC_ha"], 0.0) * p.bat.Q0 * 6 * 3.8 * 0.075 * GIA_H2


def chay_song_song(f, viec, chunk=2):
    with ProcessPoolExecutor() as ex:
        return list(ex.map(f, viec, chunksize=chunk))


class Ghi:
    """In ra màn hình và gom lại để lưu vào ket_qua/<tên>.txt."""

    def __init__(self, ten):
        self.ten, self.L = ten, []

    def __call__(self, s=""):
        print(s, flush=True); self.L.append(s)

    def luu(self):
        open(os.path.join(KQ, self.ten + ".txt"), "w", encoding="utf-8").write("\n".join(self.L).rstrip() + "\n")


def khoang(k, n, tin=0.95):
    """Khoảng tin cậy Clopper–Pearson của tỉ lệ k/n."""
    from scipy.stats import beta
    a = (1 - tin) / 2
    return (0.0 if k == 0 else float(beta.ppf(a, k, n - k + 1)), 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k)))
