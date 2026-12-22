"""Rút số liệu lão hoá pin LCO/graphite dạng túi từ hai bộ dữ liệu mở (không lưu dữ liệu gốc vào repo).

calce : CALCE Battery Accelerated Cycle Life Testing Data, 192 cell 3,36 Ah, 3,0–4,4 V, 24 điều kiện.
        https://calce.umd.edu/battery-accelerated-cycle-life-testing-data (trích dẫn: Diao, Saxena, Pecht 2019, JPS 435:226830)
polito: Politecnico di Torino, pack LiPo LCO/graphite 22 Ah, 1C xả, C/2 sạc, 1125 chu kỳ, doi:10.5281/zenodo.14914172 (CC BY 4.0)
Chạy: python scripts/rut_du_lieu_pin.py calce|polito  → ket_qua/du_lieu_pin_*.csv
"""
import csv, io, os, re, subprocess, sys, urllib.request, zipfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np
OUT = os.path.join(os.path.dirname(__file__), "..", "ket_qua")
UA = {"User-Agent": "Mozilla/5.0 (compatible; du-lieu-nghien-cuu)"}
GOC = "https://web.calce.umd.edu/batteries/data/accelerated/"


def tai(u, f):
    with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=300) as r, open(f, "wb") as o:
        while (b := r.read(1 << 22)):
            o.write(b)


def doc(a):
    """Trả [(cell, chu kỳ, dung lượng xả Ah, điện áp xả trung bình V, sheet)] của một file xlsx."""
    f, ten = a
    from python_calamine import CalamineWorkbook
    kq = []
    try:
        wb = CalamineWorkbook.from_filelike(io.BytesIO(zipfile.ZipFile(f).read(ten)))
        info = [r for r in wb.get_sheet_by_name("Global_Info").to_python()]
        i0 = next(i for i, r in enumerate(info) if "Sample No" in [str(x).strip() for x in r])
        h = [str(x).strip() for x in info[i0]]
        cs, cc = h.index("Sample No"), h.index("Channel")
        m = re.search(r"/(\d+) ?[Cc]apacity/", ten)
        n = int(m[1]) if m else 0
        for r in info[i0 + 1:]:
            if not str(r[cs]).strip():
                continue
            cell = int(re.findall(r"\d+", str(r[cs]))[-1])
            ch = int(float(r[cc]))
            sh = [s for s in wb.sheet_names if s.startswith(f"Statistics_{ch}") and re.fullmatch(rf"Statistics_{ch}(_\d+)?", s)]
            q = []
            for s in sh:
                d = wb.get_sheet_by_name(s).to_python()
                hh = [str(x).strip() for x in d[0]]
                iq, ie = hh.index("Discharge_Capacity(Ah)"), hh.index("Discharge_Energy(Wh)")
                q += [(float(x[iq]), float(x[ie])) for x in d[1:] if x[iq] not in ("", None) and float(x[iq]) > 0.3]
            if q:
                Q, E = q[-1]                       # chu kỳ đo sau cùng (sau khi đã sạc bằng quy trình chuẩn)
                kq.append((cell, n, Q, E / Q, len(q)))
    except Exception as e:
        return [("LOI", ten, repr(e)[:150])]
    return kq


