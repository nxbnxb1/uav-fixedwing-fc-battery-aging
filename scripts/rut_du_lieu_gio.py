"""Rút chuỗi gió đo thật bằng UAV cánh bằng từ hai bộ dữ liệu mở (dữ liệu gốc không lưu vào repo).

RAAVEN : de Boer et al. (2021), doi:10.5281/zenodo.5142491 (CC BY 4.0); mô tả ở Cleary et al. (2022), ESSD 14:2129. 12 chuyến, 50–500 m, 10 Hz.
BLUECAT5: Bailey et al. (2020), doi:10.5281/zenodo.3701845 (CC BY 4.0); mô tả ở ESSD 12:1759. 45 chuyến nặng 5,3 GB nên chỉ
          lấy 10 chuyến: máy BCT5D ngày 15/7/2018 (leo xoắn tới 900 m) và BCT5B ngày 16/7/2018 (bay ngang dưới 120 m); 200 Hz (đáp ứng thật 100 Hz).
Cách xử lý: chỉ lấy đoạn bay (cao trên 45 m so với mặt đất, cờ chất lượng gió tốt); chiếu gió ngang lên hướng gió trung bình của đoạn;
bỏ trung bình trượt 300 s (tách gió nền, đổi độ cao và sai lệch hệ thống của đầu đo ra khỏi phần rối); đổi thời gian thành quãng đường qua không khí
(giả thiết rối đông cứng của Taylor) rồi lấy mẫu lại ở 21 m/s, 10 Hz.
Chạy: python scripts/rut_du_lieu_gio.py RAAVEN|BLUECAT5 → ket_qua/gio_<tên>.npz (u, w theo cm/s, int16) và .txt
"""
import json, os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
subprocess.run([sys.executable, "-m", "pip", "-q", "install", "netCDF4"], check=True)
import netCDF4  # noqa: E402
import numpy as np  # noqa: E402
OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
UA = {"User-Agent": "Mozilla/5.0 (compatible; du-lieu-nghien-cuu)"}
V, DT, WIN = 21.0, 0.1, 300.0


def mo(u):
    for i in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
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


def xu_ly(e, n, w, tas, ok, dt):
    U, W = [], []
    for a, b in doan(ok, int(60 / dt)):
        me, mn = e[a:b].mean(), n[a:b].mean(); s = np.hypot(me, mn)
        u = (e[a:b] * me + n[a:b] * mn) / max(s, 1e-6)
        x = np.cumsum(tas[a:b]) * dt; g = np.arange(x[0], x[-1], V * DT)
        k = max(1, int(DT / dt)); loc = lambda y: np.interp(g, x[::k], np.add.reduceat(y, np.arange(0, len(y), k)) / np.diff(np.append(np.arange(0, len(y), k), len(y)))[:len(x[::k])])
        for y, L in ((u, U), (w[a:b], W)):
            z = loc(y); L.append(z - truot(z, int(WIN / DT)))
    return (np.concatenate(U), np.concatenate(W)) if U else (np.array([]), np.array([]))


def raaven(b):
    d = netCDF4.Dataset("x", memory=b); g = lambda k: np.ma.filled(d[k][:].astype(float), np.nan)
    e, n, w, tas = g("eastward_wind"), g("northward_wind"), g("vertical_wind"), g("TAS")
    fs = g("Flight_State")
    ok = (g("wind_flag") == 0) & (fs // 100 == 1) & ((fs % 100) // 10 == 1) & (g("alt") - 180 > 45) & np.isfinite(e + n + w + tas)   # mặt hồ Michigan khoảng 177 m
    return xu_ly(np.nan_to_num(e), np.nan_to_num(n), np.nan_to_num(w), np.nan_to_num(tas), ok, 0.1)


def bct5(b):
    d = netCDF4.Dataset("x", memory=b); g = lambda k: np.ma.filled(d[k][:].astype(float), np.nan)
    e, n, w, tas = g("u"), g("v"), g("w"), g("airspeed"); dt = float(np.median(np.diff(g("elapsed_time"))))
    ok = (g("z") > 45) & (np.abs(e) < 40) & (np.abs(n) < 40) & (np.abs(w) < 20) & (tas > 10) & (tas < 60)
    m = int(30 / dt)
    for a, c in doan(ok, 1):                      # bỏ 30 s đầu và cuối: tác giả cảnh báo sai khi vào/ra đường bay
        ok[a:a + m] = False; ok[max(a, c - m):c] = False
    return xu_ly(np.nan_to_num(e), np.nan_to_num(n), np.nan_to_num(w), np.nan_to_num(tas), ok, dt)


def dai(x):
    x = x - x.mean(); n = min(len(x) // 2, 3000); f = np.fft.rfft(x, 2 * len(x)); c = np.fft.irfft(f * np.conj(f))[:n]; c /= c[0]
    i = np.argmax(c < 0) or n
    return c[:i].sum() * DT * V


L, luu = [], {}
def ra(s): print(s, flush=True); L.append(s)
for ten, rec, loc, ham in (("RAAVEN", 5142491, ("RAAVEN",), raaven), ("BLUECAT5", 3923056, ("BCT5D.b1.20180715", "BCT5B.b1.20180716"), bct5)):
    if ten != sys.argv[1]:
        continue
    F = tep(rec, loc); K = sorted(F); kq = {}
    with ThreadPoolExecutor(6) as ex:
        for k, b in zip(K, ex.map(lambda k: mo(F[k]), K)):
            try: u, w = ham(b)
            except Exception as x: ra(f"  {k}: lỗi {x!r}"[:120]); continue
            if len(u) > 5 * 60 / DT: kq[k] = (u, w)
    ra(f"{ten}: {len(kq)}/{len(K)} chuyến có trên 5 phút gió dùng được")
    ra(f"  {'chuyến':44s} phút  σ_u   σ_w  max|u| max|w|  L_u(m) L_w(m)  u20 tương đương (kt, từ σ_w/0,1)")
    for k, (u, w) in kq.items():
        ra(f"  {k[-44:]:44s} {len(u) * DT / 60:4.0f} {u.std():5.2f} {w.std():5.2f} {abs(u).max():6.1f} {abs(w).max():6.1f} {dai(u):7.0f} {dai(w):6.0f} {w.std() / 0.1 / 0.5144:7.0f}")
    ngay = {}
    for k in kq: ngay.setdefault([s for s in k.replace(".", "_").split("_") if s.startswith("20")][0], []).append(k)
    st = {}
    for ng, ks in ngay.items():
        u, w = (np.concatenate([kq[k][i] for k in ks]) for i in (0, 1)); st[ng] = (w.std(), u, w)
    for nhan, ng in (("vua", sorted(st, key=lambda q: st[q][0])[(len(st) - 1) // 2]), ("manh", max(st, key=lambda q: st[q][0]))):
        s, u, w = st[ng]; m = int(3.2 * 3600 / DT); u, w = np.resize(u, m), np.resize(w, m)     # lặp lại nếu ngắn hơn 3,2 h
        luu[f"{ten}_{nhan}_u"], luu[f"{ten}_{nhan}_w"] = (np.clip(np.round(100 * x), -32000, 32000).astype(np.int16) for x in (u, w))
        ra(f"  → chuỗi '{nhan}': ngày {ng}, {len(st[ng][1]) * DT / 3600:.1f} h đo, σ_u {st[ng][1].std():.2f}, σ_w {s:.2f} m/s")
np.savez_compressed(os.path.join(OUT, f"gio_{sys.argv[1]}.npz"), **luu)
open(os.path.join(OUT, f"gio_{sys.argv[1]}.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
