import os, sys, secrets
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def setup_env():
    p=ROOT/".env"
    if not p.exists():
        p.write_text((ROOT/".env.example").read_text().replace("GENERATE_ON_SETUP",secrets.token_urlsafe(18)),encoding="utf-8")
        print("Yeni .env yaradıldı. Müəllim qeydiyyat kodu:", next(line.split("=",1)[1] for line in p.read_text().splitlines() if line.startswith("TEACHER_INVITE_CODE=")))
    for line in p.read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if line and not line.startswith("#") and "=" in line:
            key,val=line.split("=",1);os.environ.setdefault(key.strip(),val.strip().strip('"').strip("'"))
def serve():
    setup_env()
    if os.name == "nt" and os.getenv("ASR_DEVICE") == "cuda" and os.getenv("SUNBUL_CUBLAS"):
        import ctypes
        cublas = ctypes.WinDLL(os.environ["SUNBUL_CUBLAS"])
    import uvicorn
    # Single process: one durable worker owns the local pipeline.
    uvicorn.run("backend.main:app",host=os.getenv("HOST","127.0.0.1"),port=int(os.getenv("PORT","8000")),workers=1,proxy_headers=True,forwarded_allow_ips=os.getenv("TRUSTED_PROXY_IPS","127.0.0.1"))

if __name__=="__main__":
    serve()
