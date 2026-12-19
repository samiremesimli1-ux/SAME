"""Start the local SAME service only when the configured port is free."""
import os
import socket
import sys
from pathlib import Path
from .launch import ROOT, setup_env

def start():
    os.chdir(ROOT)
    setup_env()
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1",int(os.getenv("PORT","8092"))))==0:
            return
    path=ROOT/"data"/"same-service.log"
    path.parent.mkdir(exist_ok=True)
    if path.exists() and path.stat().st_size>5_000_000:
        path.replace(path.with_suffix(".old"))
    with path.open("a",encoding="utf-8",buffering=1) as log:
        sys.stdout=sys.stderr=log
        try:
            from .launch import serve
            serve()
        except Exception:
            import traceback
            traceback.print_exc()
            raise

if __name__=="__main__":
    start()
