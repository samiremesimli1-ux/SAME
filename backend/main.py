import asyncio, hashlib, hmac, ipaddress, os, re, secrets, shutil, sqlite3, threading, time
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlsplit
from fastapi import FastAPI, Request, Response, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import config as cfg
from . import transcript
from .db import db, init, uid, now, dump, load, digest, audit, create_user, match_password
from .rubric import CRITERIA, GROUPS, VERSION, BY_ID, summary, level
from .pipeline import worker, probe, delete_original, storage_worker
from .exports import export_notes, pdf_text

ACTIVE=("queued","preparing","transcribing","visualizing","organizing","evaluating")
@asynccontextmanager
async def lifespan(app):
    init()
    transcript.initialize()
    with db(True) as c:
        if "saved" not in {x["name"] for x in c.execute("PRAGMA table_info(access)")}:
            c.execute("ALTER TABLE access ADD COLUMN saved INTEGER DEFAULT 1")
        c.execute("CREATE TABLE IF NOT EXISTS syllabus_jobs(lecture_id TEXT PRIMARY KEY REFERENCES lectures(id) ON DELETE CASCADE,state TEXT NOT NULL)")
    with db(True) as c:
        fields={r["name"] for r in c.execute("PRAGMA table_info(courses)")}
        for col in ("group_name","syllabus","document"):
            if col not in fields:c.execute(f"ALTER TABLE courses ADD COLUMN {col} TEXT NOT NULL DEFAULT ''")
        if "group_name" not in fields:
            for r in c.execute("SELECT DISTINCT owner,subject FROM lectures WHERE course_id IS NULL AND status='ready' AND subject<>''").fetchall():
                ids=c.execute("SELECT id FROM courses WHERE owner=? AND name=?",(r["owner"],r["subject"])).fetchall()
                if len(ids)>1:continue
                cid=ids[0][0] if ids else uid()
                if not ids:c.execute("INSERT INTO courses(id,owner,name,created) VALUES(?,?,?,?)",(cid,r["owner"],r["subject"],now()))
                c.execute("UPDATE lectures SET course_id=? WHERE course_id IS NULL AND owner=? AND subject=?",(cid,r["owner"],r["subject"]))
        cols={r["name"] for r in c.execute("PRAGMA table_info(lectures)")}
        if "expires_at" not in cols:c.execute("ALTER TABLE lectures ADD COLUMN expires_at INTEGER")
        if "corrected" not in cols:c.execute("ALTER TABLE lectures ADD COLUMN corrected TEXT")
        c.execute("CREATE TABLE IF NOT EXISTS review_access(lecture_id TEXT REFERENCES lectures(id) ON DELETE CASCADE,user_id TEXT REFERENCES users(id) ON DELETE CASCADE,PRIMARY KEY(lecture_id,user_id))")
        c.execute("UPDATE lectures SET status='queued',progress=0 WHERE status IN ('preparing','transcribing','visualizing','organizing','evaluating')")
    stop=threading.Event()
    thread=None
    if os.getenv("SUNBUL_DISABLE_WORKER","0")!="1":
        thread=threading.Thread(target=worker,args=(stop,),daemon=True);thread.start()
        threading.Thread(target=syllabus_worker,args=(stop,),daemon=True).start()
        threading.Thread(target=storage_worker,args=(stop,),daemon=True).start()
        threading.Thread(target=transcript.worker,args=(stop,),daemon=True).start()
    yield
    stop.set()
app=FastAPI(title="SAME API",version="1.0.0",lifespan=lifespan,docs_url="/api/docs" if os.getenv("ENABLE_DOCS")=="1" else None,redoc_url=None,openapi_url="/api/openapi.json" if os.getenv("ENABLE_DOCS")=="1" else None)
@app.middleware("http")
async def security(request,call_next):
    if request.method not in ("GET","HEAD","OPTIONS"):
        try: length=int(request.headers.get("content-length","0"))
        except ValueError:return JSONResponse({"detail":"Content-Length yanlışdır."},400)
        if length>11_000_000:return JSONResponse({"detail":"Sorğu çox böyükdür."},413)
        origin=request.headers.get("origin")
        # Reject cross-origin browser writes. Clients without Origin must use an explicit same-origin custom header.
        expected=cfg.PUBLIC_ORIGIN or f"{request.url.scheme}://{request.headers.get('host','')}"
        if (origin and origin!=expected) or request.headers.get("sec-fetch-site")=="cross-site" or request.headers.get("x-sunbul-request")!="1":
            return JSONResponse({"detail":"Sorğu mənşəyi qəbul edilmir."},403)
    resp=await call_next(request)
    resp.headers["X-Content-Type-Options"]="nosniff"
    resp.headers["X-Frame-Options"]="DENY"
    resp.headers["Referrer-Policy"]="no-referrer"
    resp.headers["Permissions-Policy"]="camera=(), microphone=(), geolocation=()"
    resp.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
    if request.url.path.startswith("/api/"): resp.headers["Cache-Control"]="no-store"
    if cfg.SECURE: resp.headers["Strict-Transport-Security"]="max-age=31536000"
    return resp

def error(code,detail): raise HTTPException(code,detail)
def user(request:Request):
    token=request.cookies.get("sunbul_session","")
    with db() as c:
        u=c.execute("SELECT u.id,u.email,u.name,u.role,u.created,u.phone FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token=? AND s.expires>?",(digest(token),now())).fetchone()
    if not u: error(401,"Giriş tələb olunur.")
    return dict(u)
def teacher(u=Depends(user)):
    if u["role"]!="teacher": error(403,"Müəllim hesabı tələb olunur.")
    return u
