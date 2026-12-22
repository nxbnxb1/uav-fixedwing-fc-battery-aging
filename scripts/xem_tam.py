import io,sys,urllib.request,urllib.parse,zipfile,subprocess
from concurrent.futures import ThreadPoolExecutor
subprocess.run([sys.executable,"-m","pip","-q","install","python-calamine"])
from python_calamine import CalamineWorkbook
B="https://web.calce.umd.edu/batteries/data/"
F=["accelerated/Initial_Characterization_Data.zip","pl/SOC_0-60_HalfC.zip","pl/SOC_40-60_HalfC.zip","pl/SOC_40-60_2C.zip","pl/SOC_0-100_HalfC.zip","pl/SOC_0-100_2C.zip","pl/SOC_20-80_2C.zip","pl/SOC_40-100_HalfC.zip","pl/SOC_20-80_HalfC.zip","pln/PLN_Number_SOC_Temp_StoragePeriod.zip","pln/Capacity Characterization_Initialization.zip","pln/Impedance Characterization_Initialization.zip","pln/Capacity_-40C.zip","pln/Capacity_-5C.zip","pln/Capacity_25C.zip","pl/Capacity_25C.zip","pln/Capacity_50C.zip","pln/Impedance_25C.zip","pln/Impedance_50C.zip"]
def g(f):
    try: return f,urllib.request.urlopen(urllib.request.Request(B+urllib.parse.quote(f),headers={"User-Agent":"Mozilla/5.0"}),timeout=200).read()
    except Exception as e: return f,e
for f,b in ThreadPoolExecutor(6).map(g,F):
    if not isinstance(b,bytes): print("##",f,b); continue
    z=zipfile.ZipFile(io.BytesIO(b)); L=[i for i in z.infolist() if not i.is_dir()]; print("##",f,len(b)//10**6,"MB",len(L)); 
    for i in L[:4]+L[-3:]: print("   ",i.filename,i.file_size)
    ks=set()
    for i in L:
        e=i.filename.rsplit(".",1)[-1].lower()
        if e in ks or (len(ks)>1): continue
        ks.add(e); c=z.read(i)
        if e in("txt","csv","mpt"): print(i.filename,c[:900].decode("latin1"))
        elif e in("xls","xlsx"):
            try:
                w=CalamineWorkbook.from_filelike(io.BytesIO(c)); print(i.filename,w.sheet_names[:8])
                for s in w.sheet_names[:3 if len(w.sheet_names)<9 else 4]:
                    d=w.get_sheet_by_name(s).to_python(); print("  [",s,len(d)); [print("     ",str(r[:16])[:330]) for r in (d[:9 if len(d)>40 else 14])]
            except Exception as x: print("loi",x)
