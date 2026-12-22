import sys,subprocess,urllib.request,os
subprocess.run([sys.executable,"-m","pip","-q","install","pypdf"])
from pypdf import PdfReader
os.makedirs("ket_qua/tam",exist_ok=True)
for u in sys.argv[1:]:
    n=u.rstrip("/").split("/")[-1][:50]
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=60).read(); open("/tmp/a.pdf","wb").write(b)
        r=PdfReader("/tmp/a.pdf"); open(f"ket_qua/tam/{n}.txt","w").write("\n".join(f"=== PAGE {i+1} ===\n"+(p.extract_text() or "") for i,p in enumerate(r.pages))); print(n,len(b),len(r.pages))
    except Exception as e: print(u,repr(e)[:150])
