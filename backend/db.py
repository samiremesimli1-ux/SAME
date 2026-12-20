import contextlib, sqlite3, json, time, hashlib, secrets, hmac
from .config import DB
def now(): return int(time.time())
def uid(): return secrets.token_hex(16)
def dump(x): return json.dumps(x,ensure_ascii=False,separators=(",",":"))
def load(x, default=None): return json.loads(x) if x else default
@contextlib.contextmanager
def db(write=False):
    c=sqlite3.connect(DB,timeout=30)
    c.row_factory=sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    try:
        if write: c.execute("BEGIN IMMEDIATE")
        yield c
        c.commit()
    except BaseException:
        c.rollback(); raise
    finally: c.close()
def init():
    with db() as c:
        c.execute("PRAGMA journal_mode=WAL")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('teacher','student','reviewer','admin')), salt TEXT NOT NULL, password TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE, expires INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS courses(id TEXT PRIMARY KEY, owner TEXT REFERENCES users(id), name TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS lectures(id TEXT PRIMARY KEY, owner TEXT REFERENCES users(id), course_id TEXT REFERENCES courses(id), title TEXT NOT NULL, subject TEXT NOT NULL, lang TEXT NOT NULL, syllabus TEXT NOT NULL, refs TEXT NOT NULL, metadata TEXT NOT NULL, filename TEXT NOT NULL, kind TEXT NOT NULL, size INTEGER NOT NULL, received INTEGER DEFAULT 0, duration REAL, status TEXT NOT NULL DEFAULT 'uploading', progress INTEGER DEFAULT 0, error TEXT, created INTEGER NOT NULL, updated INTEGER NOT NULL, media_deleted INTEGER DEFAULT 0, shared INTEGER DEFAULT 0, share_hash TEXT, raw TEXT, notes TEXT, evaluation TEXT, visuals TEXT, metrics TEXT);
        CREATE TABLE IF NOT EXISTS note_versions(id TEXT PRIMARY KEY, lecture_id TEXT REFERENCES lectures(id) ON DELETE CASCADE, content TEXT NOT NULL, created INTEGER NOT NULL, author TEXT REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS access(lecture_id TEXT REFERENCES lectures(id) ON DELETE CASCADE, user_id TEXT REFERENCES users(id) ON DELETE CASCADE, PRIMARY KEY(lecture_id,user_id));
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, actor TEXT, action TEXT NOT NULL, target TEXT, stamp INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS attempts(key TEXT PRIMARY KEY, count INTEGER NOT NULL, since INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS commission(lecture_id TEXT REFERENCES lectures(id) ON DELETE CASCADE, user_id TEXT REFERENCES users(id), score INTEGER NOT NULL, comment TEXT NOT NULL, stamp INTEGER NOT NULL, PRIMARY KEY(lecture_id,user_id));
        CREATE INDEX IF NOT EXISTS lectures_owner ON lectures(owner);
        CREATE INDEX IF NOT EXISTS lectures_status ON lectures(status,created);
        """)
        if "phone" not in {row[1] for row in c.execute("PRAGMA table_info(users)")}:
            c.execute("ALTER TABLE users ADD COLUMN phone TEXT NOT NULL DEFAULT ''")
def audit(c,actor,action,target): c.execute("INSERT INTO audit(actor,action,target,stamp) VALUES(?,?,?,?)",(actor,action,target,now()))
def digest(token): return hashlib.sha256(token.encode()).hexdigest()
def password_hash(password,salt): return hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=2**14,r=8,p=1).hex()
def create_user(c,email,name,role,password):
    salt=secrets.token_hex(16); ident=uid()
    c.execute("INSERT INTO users(id,email,name,role,salt,password,created) VALUES(?,?,?,?,?,?,?)",(ident,email.lower(),name,role,salt,password_hash(password,salt),now()))
    return ident
def match_password(user,password): return hmac.compare_digest(user["password"],password_hash(password,user["salt"]))
