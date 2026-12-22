"""Xem cấu trúc bộ dữ liệu lão hoá pin mở (bước thăm dò). Tham số: calce | polito"""
import io, sys, urllib.request, zipfile, collections
import numpy as np, scipy.io as sio
UA = {"User-Agent": "Mozilla/5.0 (compatible; du-lieu-nghien-cuu)"}
def tai(u, f):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300) as r, open(f, "wb") as o:
        while (b := r.read(1 << 22)): o.write(b)
def mo(x, d=0, ten="", maxd=6):
    p = "  " * d
    if isinstance(x, np.ndarray) and x.dtype.names:
        print(p, ten, "struct", x.shape, x.dtype.names)
        if x.size and d < maxd:
            for n in x.dtype.names: mo(x.flat[0][n], d + 1, n, maxd)
    elif isinstance(x, np.ndarray) and x.dtype == object:
        print(p, ten, "cell", x.shape)
        for i, y in enumerate(x.flat[:8 if d < 2 else 1]):
            if d < maxd: mo(y, d + 1, f"[{i}]", maxd)
    elif isinstance(x, np.ndarray): print(p, ten, x.shape, x.dtype, np.array2string(x.ravel()[:60 if x.size < 80 else 4], max_line_width=200))
if sys.argv[1] == "calce":
    tai("https://web.calce.umd.edu/batteries/data/accelerated/Peoriodical_Characterization_Data.zip", "/tmp/a.zip")
    z = zipfile.ZipFile("/tmp/a.zip"); L = z.infolist(); print(len(L))
    print(collections.Counter(i.filename.rsplit(".", 1)[-1] for i in L))
    for i in L[:25] + L[-10:]: print(i.filename, i.file_size)
    F = [i for i in L if not i.is_dir() and i.file_size > 0]
    for i in (F[0], F[len(F) // 2]):
        b = z.read(i)
        if i.filename.lower().endswith(("csv", "txt")): print(b[:3000].decode("latin1"))
        elif i.filename.lower().endswith(("xls", "xlsx")):
            import subprocess; subprocess.run([sys.executable, "-m", "pip", "-q", "install", "pandas", "openpyxl", "xlrd"])
            import pandas as pd
            for n, df in pd.read_excel(io.BytesIO(b), sheet_name=None).items(): print(i.filename, n, df.shape); print(df.head(6).to_string()); print(df.tail(3).to_string())
        elif i.filename.lower().endswith("mat"):
            for k, v in sio.loadmat(io.BytesIO(b)).items():
                if k[0] != "_": mo(v, 0, k)
else:
    for f in ("HPPC", "Cycling"):
        tai(f"https://zenodo.org/api/records/14914172/files/Aging_Dataset_{f}.mat/content", f"/tmp/{f}.mat")
        try:
            for k, v in sio.loadmat(f"/tmp/{f}.mat").items():
                if k[0] != "_": mo(v, 0, f + ":" + k)
        except Exception as e: print("loi", f, repr(e))
