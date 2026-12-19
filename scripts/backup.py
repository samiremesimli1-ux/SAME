"""Stop the service before taking a complete consistent DB/media snapshot."""
import sqlite3,os,shutil,sys
from pathlib import Path
from datetime import datetime
root=Path(os.getenv("SUNBUL_DATA",Path(__file__).resolve().parents[1]/"data"))
destination=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/"backups")/datetime.now().strftime("%Y%m%d-%H%M%S")
destination.mkdir(parents=True)
with sqlite3.connect(root/"sunbul.db") as source,sqlite3.connect(destination/"sunbul.db") as target:source.backup(target)
if (root/"media").exists():shutil.copytree(root/"media",destination/"media")
print(destination)