def session(response,ident):
    token=secrets.token_urlsafe(48)
    with db(True) as c: c.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token),ident,now()+86400*7))
    response.set_cookie("sunbul_session",token,max_age=86400*7,httponly=True,secure=cfg.SECURE,samesite="strict",path="/")
def limit(key,max_count=10,period=900):
    with db(True) as c:
        r=c.execute("SELECT * FROM attempts WHERE key=?",(key,)).fetchone()
        count=1 if not r or r["since"]<now()-period else r["count"]+1
        if count>max_count: error(429,"Çox sorğu. Bir qədər sonra yenidən cəhd edin.")
        c.execute("INSERT OR REPLACE INTO attempts VALUES(?,?,?)",(key,count,now() if count==1 else r["since"]))
class Register(BaseModel):
    name:str=Field(min_length=2,max_length=120)
    email:str=Field(min_length=5,max_length=254)
    password:str=Field(min_length=10,max_length=128)
    role:str
    invite:str=Field(default="",max_length=256)
class Login(BaseModel):
    email:str=Field(max_length=254)
    password:str=Field(max_length=128)
@app.post("/api/register")
def register(body:Register,request:Request,response:Response):
    limit("reg:"+str(request.client.host),10,3600)
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",body.email):error(400,"E-poçt düzgün deyil.")
    if body.role not in ("teacher","student"):error(400,"Rol düzgün deyil.")
    if body.role=="teacher" and (not cfg.TEACHER_CODE or not hmac.compare_digest(body.invite,cfg.TEACHER_CODE)):error(403,"Müəllim dəvət kodu tələb olunur.")
    try:
        with db(True) as c:
            ident=create_user(c,body.email,body.name.strip(),body.role,body.password)
            profile=dict(c.execute("SELECT id,email,name,role,created,phone FROM users WHERE id=?",(ident,)).fetchone())
            audit(c,ident,"register",ident)
    except sqlite3.IntegrityError:error(409,"Bu e-poçt artıq qeydiyyatdadır.")
    session(response,ident);return profile
@app.post("/api/login")
def login(body:Login,request:Request,response:Response):
    limit("login:"+str(request.client.host),30,900);limit("email:"+digest(body.email.lower()),10,900)
    with db() as c: u=c.execute("SELECT * FROM users WHERE email=?",(body.email.lower(),)).fetchone()
    if not u or not match_password(u,body.password):error(401,"E-poçt və ya şifrə yanlışdır.")
    session(response,u["id"]);return {k:u[k] for k in ("id","name","email","role","created","phone")}
@app.post("/api/logout")
def logout(request:Request,response:Response):
    with db(True) as c: c.execute("DELETE FROM sessions WHERE token=?",(digest(request.cookies.get("sunbul_session","")),))
    response.delete_cookie("sunbul_session",path="/");return {"ok":True}
@app.get("/api/me")
def me(u=Depends(user)):return u
class ProfileUpdate(BaseModel):
    email:str | None=Field(default=None,max_length=254)
    phone:str | None=Field(default=None,max_length=32)
    current_password:str=Field(default="",max_length=128)
    name:str=Field(min_length=2,max_length=120)

@app.patch("/api/me")
def update_profile(body:ProfileUpdate,u=Depends(user)):
    name=" ".join(body.name.split())
    if len(name)<2:error(422,"Ad və soyadı daxil edin.")
    email=body.email.strip().lower() if body.email is not None else None
    phone=body.phone.strip() if body.phone is not None else None
    if phone and (not re.fullmatch(r"\+?[0-9 ().-]+",phone) or not 7<=len(re.sub(r"\D","",phone))<=15):
        error(422,"invalid_phone")
    if email is not None:
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+",email):error(422,"invalid_email")
        if email==u["email"]:email=None
        else:
            limit("profile:"+u["id"])
            with db() as c:
                account=c.execute("SELECT salt,password FROM users WHERE id=?",(u["id"],)).fetchone()
            if not match_password(account,body.current_password):error(403,"wrong_password")
    try:
        with db(True) as c:
            c.execute("UPDATE users SET name=?,email=COALESCE(?,email),phone=COALESCE(?,phone) WHERE id=?",(name,email,phone,u["id"]))
            audit(c,u["id"],"profile_updated",u["id"])
            return dict(c.execute("SELECT id,email,name,role,created,phone FROM users WHERE id=?",(u["id"],)).fetchone())
    except sqlite3.IntegrityError:error(409,"email_taken")

@app.get("/api/health")
def health():return {"status":"ok","version":"1.0","max_bytes":cfg.MAX_VIDEO,"max_seconds":cfg.MAX_DURATION}
@app.get("/api/rubric")
def rubric(u=Depends(user)):return {"version":VERSION,"groups":GROUPS,"criteria":CRITERIA}
class Course(BaseModel): name:str=Field(min_length=1,max_length=150)
@app.post("/api/courses")
def course_new(b:Course,u=Depends(teacher)):
    id=uid()
    with db(True) as c:c.execute("INSERT INTO courses(id,owner,name,created) VALUES(?,?,?,?)",(id,u["id"],b.name.strip(),now()))
    return {"id":id,"name":b.name}
@app.get("/api/courses")
def courses(u=Depends(user)):
    with db() as c:return [dict(r) for r in c.execute("SELECT id,name,group_name,document FROM courses WHERE owner=? ORDER BY name,group_name",(u["id"],))]
class NewLecture(BaseModel):
    title:str=Field(default="",max_length=200);subject:str=Field(default="",max_length=100)
    course_id:str|None=None;lang:str=Field(default="az",max_length=10)
    syllabus:str=Field(default="",max_length=60000);refs:str=Field(default="",max_length=60000)
    metadata:dict=Field(default_factory=dict)
    filename:str=Field(min_length=1,max_length=255);kind:str;size:int=Field(gt=0,le=cfg.MAX_VIDEO)
    consent:bool=False
