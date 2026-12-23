"""Rút số đo điện áp pin theo dòng và nhiệt độ từ hai bộ dữ liệu mở, để thay đường OCV và kiểm mô hình điện trở (mo_hinh §5.2, §5.3).

calce    : cell LCO/graphite dạng túi 3,36 Ah, 4,4 V, xả 0,7C / 1C / 2C ở 10, 25, 45, 60 °C (chu kỳ 2–3, cell còn mới).
           https://calce.umd.edu/battery-accelerated-cycle-life-testing-data ([Di18])
lihv     : cell Melasta SLPBA842124HV 6,5 Ah, LCO/graphite dạng túi, 4,35 V, xả 0,1C tới 9C. doi:10.5281/zenodo.15553919 ([Me25], CC BY 4.0)
Chỉ lưu bảng rút gọn vào ket_qua/dien_ap_pin_*.csv, không lưu dữ liệu gốc.
Chạy: python scripts/rut_dien_ap_pin.py calce|lihv
"""
import csv, io, os, re, subprocess, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from rut_du_lieu_pin import GOC, OUT, tai  # noqa: E402
LUOI = np.round(np.arange(0.0, 1.0001, 0.02), 2)            # lưới SOC


def doc_calce(a):
    """Mỗi cell: (điều kiện, cell, V nghỉ sau sạc, Q xả, [V xả tại 120, 240 s], V xả theo lưới SOC, V sạc 1C theo lưới SOC)."""
    from python_calamine import CalamineWorkbook
    f, ten = a
    kq = []
    dk = int(re.search(r"DU[ -]*(\d+)\.xlsx", ten)[1])
    wb = CalamineWorkbook.from_filelike(io.BytesIO(zipfile.ZipFile(f).read(ten)))
    info = wb.get_sheet_by_name("Global_Info").to_python()
    i0 = next(i for i, r in enumerate(info) if any(str(x).strip().startswith("Sample No") for x in r))
    h = [str(x).strip().rstrip(".") for x in info[i0]]
    for r in info[i0 + 1:]:
        if not str(r[h.index("Sample No")]).strip():
            continue
        cell, ch = str(r[h.index("Sample No")]), int(float(r[h.index("Channel")]))
        try:
            d = [x for s in wb.sheet_names if re.match(rf"Channel_{ch}(_|$)", s) for x in wb.get_sheet_by_name(s).to_python()[1:]]
            k = [str(x).strip() for x in wb.get_sheet_by_name(next(s for s in wb.sheet_names if re.match(rf"Channel_{ch}(_|$)", s))).to_python()[0]]
            c = [k.index(n) for n in ("Test_Time(s)", "Step_Time(s)", "Voltage(V)", "Current(A)")]
            m = np.array([[float(x[j]) for j in c] for x in d if x[c[3]] not in ("", None)])
            I = m[:, 3]
            dau = [i for i in range(1, len(m)) if I[i] < -0.5 and I[i - 1] > -0.05]
            for n, i in enumerate(dau[1:4]):                       # chu kỳ 2–4
                e = i
                while e < len(m) and I[e] < -0.5:
                    e += 1
                t, V, Ix = m[i:e, 1], m[i:e, 2], -I[i:e].mean()
                q = Ix * t / 3600
                s = 1 - q / q[-1]                                  # SOC theo dung lượng của chính lần xả này
                Vx = np.interp(LUOI, s[::-1], V[::-1], left=np.nan, right=np.nan)
                kq.append([dk, cell, n + 2, m[i - 1, 2], Ix, q[-1], np.interp(120, t, V), np.interp(240, t, V), *Vx])
        except Exception as ex:
            kq.append(["LOI", cell, repr(ex)[:120]])
    return kq


