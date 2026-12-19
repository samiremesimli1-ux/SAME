import os
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DATA=Path(os.getenv("SUNBUL_DATA",str(ROOT/"data"))).resolve()
DATA.mkdir(parents=True,exist_ok=True)
MEDIA=DATA/"media"; MEDIA.mkdir(exist_ok=True)
DB=DATA/"sunbul.db"
MAX_VIDEO=5_000_000_000
MAX_AUDIO=5_000_000_000
MAX_DURATION=5400
CHUNK=8*1024*1024
USER_QUOTA=int(os.getenv("USER_QUOTA_BYTES","15000000000"))
MIN_FREE=int(os.getenv("MIN_FREE_BYTES","1000000000"))
MEDIA_TTL=int(os.getenv("MEDIA_RETENTION_DAYS","1"))
OLLAMA=os.getenv("OLLAMA_URL","http://127.0.0.1:11434").rstrip("/")
TEXT_MODEL=os.getenv("TEXT_MODEL","qwen3:4b")
VISION_MODEL=os.getenv("VISION_MODEL","qwen2.5vl:3b")
ASR_MODEL=os.getenv("ASR_MODEL","large-v3")
DEVICE=os.getenv("ASR_DEVICE","cuda")
COMPUTE=os.getenv("ASR_COMPUTE","int8_float16" if DEVICE=="cuda" else "int8")
TEACHER_CODE=os.getenv("TEACHER_INVITE_CODE","")
SECURE=os.getenv("SECURE_COOKIE","0")=="1"
PUBLIC_ORIGIN=os.getenv("PUBLIC_ORIGIN","").rstrip("/")

SERVER_QUOTA=int(os.getenv("SERVER_QUOTA_BYTES","50000000000"))
