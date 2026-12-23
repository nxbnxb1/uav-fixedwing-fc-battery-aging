"""Rút thư viện gió đo thật bằng UAV cánh bằng từ hai bộ dữ liệu mở (dữ liệu gốc không lưu vào repo).

RAAVEN : de Boer et al. (2021), doi:10.5281/zenodo.5142491 (CC BY 4.0); mô tả ở Cleary et al. (2022), ESSD 14:2129. 12 chuyến, 10 Hz.
BLUECAT5: Bailey et al. (2020), doi:10.5281/zenodo.3701845 (CC BY 4.0); mô tả ở ESSD 12:1759. Chỉ lấy máy BCT5B, bay ngang dưới 120 m;
          không lấy máy leo xoắn tới 900 m (gió đổi theo độ cao và sai số theo hướng bay lẫn vào phần rối), 200 Hz.
Cách xử lý (v1.0):
 - lấy đoạn bay ổn định cao trên 45 m; RAAVEN có cờ chất lượng gió, BLUECAT5 không có cờ nên lọc theo giới hạn giá trị;
 - bỏ trung bình trượt 300 s trên cả đoạn bay liên tục; với BLUECAT5 chỉ giữ các đoạn BAY THẲNG từ 40 s; RAAVEN phần lớn bay vòng rộng nên
   giữ cả lúc vòng, dựa vào cờ chất lượng gió của tác giả (hạn chế: sai số theo hướng bay có thể còn sót);
 - chiếu phần rối lên hướng gió trung bình tại chỗ: u dọc gió, v ngang gió, w đứng (dương = đi lên);
 - đổi thời gian thành quãng đường qua không khí (rối đông cứng của Taylor), mẫu mỗi 2,1 m (10 Hz ở 21 m/s).
Mỗi chuyến đo giữ riêng, không nối các chuyến với nhau. Ghép thành chuỗi dài cho mô phỏng: uavsim/gio.py ghep_gio.
Chạy: python scripts/rut_du_lieu_gio.py RAAVEN|BLUECAT5 → ket_qua/gio_thu_vien_<tên>.npz (cm/s, int16, khoá "chuyến|đoạn") và .txt
"""
import json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
UA = {"User-Agent": "Mozilla/5.0 (compatible; du-lieu-nghien-cuu)"}
V, DT, WIN, DAI_MIN = 21.0, 0.1, 300.0, 40.0
L = []


def ra(s):
    print(s, flush=True); L.append(s)


def mo(u):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except OSError:
            time.sleep(3 * (i + 1))
    raise OSError(u)


def tep(rec, loc):
    return {f["key"]: f["links"]["self"] for f in json.loads(mo(f"https://zenodo.org/api/records/{rec}"))["files"] if any(x in f["key"] for x in loc)}