def calce():
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "python-calamine"], check=True)
    f = "/tmp/cc.zip"
    tai(GOC + "Continuous_Cycling_Data.zip", f)
    L = [x for x in zipfile.ZipFile(f).namelist() if "001~050" in x and x.endswith("xlsx")]
    print(len(L), "file")
    with ProcessPoolExecutor() as ex:
        kq = [r for k in ex.map(doc_calce, [(f, x) for x in L]) for r in k]
    print([r for r in kq if r[0] == "LOI"][:8])
    kq = [r for r in kq if r[0] != "LOI"]
    with open(os.path.join(OUT, "dien_ap_pin_calce.csv"), "w", newline="") as g:
        w = csv.writer(g)
        w.writerow(["T_C", "C_xa", "C_cat_sac", "so_lan_xa", "V_nghi", "I_A", "Q_Ah", "V_120s", "V_240s"] + [f"V_soc_{s:.2f}" for s in LUOI])
        for dk in range(1, 25):
            a = np.array([r[3:] for r in kq if r[0] == dk], float)
            if len(a):
                T, C, cat = (10, 25, 45, 60)[(dk - 1) // 6], (0.7, 1, 2)[((dk - 1) % 6) // 2], (0.2, 0.025)[(dk - 1) % 2]
                md = np.nanmedian(a, 0)
                w.writerow([T, C, cat, len(a)] + [f"{x:.4f}" for x in md])
                print(dk, T, C, cat, len(a), " ".join(f"{x:.3f}" for x in md[:6]), "| sai khác giữa các cell (V_120s):", f"{np.nanstd(a[:, 4]):.4f}")


def lihv():
    """Melasta SLPBA842124HV 6,5 Ah, LCO/graphite dạng túi, điện áp cao 4,35 V, xả ở năm mức dòng tới khoảng 10C; doi:10.5281/zenodo.15553919 (CC BY 4.0)."""
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "pyarrow", "pandas"], check=True)
    import pandas as pd
    f = "/tmp/lihv.parquet"
    tai("https://zenodo.org/api/records/15553919/files/sintef__melasta-slpba842124hv-2024-10-23-15077312__rate-testing.bdf.parquet/content", f)
    d = pd.read_parquet(f)
    print(d.shape, list(d.columns)); print(d.head(3).to_string())
    tim = lambda *n: next(c for c in d.columns if any(x in c.lower() for x in n))
    t, V, I = (d[tim(*k)].to_numpy(float) for k in (("test time", "test_time", "time"), ("voltage",), ("current",)))
    if "millisecond" in tim("test time", "test_time", "time"):
        t = t / 1000.0
    nhiet = [c for c in d.columns if "temperature" in c.lower()]
    T = d[nhiet].mean(axis=1).to_numpy(float) if nhiet else np.full(len(t), np.nan)
    if np.median(I[np.abs(I) > 0.05]) > 0 and V[np.argmax(np.abs(I))] < 4.0:
        I = -I if I[np.argmax(np.abs(I))] > 0 else I                 # quy ước: xả âm
    xa = I < -0.05
    i = np.flatnonzero(np.diff(np.concatenate([[0], xa.astype(int), [0]])))
    rows = []
    for a, b in zip(i[::2], i[1::2]):
        if t[b - 1] - t[a] < 60:
            continue
        x, v, c = t[a:b] - t[a], V[a:b], -I[a:b]
        Ah = np.concatenate([[0], np.cumsum(0.5 * (c[1:] + c[:-1]) * np.diff(x) / 3600)])
        q = lambda s: float(np.interp(s, x, v)) if s < x[-1] else np.nan
        print(f"xả {np.median(c):.2f} A, {x[-1]:.0f} s, {Ah[-1]:.3f} Ah, V trước {V[max(a - 1, 0)]:.4f}, sau 1/5/10/30/60/120 s " + " ".join(f"{q(s):.4f}" for s in (1, 5, 10, 30, 60, 120)) + f", T {T[a]:.1f} → {T[b - 1]:.1f}")
        g = np.arange(0, 1.0001, 0.02) * 7.2
        rows.append([f"{np.median(c):.3f}", f"{Ah[-1]:.4f}", f"{V[max(a - 1, 0)]:.4f}", f"{T[a]:.1f}", f"{T[b - 1]:.1f}"] + [f"{q(s):.4f}" for s in (1, 5, 10, 30, 60, 120)] + [f"{np.interp(y, Ah, v):.4f}" if y <= Ah[-1] else "" for y in g])
    with open(os.path.join(OUT, "dien_ap_pin_lihv.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["I_A", "Q_Ah", "V_truoc", "T_dau", "T_cuoi", "V_1s", "V_5s", "V_10s", "V_30s", "V_60s", "V_120s"] + [f"V_Ah_{y:.2f}" for y in np.arange(0, 1.0001, 0.02) * 7.2])
        w.writerows(rows)


if __name__ == "__main__":
    {"calce": calce, "lihv": lihv}[sys.argv[1]]()
