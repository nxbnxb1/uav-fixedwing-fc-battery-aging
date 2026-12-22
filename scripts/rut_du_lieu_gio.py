"""Rút chuỗi gió đo thật từ dữ liệu mở (dữ liệu gốc không lưu vào repo). Bước thăm dò: in cấu trúc file."""
import json, subprocess, sys, urllib.request
subprocess.run([sys.executable, "-m", "pip", "-q", "install", "netCDF4"], check=True)
import netCDF4, numpy as np
UA = {"User-Agent": "Mozilla/5.0 (compatible; du-lieu-nghien-cuu)"}
def mo(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
def tep(rec): return {f["key"]: f["links"]["self"] for f in json.load(mo(f"https://zenodo.org/api/records/{rec}"))["files"]}
for rec, loc, n in ((5142491, "RAAVEN", 1), (3923056, "BCT5", 1)):
    F = tep(rec); K = sorted(k for k in F if loc in k); print(rec, len(F), len(K), K)
    for k in K[:n]:
        open("/tmp/a.nc", "wb").write(mo(F[k]).read()); d = netCDF4.Dataset("/tmp/a.nc"); print("==", k, d.dimensions.keys(), [len(x) for x in d.dimensions.values()])
        for v in d.variables.values():
            a = np.ma.filled(v[:].astype(float), np.nan).ravel() if v.dtype != str else np.array([np.nan]); a = a[(a > -9000)]
            print(f"  {v.name:26s} {str(v.shape):14s} {getattr(v,'units','')!s:16.16s} {str(getattr(v,'long_name',''))[:60]:60s} " + (f"{np.nanmin(a):.4g} {np.nanmedian(a):.4g} {np.nanmax(a):.4g}" if a.size and np.isfinite(a).any() else "-"))