def truot(x, n):
    n = min(n, len(x)); k = np.cumsum(np.insert(x, 0, 0.0)); i = np.arange(len(x))
    a, b = np.maximum(i - n // 2, 0), np.minimum(i + n // 2 + 1, len(x))
    return (k[b] - k[a]) / (b - a)


def doan(ok, n_min):
    i = np.flatnonzero(np.diff(np.concatenate([[0], ok.astype(int), [0]])))
    return [(a, b) for a, b in zip(i[::2], i[1::2]) if b - a >= n_min]


def xu_ly(e, n, w, tas, lien, thang, dt):
    """lien: mẫu dùng được, bay ổn định (để tách gió nền); thang: đang bay thẳng. Trả list mảng (3, k)."""
    kq = []
    k = max(1, int(round(DT / dt)))
    for a, b in doan(lien, int(120 / dt)):
        m = (b - a) // k * k
        f = lambda y: y[a:a + m].reshape(-1, k).mean(1)
        x = np.cumsum(f(tas)) * k * dt
        g = np.arange(x[0], x[-1], V * DT)
        E, N, W = (np.interp(g, x, f(y)) for y in (e, n, w))
        th = np.interp(g, x, f(thang.astype(float))) > 0.99
        nw = int(WIN / DT)
        me, mn = truot(E, nw), truot(N, nw)
        s = np.maximum(np.hypot(me, mn), 0.3)
        r = np.stack([((E - me) * me + (N - mn) * mn) / s, (-(E - me) * mn + (N - mn) * me) / s, W - truot(W, nw)])
        kq += [r[:, c:d] for c, d in doan(th, int(DAI_MIN / DT))]
    return kq


def raaven(b):
    import netCDF4
    d = netCDF4.Dataset("x", memory=b); g = lambda k: np.ma.filled(d[k][:].astype(float), np.nan)
    e, n, w, tas = g("eastward_wind"), g("northward_wind"), g("vertical_wind"), g("TAS")
    fs = g("Flight_State")                                       # trăm: 1 = đang bay; chục: 1 = bay bằng; đơn vị: 0 = thẳng, 1 = vòng
    ok = (g("wind_flag") == 0) & (fs // 100 == 1) & ((fs % 100) // 10 == 1) & (g("alt") - 180 > 45) & np.isfinite(e + n + w + tas)   # mặt hồ Michigan khoảng 177 m
    # máy này phần lớn bay vòng rộng (chỉ 0–28 phút thẳng mỗi chuyến, đoạn thẳng rất ngắn), nên giữ cả lúc vòng; cờ wind_flag của tác giả đã loại mẫu gió xấu
    return xu_ly(*(np.nan_to_num(y) for y in (e, n, w, tas)), ok, ok, 0.1), f"bay bằng {ok.sum() / 600:.0f} phút, trong đó thẳng {(ok & (fs % 10 == 0)).sum() / 600:.0f}"


def bct5(b):
    import netCDF4
    d = netCDF4.Dataset("x", memory=b); g = lambda k: np.ma.filled(d[k][:].astype(float), np.nan)
    ten = list(d.variables)
    e, n, w, tas = g("u"), g("v"), g("w"), g("airspeed"); dt = float(np.median(np.diff(g("elapsed_time"))))
    ok = (g("z") > 45) & (np.abs(e) < 40) & (np.abs(n) < 40) & (np.abs(w) < 20) & (tas > 10) & (tas < 60)
    m = int(30 / dt)
    for a, c in doan(ok, 1):                      # bỏ 30 s đầu và cuối: tác giả cảnh báo sai khi vào/ra đường bay
        ok[a:a + m] = False; ok[max(a, c - m):c] = False
    kx = next((k for k in ("x", "longitude", "lon", "Longitude") if k in ten), None)
    ky = next((k for k in ("y", "latitude", "lat", "Latitude") if k in ten), None)
    if kx is None:
        raise KeyError("không có vị trí: " + ",".join(ten[:40]))
    X, Y = g(kx), g(ky)
    if kx not in ("x",):
        X, Y = np.radians(X) * 6.371e6 * np.cos(np.radians(np.nanmedian(Y))), np.radians(Y) * 6.371e6
    s = max(1, int(1.0 / dt)); i = np.arange(0, len(X), s)       # hướng bay từng giây từ vị trí
    h = np.unwrap(np.arctan2(np.gradient(np.nan_to_num(X[i])), np.gradient(np.nan_to_num(Y[i]))))
    toc = np.abs(np.degrees(np.gradient(truot(h, 5))))           # °/s
    thang = np.interp(np.arange(len(X)), i, toc) < 3.0
    return xu_ly(*(np.nan_to_num(y) for y in (e, n, w, tas)), ok, ok & thang, dt), f"bay bằng {ok.sum() * dt / 60:.0f} phút, trong đó thẳng {(ok & thang).sum() * dt / 60:.0f}"


def dai(D):
    """Thang dài tích phân (m) của một thành phần, trung bình các đoạn; Dryden đứng ở 100 m cho 57 m với cùng cách tính (L_w = 100 m)."""
    t = []
    for x in D:
        x = x - x.mean(); n = len(x) // 2
        f = np.fft.rfft(x, 2 * len(x)); c = np.fft.irfft(f * np.conj(f))[:n]; c /= c[0]
        t.append(c[:np.argmax(c < 0) or n].sum() * DT * V)
    return float(np.average(t, weights=[len(x) for x in D]))


def main():
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "netCDF4"], check=True)
    ten = sys.argv[1]
    rec, loc, ham = {"RAAVEN": (5142491, ("RAAVEN",), raaven), "BLUECAT5": (3923056, ("BCT5B",), bct5)}[ten]
    F = tep(rec, loc); K = sorted(F)
    ra(f"{ten}: {len(K)} file; đoạn dài từ {DAI_MIN:.0f} s")
    ra(f"  {'chuyến':22s} phút đoạn  σ_u   σ_v   σ_w  max|w| bước lớn nhất  L_u(m) L_w(m) corr(u,w)  u20 tương đương (kt, từ σ_w/0,1)")
    luu = {}
    with ThreadPoolExecutor(5) as ex:
        for k, b in zip(K, ex.map(lambda k: mo(F[k]), K)):
            nhan = ten + "_" + "_".join(s for s in k.replace(".", "_").split("_") if s.isdigit() and len(s) >= 6)
            try:
                D, ghi = ham(b)
            except Exception as x:
                ra(f"  {k}: lỗi {x!r}"[:300]); continue
            phut = sum(d.shape[1] for d in D) * DT / 60
            if phut < 5:
                ra(f"  {nhan:22s} bỏ: chỉ {phut:.1f} phút dùng được ({ghi})"); continue
            A = np.concatenate(D, axis=1)
            for i, d in enumerate(D):
                luu[f"{nhan}|{i}"] = np.clip(np.round(100 * d), -32000, 32000).astype(np.int16)
            ra(f"  {nhan:22s} {phut:4.0f} {len(D):4d} {A[0].std():5.2f} {A[1].std():5.2f} {A[2].std():5.2f} {abs(A[2]).max():6.1f} {max(np.abs(np.diff(d)).max() for d in D):12.1f}"
               f" {dai([d[0] for d in D]):8.0f} {dai([d[2] for d in D]):6.0f} {np.corrcoef(A[0], A[2])[0, 1]:8.2f} {A[2].std() / 0.1 / 0.5144:8.0f}   ({ghi})")
    np.savez_compressed(os.path.join(OUT, f"gio_thu_vien_{ten}.npz"), **luu)
    open(os.path.join(OUT, f"gio_thu_vien_{ten}.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