def calce():
    subprocess.run([sys.executable, "-m", "pip", "-q", "install", "python-calamine"], check=True)
    viec = []
    for t in ("Initial_Characterization_Data", "Peoriodical_Characterization_Data"):
        tai(GOC + t + ".zip", f"/tmp/{t}.zip")
        L = [i.filename for i in zipfile.ZipFile(f"/tmp/{t}.zip").infolist() if i.filename.lower().endswith("xlsx")]
        print(t, len(L), L[:3])
        viec += [(f"/tmp/{t}.zip", x) for x in L]
    with ProcessPoolExecutor() as ex:
        kq = [r for k in ex.map(doc, viec) for r in k]
    for r in [r for r in kq if r[0] == "LOI"][:15]:
        print(r)
    kq = sorted(r for r in kq if r[0] != "LOI")
    with open(os.path.join(OUT, "du_lieu_pin_calce.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "dieu_kien", "T_C", "C_xa", "C_cat_sac", "chu_ky", "Q_Ah", "V_xa_tb"])
        for c, n, Q, V, _ in kq:
            dk = (c - 1) // 8 + 1
            w.writerow([c, dk, (10, 25, 45, 60)[(dk - 1) // 6], (0.7, 1, 2)[((dk - 1) % 6) // 2],
                        (0.2, 0.025)[(dk - 1) % 2], n, f"{Q:.4f}", f"{V:.4f}"])
    print("số dòng", len(kq), "số cell", len({r[0] for r in kq}), "chu kỳ", sorted({r[1] for r in kq}))
    for dk in range(1, 25):
        s = {}
        for c, n, Q, V, _ in kq:
            if (c - 1) // 8 + 1 == dk:
                s.setdefault(n, []).append(Q)
        print(dk, " ".join(f"{n}:{np.median(v):.3f}({len(v)})" for n, v in sorted(s.items())))


def polito():
    import scipy.io as sio
    for t in ("HPPC", "Cycling"):
        tai(f"https://zenodo.org/api/records/14914172/files/Aging_Dataset_{t}.mat/content", f"/tmp/{t}.mat")
    D = sio.loadmat("/tmp/Cycling.mat")["D"]
    print("cột 5–7:", [[getattr(D[i, j], "shape", None) for j in range(D.shape[1])] for i in range(D.shape[0])])
    for i in range(D.shape[0]):
        for j in range(4, D.shape[1]):
            print(i, j, np.array(D[i, j]).ravel()[:60])
    rows = []
    for i in (0, 1):
        for k in range(D[i, 0].shape[0]):
            for q in range(D[i, 0].shape[1]):
                x = D[i, 0][k, q]
                if x.dtype.names is None:
                    continue
                g = lambda n: np.asarray(x[n][0, 0], float).ravel()
                I, V, t, T = g("I_EL"), g("V_batt"), g("Time"), g("T_batt")
                m = I > (5 if i == 0 else 0.8)
                dt = np.diff(t, append=t[-1])
                Q = np.sum(I[m] * dt[m]) / 3600
                rows.append([("1C", "C/20")[i], k, q, f"{Q:.3f}", f"{np.sum(I[m]*V[m]*dt[m])/3600/max(Q,1e-9):.4f}",
                             f"{V.max():.3f}", f"{V[m].min() if m.any() else np.nan:.3f}", f"{T.mean():.1f}", f"{T.max():.1f}", f"{I[m].mean() if m.any() else 0:.2f}"])
    with open(os.path.join(OUT, "du_lieu_pin_polito_dung_luong.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["toc_do", "rpt", "lan", "Q_Ah", "V_tb", "V_max", "V_min", "T_tb", "T_max", "I_tb"]); w.writerows(rows)
    for r in rows:
        if r[2] == 1 or r[0] == "C/20":
            print(*r)
    H = sio.loadmat("/tmp/HPPC.mat"); print([k for k in H if k[0] != "_"]); H = H["D_HPPC"]
    rr = []
    for a in range(H.shape[0]):
        for s in range(H.shape[1]):
            x = H[a, s]
            if x.dtype.names is None:
                continue
            g = lambda n: np.asarray(x[n][0, 0], float).ravel()
            I, V, t = g("I_EL"), g("V_batt"), g("Time")
            k = np.flatnonzero((I[1:] > 5) & (I[:-1] <= 5))
            if not len(k):
                continue
            k = k[0]; V0 = V[max(k - 5, 0):k + 1].mean(); t0 = t[k]
            def R(d):
                j = np.searchsorted(t, t0 + d)
                return (V0 - V[j:j + 3].mean()) / I[j:j + 3].mean() * 1e3 if j < len(t) - 3 and I[j] > 5 else np.nan
            e = np.flatnonzero((I[k + 1:] < 5)); dur = t[k + 1 + e[0]] - t0 if len(e) else np.nan
            rr.append([a, s, f"{V0:.4f}", f"{I[k+5:k+10].mean():.1f}", f"{dur:.1f}", f"{R(0.1):.3f}", f"{R(1):.3f}", f"{R(9):.3f}"])
    with open(os.path.join(OUT, "du_lieu_pin_polito_dien_tro.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["rpt_B", "muc_soc", "V0", "I_A", "keo_dai_s", "R_0_1s_mOhm", "R_1s_mOhm", "R_9s_mOhm"]); w.writerows(rr)
    for r in rr:
        if r[1] in (1, 4, 7): print(*r)


{"calce": calce, "polito": polito}[sys.argv[1]]()