@app.post("/api/lectures")
def new_lecture(b:NewLecture,u=Depends(teacher)):
    if not b.consent:error(400,"Media emalı üçün icazəni təsdiqləyin.")
    if b.kind not in ("video","audio") or (b.lang!="auto" and not re.fullmatch(r"[a-z]{2,3}",b.lang)):error(400,"Media növü və ya dil yanlışdır.")
    b.metadata["keep_title"]=bool(b.title.strip())
    b.metadata["specified_subject"]=b.subject.strip()
    if not b.title.strip() or not b.course_id:
        b.metadata["auto_labels"]=True
        b.title=b.title.strip() or Path(b.filename).stem[:200] or "Yeni dərs"
        b.subject="Fənn müəyyənləşdirilir"
    if len(dump(b.metadata))>15000:error(400,"Metadata çox böyükdür.")
    id=uid()
    with db(True) as c:
        size=c.execute("SELECT COALESCE(SUM(size),0) FROM lectures WHERE owner=? AND media_deleted=0",(u["id"],)).fetchone()[0]
        reserved=c.execute("SELECT COALESCE(SUM(size-received),0) FROM lectures WHERE status='uploading'").fetchone()[0]
        if size+b.size>cfg.USER_QUOTA or shutil.disk_usage(cfg.DATA).free<reserved+b.size+cfg.MIN_FREE+400_000_000:error(413,"Yaddaş limiti və ya boş disk sahəsi kifayət deyil.")
        used=c.execute("SELECT coalesce(sum(size),0) FROM lectures WHERE media_deleted=0").fetchone()[0]
        if used+b.size>cfg.SERVER_QUOTA:error(413,"Serverin media limiti dolub. Daha sonra yenidən yoxlayın.")
        if b.course_id:
            folder=c.execute("SELECT * FROM courses WHERE id=? AND owner=?",(b.course_id,u["id"])).fetchone()
            if not folder:error(403,"Fənn icazəsi yoxdur.")
            b.subject=folder["name"]
            b.syllabus=folder["syllabus"]
            b.metadata["group_name"]=folder["group_name"]
        (cfg.MEDIA/id).mkdir(exist_ok=False)
        c.execute("""INSERT INTO lectures(id,owner,course_id,title,subject,lang,syllabus,refs,metadata,filename,kind,size,created,updated)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",(id,u["id"],b.course_id,b.title,b.subject,b.lang,b.syllabus,b.refs,dump(b.metadata),Path(b.filename).name,b.kind,b.size,now(),now()))
        c.execute("UPDATE lectures SET expires_at=? WHERE id=?",(now()+86400,id))
        audit(c,u["id"],"upload_create",id)
    return {"id":id,"chunk_size":cfg.CHUNK,"received":0}
def get_row(c,id,u,mode="read"):
    if not re.fullmatch(r"[a-f0-9]{32}",id):error(404,"Mühazirə tapılmadı.")
    r=c.execute("SELECT * FROM lectures WHERE id=?",(id,)).fetchone()
    if not r:error(404,"Mühazirə tapılmadı.")
    if r["owner"]==u["id"] and u["role"]!="student": return r
    if mode=="owner":error(404,"Mühazirə tapılmadı.")
    if u["role"]=="reviewer" and c.execute("SELECT 1 FROM review_access WHERE lecture_id=? AND user_id=?",(id,u["id"])).fetchone():return r
    if mode!="review" and u["role"]=="student" and r["shared"] and c.execute("SELECT 1 FROM access WHERE lecture_id=? AND user_id=?",(id,u["id"])).fetchone():return r
    error(404,"Mühazirə tapılmadı.")
def public_row(r,u,detail=False):
    fields=("id","course_id","title","subject","lang","kind","size","received","duration","status","progress","error","created","updated","media_deleted","shared")
    ret={k:r[k] for k in fields}
    ret["group_name"]=load(r["metadata"],{}).get("group_name","")
    ret["expires_at"]=r["expires_at"]
    ret["timed"]=load(r["metadata"],{}).get("timed",True) is not False
    ret["owned"]=r["owner"]==u["id"]
    if u["role"]=="student":
        ret.pop("error",None);ret.pop("received",None);ret.pop("size",None)
    if detail:
        if u["role"]!="student":ret.update(visuals=load(r["visuals"],[]))
        if u["role"]!="student":
            ev=load(r["evaluation"])
            if ev:ev={**ev,"ai_summary":summary(ev["scores"]),"review_summary":summary(ev["scores"],True)}
            ret.update(raw=load(r["raw"],[]),corrected=load(r["corrected"],[]),evaluation=ev,metrics=load(r["metrics"]),syllabus=r["syllabus"],refs=r["refs"],metadata=load(r["metadata"],{}),filename=r["filename"])
    return ret
@app.get("/api/lectures")
def lectures(u=Depends(user)):
    with db() as c:
        if u["role"]=="teacher": rows=c.execute("SELECT * FROM lectures WHERE owner=? ORDER BY created DESC",(u["id"],))
        elif u["role"]=="student":rows=c.execute("SELECT l.* FROM lectures l WHERE l.shared=1 AND EXISTS(SELECT 1 FROM access a WHERE a.lecture_id=l.id AND a.user_id=? AND a.saved=1) ORDER BY l.created DESC",(u["id"],))
        elif u["role"]=="reviewer":rows=c.execute("SELECT l.* FROM lectures l JOIN review_access a ON a.lecture_id=l.id WHERE a.user_id=? ORDER BY l.created DESC",(u["id"],))
        else:return []
        return [public_row(r,u) for r in rows]
class Labels(BaseModel):
    course_id:str|None=None
    title:str=Field(min_length=1,max_length=200)
    subject:str=Field(min_length=1,max_length=100)

@app.patch("/api/lectures/{id}/labels")
def rename(id:str,b:Labels,u=Depends(teacher)):
    title,subject=b.title.strip(),b.subject.strip()
    if not title or not subject:error(400,"Ad və fənn boş ola bilməz.")
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        meta=load(r["metadata"],{})
        meta["auto_labels"]=False
        folder=c.execute("SELECT * FROM courses WHERE id=? AND owner=?",(b.course_id,u["id"])).fetchone()
        if b.course_id and not folder:error(403,"Qovluq tapılmadı.")
        if not folder:
            matches=c.execute("SELECT * FROM courses WHERE owner=? AND name=?",(u["id"],subject)).fetchall()
            if len(matches)==1:folder=matches[0]
        if folder:subject=folder["name"]
        meta["group_name"]=folder["group_name"] if folder else ""
        cid=folder["id"] if folder else None
        c.execute("UPDATE lectures SET title=?,subject=?,course_id=?,metadata=?,updated=? WHERE id=?",
                  (title,subject,cid,dump(meta),now(),id))
        if cid!=r["course_id"]:apply_plan(c,r,folder["syllabus"] if folder else "")
    return {"title":title,"subject":subject}

@app.get("/api/lectures/{id}")
def detail(id:str,u=Depends(user)):
    with db() as c:
        r=get_row(c,id,u);ret=public_row(r,u,True)
        edited=c.execute("SELECT * FROM transcripts WHERE lecture_id=?",(id,)).fetchone()
        if edited:
            ret["transcript"]={"blocks":transcript.readable_blocks(load(edited["blocks"],[])),"done":edited["done"],
                               "total":edited["total"],"retry":bool(edited["retry_at"])}
            if ret["owned"] and u["role"]=="teacher":
                ret["transcript"]["revision"]=digest(edited["blocks"])
        if u["role"]=="student":
            ret["saved"]=bool(c.execute("SELECT saved FROM access WHERE lecture_id=? AND user_id=?",(id,u["id"])).fetchone()[0])
        else:
            job=c.execute("SELECT state FROM syllabus_jobs WHERE lecture_id=?",(id,)).fetchone()
            ret["syllabus_state"]=job[0] if job else None
            ret["commission"]=[dict(x) for x in c.execute("SELECT u.name,s.score,s.comment,s.stamp FROM commission s JOIN users u ON u.id=s.user_id WHERE lecture_id=? ORDER BY stamp",(id,))]
            ret["reviewers"]=[dict(x) for x in c.execute("SELECT u.name,u.email,u.id FROM review_access a JOIN users u ON u.id=a.user_id WHERE lecture_id=?",(id,))]
            vals=[x["score"] for x in ret["commission"]];ret["commission_average"]=int(sum(vals)/len(vals)+.5) if len(vals)==3 else None
        return ret
@app.put("/api/lectures/{id}/chunk")
async def upload_chunk(id:str,request:Request,offset:int,u=Depends(teacher)):
    if offset<0:error(400,"Offset yanlışdır.")
    with db() as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="uploading":error(409,"Yükləmə artıq tamamlanıb.")
    data=bytearray()
    async for chunk in request.stream():
        if len(data)+len(chunk)>cfg.CHUNK:error(413,"Hissə çox böyükdür.")
        data.extend(chunk)
    if not data:error(400,"Boş hissə.")
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="uploading" or r["received"]!=offset or offset+len(data)>r["size"]:error(409,"Offset və ya ölçü uyğun deyil.")
        if shutil.disk_usage(cfg.DATA).free<len(data)+cfg.MIN_FREE:error(413,"Disk doludur.")
        path=cfg.MEDIA/id/"upload.part"
        with path.open("r+b" if path.exists() else "w+b") as f:
            f.seek(0,2)
            if f.tell()<offset:error(409,"Yüklənmiş hissə diskdə çatışmır.")
            f.truncate(offset);f.seek(offset);f.write(data);f.flush();os.fsync(f.fileno())
        c.execute("UPDATE lectures SET received=?,updated=?,expires_at=unixepoch()+86400 WHERE id=?",(offset+len(data),now(),id))
    return {"received":offset+len(data)}
@app.post("/api/lectures/{id}/complete")
def complete(id:str,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="uploading" or r["received"]!=r["size"]:error(409,"Fayl tam yüklənməyib.")
        part=cfg.MEDIA/id/"upload.part"; original=cfg.MEDIA/id/"original"
        source=part if part.exists() else original
        if not source.exists() or source.stat().st_size!=r["size"]:error(409,"Fayl ölçüsü uyğun deyil.")
        try: duration,kind=probe(source)
        except Exception:error(400,"Media oxunmur, audio yoxdur və ya 90 dəqiqədən uzundur.")
        if source!=original:source.replace(original)
        c.execute("UPDATE lectures SET status='queued',kind=?,duration=?,updated=? WHERE id=?",(kind,duration,now(),id))
        c.execute("UPDATE lectures SET expires_at=NULL WHERE id=?",(id,))
        audit(c,u["id"],"upload_complete",id)
    return {"status":"queued","duration":duration}
@app.post("/api/lectures/{id}/retry")
def retry(id:str,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="failed" or r["media_deleted"]:error(409,"Yenidən emal mümkün deyil.")
        c.execute("UPDATE lectures SET status='queued',expires_at=NULL,progress=0,error=NULL,updated=? WHERE id=?",(now(),id))
    return {"ok":True}
@app.post("/api/lectures/{id}/delete-media")
def media_delete(id:str,acknowledge_unreviewed:bool=False,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="ready":error(409,"Əvvəlcə emal tamamlanmalıdır.")
        ev=load(r["evaluation"],{})
        if not ev.get("approved") and not acknowledge_unreviewed:error(409,"Orijinal media ekspert tərəfindən yekun qiymətləndirilməmişdir. Silinmə üçün ayrıca təsdiq tələb olunur.")
        delete_original(id)
        if not ev.get("approved"):
            ev.setdefault("limitations",[]).append("Orijinal media müəllim tərəfindən ekspert təsdiqindən əvvəl silinib; tam təkrar müşahidə mümkün deyil.")
            c.execute("UPDATE lectures SET evaluation=? WHERE id=?",(dump(ev),id))
        c.execute("UPDATE lectures SET media_deleted=1,updated=? WHERE id=?",(now(),id));audit(c,u["id"],"delete_media",id)
    return {"ok":True}
@app.delete("/api/lectures/{id}")
def delete_lecture(id:str,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"] in ACTIVE:error(409,"Emal gedərkən silmək mümkün deyil.")
        c.execute("DELETE FROM lectures WHERE id=?",(id,)); audit(c,u["id"],"delete_lecture",id)
    shutil.rmtree(cfg.MEDIA/id,ignore_errors=True);return {"ok":True}
@app.get("/api/lectures/{id}/media")
def media(id:str,u=Depends(user)):
    with db() as c:r=get_row(c,id,u,"review")
    path=cfg.MEDIA/id/"original"
    if r["media_deleted"] or not path.is_file() or r["status"]=="uploading":error(404,"Media artıq saxlanılmır.")
    mime="video/mp4" if r["kind"]=="video" else "audio/mpeg"
    import mimetypes
    guessed=mimetypes.guess_type(r["filename"])[0] or ""
    return FileResponse(path,media_type=guessed if guessed.startswith(("audio/","video/")) else mime)
@app.get("/api/lectures/{id}/visuals/{name}")
def image(id:str,name:str,u=Depends(user)):
    if u["role"]=="student":error(403,"Yalnız mühazirə mətni açıqdır.")
    with db() as c:r=get_row(c,id,u)
    if not re.fullmatch(r"v\d+\.jpg",name) or not any(v["file"]==name for v in load(r["visuals"],[])):error(404,"Görüntü tapılmadı.")
    path=cfg.MEDIA/id/"visuals"/name
    if not path.exists():error(404,"Görüntü tapılmadı.")
    return FileResponse(path,media_type="image/jpeg")
class TranscriptEdit(BaseModel):
    revision:str=Field(min_length=1,max_length=128)
    index:int=Field(ge=0)
    topic:str=Field(max_length=500)
    text:str=Field(min_length=1,max_length=100000)


@app.patch("/api/lectures/{id}/transcript")
def edit_transcript(id:str,body:TranscriptEdit,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        doc=c.execute("SELECT * FROM transcripts WHERE lecture_id=?",(id,)).fetchone()
        if not doc or doc["done"]!=doc["total"] or r["status"]!="ready":
            error(409,"Mühazirə hələ hazır deyil.")
        if digest(doc["blocks"])!=body.revision:
            error(409,"Mətn dəyişib. Düzəlişinizi kopyalayın və səhifəni yeniləyin.")
        blocks=transcript.readable_blocks(load(doc["blocks"],[]))
        if body.index>=len(blocks) or not body.text.strip():error(422,"Bölməni yoxlayın.")
        blocks[body.index].update(topic=body.topic.strip(),text=body.text.strip(),manual=True)
        encoded=dump(blocks)
        c.execute("UPDATE transcripts SET blocks=? WHERE lecture_id=?",(encoded,id))
        audit(c,u["id"],"transcript_edit",id)
    return {"revision":digest(encoded),"block":blocks[body.index]}


class NoteEdit(BaseModel): sections:list[dict]=Field(max_length=500)
@app.put("/api/lectures/{id}/notes")
def edit_notes(id:str,b:NoteEdit,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="ready":error(409,"Mühazirə hazır deyil.")
        old=load(r["notes"],{});prev=old.get("sections",[])
        if len(b.sections)!=len(prev):error(400,"Bölmə sayı dəyişdirilə bilməz.")
        sections=[]
        for s,p in zip(b.sections,prev):
            heading=s.get("heading"); content=s.get("body")
            if not isinstance(heading,str) or not isinstance(content,str) or not heading.strip() or len(heading)>200 or len(content)>50000:error(400,"Bölmə məzmunu yanlışdır.")
            sections.append({**p,"heading":heading,"body":content})
        old["sections"]=sections
        c.execute("UPDATE lectures SET notes=?,updated=? WHERE id=?",(dump(old),now(),id));c.execute("INSERT INTO note_versions VALUES(?,?,?,?,?)",(uid(),id,dump(old),now(),u["id"]));audit(c,u["id"],"notes_edit",id)
    return {"ok":True}
@app.get("/api/lectures/{id}/versions")
def versions(id:str,u=Depends(teacher)):
    with db() as c:
        get_row(c,id,u,"owner");return [dict(x) for x in c.execute("SELECT id,created FROM note_versions WHERE lecture_id=? ORDER BY created DESC",(id,))]
@app.post("/api/lectures/{id}/versions/{version}/restore")
def restore(id:str,version:str,u=Depends(teacher)):
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="ready":error(409,"Mühazirə hazır deyil.")
        v=c.execute("SELECT content FROM note_versions WHERE id=? AND lecture_id=?",(version,id)).fetchone()
        if not v:error(404,"Versiya tapılmadı.")
        c.execute("UPDATE lectures SET notes=?,updated=? WHERE id=?",(v["content"],now(),id)); c.execute("INSERT INTO note_versions VALUES(?,?,?,?,?)",(uid(),id,v["content"],now(),u["id"]))
    return {"ok":True}
@app.post("/api/lectures/{id}/share")
def share(id:str,u=Depends(teacher)):
    token=secrets.token_urlsafe(32)
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="ready":error(409,"Mühazirə hazır deyil.")
        c.execute("UPDATE lectures SET shared=1,share_hash=? WHERE id=?",(digest(token),id));audit(c,u["id"],"share",id)
    # A temporary tunnel can coexist with local browser sessions.
    origin=os.getenv("SUNBUL_SHARE_ORIGIN","").rstrip("/") or cfg.PUBLIC_ORIGIN
    return {"token":token,"origin":origin}
@app.post("/api/lectures/{id}/unshare")
def unshare(id:str,u=Depends(teacher)):
    with db(True) as c:
        get_row(c,id,u,"owner");c.execute("UPDATE lectures SET shared=0,share_hash=NULL WHERE id=?",(id,));c.execute("DELETE FROM access WHERE lecture_id=?",(id,));audit(c,u["id"],"unshare",id)
    return {"ok":True}
class Join(BaseModel):token:str=Field(min_length=20,max_length=200)
@app.post("/api/join")
def join(b:Join,u=Depends(user)):
    if u["role"]!="student":error(403,"Tələbə hesabı tələb olunur.")
    limit("join:"+u["id"],30,900)
    with db(True) as c:
        r=c.execute("SELECT id FROM lectures WHERE shared=1 AND share_hash=? AND status='ready'",(digest(b.token),)).fetchone()
        if not r:error(404,"Paylaşım linki etibarlı deyil.")
        c.execute("INSERT OR IGNORE INTO access(lecture_id,user_id,saved) VALUES(?,?,0)",(r["id"],u["id"]))
    return {"id":r["id"]}
@app.put("/api/lectures/{id}/save")
def save_shared(id:str,saved:bool=True,u=Depends(user)):
    if u["role"]!="student":error(403,"Tələbə hesabı tələb olunur.")
    with db(True) as c:
        get_row(c,id,u)
        c.execute("UPDATE access SET saved=? WHERE lecture_id=? AND user_id=?",(int(saved),id,u["id"]))
    return {"saved":saved}

class Assign(BaseModel): email:str=Field(max_length=254)
@app.post("/api/lectures/{id}/reviewers")
def assign(id:str,b:Assign,u=Depends(teacher)):
    with db(True) as c:
        get_row(c,id,u,"owner")
        r=c.execute("SELECT id FROM users WHERE role='reviewer' AND email=?",(b.email.lower(),)).fetchone()
        if not r:error(404,"Qiymətləndirici hesabı tapılmadı.")
        if c.execute("SELECT COUNT(*) FROM review_access WHERE lecture_id=?",(id,)).fetchone()[0]>=3:error(409,"Maksimum 3 komissiya üzvü.")
        c.execute("INSERT OR IGNORE INTO review_access VALUES(?,?)",(id,r["id"]));audit(c,u["id"],"review_assign",id)
    return {"ok":True}
class Review(BaseModel):
    scores:dict[str,int|None];notes:dict[str,str]=Field(default_factory=dict);approve:bool=False
@app.put("/api/lectures/{id}/evaluation")
def review(id:str,b:Review,u=Depends(user)):
    if u["role"]!="reviewer":error(403,"Yalnız təyin edilmiş qiymətləndirici.")
    with db(True) as c:
        r=get_row(c,id,u,"review")
        if r["status"]!="ready":error(409,"Qiymətləndirmə hazır deyil.")
        ev=load(r["evaluation"],{})
        for score in ev.get("scores",[]):
            k=score["id"]
            if k in b.scores:
                val=b.scores[k]
                if val is not None and (type(val) is not int or not 0<=val<=BY_ID[k]["max"]):error(400,"Bal intervalı yanlışdır.")
                note=b.notes.get(k,"").strip()
                if val is not None and not note:error(400,k+" üçün əsaslandırma tələb olunur.")
                score.update(review_score=val,review_note=note[:5000],reviewer=u["id"])
        s=summary(ev["scores"],True)
        if b.approve and s["total"] is None:error(400,"Bütün meyarlar qiymətləndirilməlidir.")
        ev.update(approved=b.approve,approved_at=now() if b.approve else None,approved_by=u["id"] if b.approve else None)
        c.execute("UPDATE lectures SET evaluation=?,updated=? WHERE id=?",(dump(ev),now(),id));audit(c,u["id"],"review",id)
    return {"ok":True}
class Commission(BaseModel):
    score:int=Field(ge=0,le=100);comment:str=Field(min_length=1,max_length=5000)
@app.put("/api/lectures/{id}/commission")
def commission(id:str,b:Commission,u=Depends(user)):
    if u["role"]!="reviewer":error(403,"Qiymətləndirici tələb olunur.")
    with db(True) as c:
        r=get_row(c,id,u,"review")
        if r["status"]!="ready":error(409,"Hələ hazır deyil.")
        c.execute("INSERT OR REPLACE INTO commission VALUES(?,?,?,?,?)",(id,u["id"],b.score,b.comment,now()));audit(c,u["id"],"commission",id)
    return {"ok":True}
@app.get("/api/lectures/{id}/export/{fmt}")
def export(id:str,fmt:str,timed:bool=True,u=Depends(user)):
    if u["role"]=="student":error(403,"Yalnız oxumaq və yadda saxlamaq mümkündür.")
    if fmt not in ("pdf","docx","txt"):error(400,"Format seçin.")
    with db() as c:
        r=dict(get_row(c,id,u))
        doc=c.execute("SELECT blocks FROM transcripts WHERE lecture_id=?",(id,)).fetchone()
    blocks=transcript.readable_blocks(load(doc[0],[])) if doc else []
    if not blocks:error(409,"Mühazirə hələ hazır deyil.")
    sections=[]
    for block in blocks:
        m,sec=divmod(int(block["start"]),60)
        prefix=f"{m:02d}:{sec:02d}  " if timed else ""
        sections.append({"heading":prefix+block["topic"],"body":block["text"]})
    content,mime=export_notes(r,{"sections":sections},[],fmt)
    mode="timed" if timed else "plain"
    return Response(content,media_type=mime,headers={"Content-Disposition":f'attachment; filename="SAME-{id[:8]}-{mode}.{fmt}"'})

class ReferenceTest(BaseModel):
    reference:str=Field(min_length=1,max_length=10000)
    start:float=Field(default=0,ge=0)
    end:float=Field(gt=0,le=5400)
@app.post("/api/lectures/{id}/quality")
def quality(id:str,b:ReferenceTest,u=Depends(user)):
    with db() as c:r=get_row(c,id,u,"owner" if u["role"]=="student" else "read")
    if b.end<=b.start or b.end-b.start>300:error(400,"Maksimum 5 dəqiqəlik etalon aralığı seçin.")
    raw=load(r["raw"],[])
    hyp=" ".join(s["text"] for s in raw if b.start<=s["start"] and s["end"]<=b.end)
    from .quality import compare
    try:return compare(b.reference,hyp)
    except ValueError as e:error(400,str(e))
@app.get("/api/lectures/{id}/report")
def report(id:str,u=Depends(user)):
    with db() as c:
        r=get_row(c,id,u)
        if u["role"]=="student" and r["owner"]!=u["id"]:error(403,"Qiymətləndirmə şəxsi məlumatdır.")
        ev=load(r["evaluation"],{})
        if not ev:error(409,"Qiymətləndirmə hazır deyil.")
        commission_rows=[dict(x) for x in c.execute("SELECT u.name,s.score,s.comment FROM commission s JOIN users u ON u.id=s.user_id WHERE lecture_id=?",(id,))]
    ai=summary(ev["scores"])
    points=ai["points"]; possible=ai["possible"]
    rating=f"İlkin qiymət {int(points*100/possible+.5)}/100 ({points}/{possible} bal)" if possible else "Bal üçün sübut kifayət deyil"
    out=[f"Rubrika: {ev['version']}",f"Dərs: {r['title']}",f"Fənn: {r['subject']}","AI təklifi — insan təsdiqi olmadan rəsmi qiymət deyil.",f"Təsdiq: {'Bəli' if ev['approved'] else 'Xeyr'}",rating]
    if r["syllabus"]:out+=["","Sillabus müqayisəsi",*[f"{x['element']}: {x['planned']} | Faktiki: {x['actual']} | {x['match']}" for x in ev.get("comparison",[])]]
    for s in ev["scores"]:
        c=BY_ID[s["id"]];out.extend(["",f"{s['id']} {c['title']} (maks. {c['max']})",f"AI: {s['score'] if s['score'] is not None else '—'} | Ekspert: {s['review_score'] if s['review_score'] is not None else '—'}",s["reason"],s["review_note"],*[f"{e['time']:.1f}s: {e['text']}" for e in s["evidence"]]])
    out+=["","Komissiya",*[f"{x['name']}: {x['score']} — {x['comment']}" for x in commission_rows],f"Yekun orta: {int(sum(x['score'] for x in commission_rows)/3+.5) if len(commission_rows)==3 else '3 üzv gözlənilir'}",*ev["limitations"]]
    return Response(pdf_text("Mühazirə qiymətləndirmə hesabatı","\n".join(out)),media_type="application/pdf",headers={"Content-Disposition":'attachment; filename="SAME-evaluation.pdf"'})
async def read_plan(file,u):
    from io import BytesIO
    from zipfile import ZipFile
    ext=Path(file.filename or "").suffix.lower()
    if ext==".pdf":
        text=(await extract_pdf(file,u))["text"]
    elif ext in (".docx",".txt"):
        data=await file.read(10_000_001)
        if len(data)>10_000_000:error(413,"Fayl 10 MB-dan böyükdür.")
        try:
            if ext==".txt":text=data.decode("utf-8-sig")
            else:
                from docx import Document
                with ZipFile(BytesIO(data)) as z:
                    if sum(f.file_size for f in z.infolist())>50_000_000:error(413,"Word sənədi çox böyükdür.")
                doc=Document(BytesIO(data))
                text="\n".join([p.text for p in doc.paragraphs]+[" | ".join(cell.text for cell in row.cells) for table in doc.tables for row in table.rows])
        except HTTPException:raise
        except Exception:error(400,"Sənədi oxumaq mümkün olmadı.")
    else:error(400,"PDF, TXT və ya Word (.docx) seçin.")
    if not text.strip() or "\x00" in text:error(400,"Sənəddə oxuna bilən mətn yoxdur.")
    if len(text)>60000:error(400,"Sillabus üçün 60 000 simvol həddini aşdınız.")
    return text.strip()

def apply_plan(c,row,text):
    if text==row["syllabus"] or load(row["evaluation"],{}).get("approved"):return
    c.execute("UPDATE lectures SET syllabus=? WHERE id=?",(text,row["id"]))
    if row["status"]=="ready":
        c.execute("INSERT OR REPLACE INTO syllabus_jobs VALUES(?,'pending')",(row["id"],))

@app.post("/api/folders")
async def save_folder(name:str=Form(...,max_length=100),group_name:str=Form(...,max_length=80),course_id:str=Form(""),file:UploadFile|None=File(None),u=Depends(teacher)):
    name,group_name=name.strip(),group_name.strip()
    if not name or not group_name:error(400,"Fənn və qrup adını daxil edin.")
    text=await read_plan(file,u) if file else None
    cid=course_id or uid()
    with db(True) as c:
        old=c.execute("SELECT * FROM courses WHERE id=? AND owner=?",(cid,u["id"])).fetchone()
        if course_id and not old:error(404,"Qovluq tapılmadı.")
        for other in c.execute("SELECT id,name,group_name FROM courses WHERE owner=? AND id<>?",(u["id"],cid)):
            if (other["name"].casefold(),other["group_name"].casefold())==(name.casefold(),group_name.casefold()):error(409,"Bu fənn və qrup artıq mövcuddur.")
        plan=text if file else old["syllabus"] if old else ""
        doc=Path(file.filename).name if file else old["document"] if old else ""
        if old:
            c.execute("UPDATE courses SET name=?,group_name=?,syllabus=?,document=? WHERE id=?",(name,group_name,plan,doc,cid))
            for r in c.execute("SELECT * FROM lectures WHERE course_id=? AND owner=?",(cid,u["id"])).fetchall():
                meta=load(r["metadata"],{})
                meta["group_name"]=group_name
                c.execute("UPDATE lectures SET subject=?,metadata=? WHERE id=?",(name,dump(meta),r["id"]))
                if file:apply_plan(c,r,plan)
        else:
            c.execute("INSERT INTO courses VALUES(?,?,?,?,?,?,?)",(cid,u["id"],name,now(),group_name,plan,doc))
    return {"id":cid}

@app.post("/api/lectures/{id}/syllabus")
async def attach_syllabus(id:str,file:UploadFile=File(...),u=Depends(teacher)):
    with db() as c:
        row=get_row(c,id,u,"owner")
        if row["course_id"] and c.execute("SELECT syllabus FROM courses WHERE id=?",(row["course_id"],)).fetchone()[0]:error(409,"Sillabusu fənn qovluğundan dəyişin.")
    text=await read_plan(file,u)
    with db(True) as c:
        r=get_row(c,id,u,"owner")
        if r["status"]!="ready":error(409,"İlkin qiymətləndirmənin tamamlanmasını gözləyin.")
        if load(r["evaluation"],{}).get("approved"):error(409,"Hesabat artıq təsdiqlənib.")
        c.execute("UPDATE lectures SET syllabus=?,updated=? WHERE id=?",(text,now(),id))
        c.execute("INSERT OR REPLACE INTO syllabus_jobs VALUES(?,'pending')",(id,))
    return {"ok":True}

def syllabus_worker(stop):
    import logging
    from .pipeline import evaluate
    while not stop.wait(3):
        with db() as c:
            row=c.execute("SELECT l.* FROM lectures l JOIN syllabus_jobs j ON j.lecture_id=l.id WHERE j.state='pending' LIMIT 1").fetchone()
        if not row:continue
        row=dict(row)
        try:
            new=evaluate(load(row["raw"]),load(row["visuals"],[]),[],row,load(row["metrics"],{}),groups=[1])
            with db(True) as c:
                current=c.execute("SELECT syllabus,evaluation FROM lectures WHERE id=?",(row["id"],)).fetchone()
                if not current or current["syllabus"]!=row["syllabus"]:continue
                ev=load(current["evaluation"])
                if ev.get("approved"):raise ValueError("Already approved")
                updates={s["id"]:s for s in new["scores"]}
                for s in ev["scores"]:
                    if s["id"] in updates:
                        for key in ("score","reason","evidence"):s[key]=updates[s["id"]][key]
                ev["comparison"]=new["comparison"]
                c.execute("UPDATE lectures SET evaluation=?,updated=? WHERE id=?",(dump(ev),now(),row["id"]))
                c.execute("DELETE FROM syllabus_jobs WHERE lecture_id=?",(row["id"],))
        except Exception:
            logging.exception("Syllabus assessment failed")
            with db(True) as c:
                c.execute("UPDATE syllabus_jobs SET state='failed' WHERE lecture_id=? AND EXISTS(SELECT 1 FROM lectures WHERE id=? AND syllabus=?)",(row["id"],row["id"],row["syllabus"]))

@app.post("/api/extract-pdf")
async def extract_pdf(file:UploadFile=File(...),u=Depends(teacher)):
    from io import BytesIO
    from pypdf import PdfReader
    data=await file.read(10_000_001)
    if len(data)>10_000_000 or not data.startswith(b"%PDF"):error(400,"Maksimum 10 MB PDF.")
    try:
        pdf=PdfReader(BytesIO(data))
        if len(pdf.pages)>100:error(400,"Maksimum 100 səhifə.")
        text="\n".join(p.extract_text() or "" for p in pdf.pages)
        if not text.strip():error(400,"PDF-də mətn tapılmadı. OCR edilmiş PDF istifadə edin.")
    except HTTPException:raise
    except Exception:error(400,"PDF oxunmur.")
    return {"text":text}
DIST=cfg.ROOT/"frontend"/"dist"
if (DIST/"assets").exists():app.mount("/assets",StaticFiles(directory=DIST/"assets"),name="assets")
@app.get("/{path:path}",include_in_schema=False)
def frontend(path:str):
    if path.startswith("api/"):error(404,"Endpoint tapılmadı.")
    if (DIST/"index.html").exists():return FileResponse(DIST/"index.html")
    return HTMLResponse("<h1>SAME</h1><p>Frontend build tələb olunur: cd frontend && npm install && npm run build</p>",503)
