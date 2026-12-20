"""Integration tests use a real tiny FFmpeg audio file. They never substitute AI in production."""
import os, tempfile, subprocess, unittest
from pathlib import Path
TEMP=tempfile.TemporaryDirectory()
os.environ.update(SUNBUL_DATA=TEMP.name,TEACHER_INVITE_CODE="test-only-invitation",SUNBUL_DISABLE_WORKER="1",MIN_FREE_BYTES="0")
from fastapi.testclient import TestClient
from backend.main import app
from backend.db import db,dump,create_user,now
from backend.rubric import CRITERIA,GROUPS,summary
from backend import config
H={"X-Sunbul-Request":"1"}
class Integration(unittest.TestCase):
    def test_media_retention(self):
        from backend.pipeline import media_expiry
        from unittest.mock import patch
        with patch("backend.pipeline.now",return_value=100),patch.object(config,"MEDIA_TTL",1):
            self.assertEqual(media_expiry("video"),100+86400)
            self.assertEqual(media_expiry("audio"),100+86400)

    def test_profile(self):
        with TestClient(app) as client:
            def update(**body):
                return client.patch("/api/me",headers=H,json=body)
            self.assertEqual(update(name="Test").status_code,401)
            profile=client.post("/api/register",headers=H,json=dict(name="Test",email="profile@example.org",role="student",password="test-only-password")).json()
            self.assertTrue(profile["created"])
            self.assertEqual(update(name="   ").status_code,422)
            updated=update(name="  Ad   Soyad  ",role="teacher").json()
            self.assertEqual(updated,{**profile,"name":"Ad Soyad"})
            self.assertEqual(client.get("/api/me").json(),updated)
            changes=dict(name="Ad Soyad",email="Changed@example.org",phone="+994 50 123 45 67")
            self.assertEqual(update(**changes).status_code,403)
            self.assertEqual(update(name="Test",phone="abc").status_code,422)
            saved=update(**changes,current_password="test-only-password").json()
            self.assertEqual(saved,{**updated,"phone":changes["phone"],"email":"changed@example.org"})
            self.assertEqual(client.get("/api/me").json(),saved)
            client.post("/api/logout",headers=H)
            self.assertEqual(client.post("/api/login",headers=H,json=dict(email=saved["email"],password="test-only-password")).json(),saved)
            self.assertEqual(update(name="Ad Soyad",phone="").json()["phone"],"")

    def test_group_plans_and_retention(self):
        from backend.pipeline import expire_media,rank_folders
        from unittest.mock import patch
        with TestClient(app) as t:
            def post(path,body):return t.post("/api"+path,headers=H,json=body)
            self.assertEqual(post("/register",{"name":"Teacher","email":"group@example.org","password":"long-password","role":"teacher","invite":"test-only-invitation"}).status_code,200)
            def save(group,doc,cid=""):
                return t.post("/api/folders",headers=H,data={"name":"Analiz","group_name":group,"course_id":cid},files={"file":("plan.txt",doc.encode())})
            one=save("231A","İnteqral oblast parametr sərhədlər").json()["id"]
            two=save("231B","Törəmə funksiya").json()["id"]
            self.assertEqual(save("231A","Test").status_code,409)
            with db() as c:folders=[dict(r) for r in c.execute("SELECT * FROM courses WHERE id in (?,?)",(one,two))]
            self.assertIsNone(rank_folders(folders,"Analiz","Giriş"))
            self.assertEqual(rank_folders(folders,"Analiz","İnteqral oblast parametr sərhədlər")["id"],one)
            self.assertEqual(rank_folders(folders,"Analiz","231B")["id"],two)
            body=dict(filename="x.wav",kind="audio",size=100,consent=True,course_id=two)
            with patch.object(config,"SERVER_QUOTA",90):self.assertEqual(post("/lectures",body).status_code,413)
            lid=post("/lectures",body).json()["id"]
            path="/api/lectures/"+lid
            self.assertEqual(t.get(path).json()["syllabus"],"Törəmə funksiya")
            from backend.pipeline import label_lecture
            auto=post("/lectures",dict(filename="Analiz 231B.wav",kind="audio",size=100,consent=True)).json()["id"]
            with db() as c:
                row=dict(c.execute("SELECT * FROM lectures WHERE id=?",(auto,)).fetchone())
            with patch("backend.pipeline.chat",return_value=dict(title="Törəmə funksiya",subject="Analiz",alternatives=["Elektrik sahəsi"])):
                label_lecture(row,[dict(text="Elektrik sahəsi və onun intensivliyi")])
            self.assertEqual(row["title"],"Elektrik sahəsi")
            self.assertIsNone(row["course_id"])
            unique=post("/courses",{"name":"Fizika"}).json()["id"]
            change=dict(title="Elektrik sahəsi",subject="Fizika",course_id=unique)
            self.assertEqual(t.patch(path+"/labels",headers=H,json=change).status_code,200)
            change["course_id"]=""
            self.assertEqual(t.patch(path+"/labels",headers=H,json=change).status_code,200)
            self.assertIsNone(t.get(path).json()["course_id"])
            change.update(subject="Analiz",course_id=two)
            self.assertEqual(t.patch(path+"/labels",headers=H,json=change).status_code,200)
            with db(True) as c:
                c.execute("UPDATE lectures SET status='ready',expires_at=? WHERE id=?",(now()-1,lid))
                c.execute("INSERT INTO transcripts VALUES(?,?,?,?,0)",(lid,dump([dict(start=1,topic="Test",text="Dərs")]),1,1))
            self.assertEqual(save("231B","Yeni plan",two).status_code,200)
            self.assertEqual(t.get(path).json()["syllabus_state"],"pending")
            (config.MEDIA/lid/"original").write_bytes(b"audio")
            expire_media()
            result=t.get(path).json()
            self.assertTrue(result["media_deleted"])
            self.assertFalse((config.MEDIA/lid).exists())
            self.assertEqual(result["transcript"]["blocks"][0]["text"],"Dərs")

    def test_end_to_end(self):
        with TestClient(app) as teacher,TestClient(app) as student,TestClient(app) as reviewer,TestClient(app) as other:
            def post(client,path,body=None):return client.post("/api"+path,headers=H,json=body)
            def put(client,path,body):return client.put("/api"+path,headers=H,json=body)
            self.assertEqual(teacher.get("/").status_code,200)
            self.assertEqual(teacher.get("/api/lectures").status_code,401)
            self.assertEqual(post(teacher,"/register",{"name":"Müəllim","email":"teacher@example.org","password":"long-password","role":"teacher","invite":"wrong"}).status_code,403)
            self.assertEqual(post(teacher,"/register",{"name":"Müəllim","email":"teacher@example.org","password":"long-password","role":"teacher","invite":"test-only-invitation"}).status_code,200)
            self.assertEqual(post(student,"/register",{"name":"Tələbə","email":"student@example.org","password":"long-password","role":"student"}).status_code,200)
            self.assertEqual(post(other,"/register",{"name":"Başqa müəllim","email":"other@example.org","password":"long-password","role":"teacher","invite":"test-only-invitation"}).status_code,200)
            with db(True) as c: create_user(c,"reviewer@example.org","Ekspert","reviewer","long-password")
            self.assertEqual(post(reviewer,"/login",{"email":"reviewer@example.org","password":"long-password"}).status_code,200)
            self.assertEqual(teacher.post("/api/courses",json={"name":"X"}).status_code,403)
            self.assertEqual(teacher.post("/api/courses",headers={**H,"Origin":"https://evil.invalid"},json={"name":"X"}).status_code,403)
            course=post(teacher,"/courses",{"name":"Riyaziyyat"}).json()["id"]
            path=Path(TEMP.name)/"test.wav"
            subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i","sine=frequency=440:duration=1","-ar","16000",str(path)],check=True)
            data=path.read_bytes();body={"title":"Tənliklər","subject":"Riyaziyyat","course_id":course,"filename":"test.wav","kind":"audio","size":len(data),"consent":True}
            simple={"filename":"sample.wav","kind":"audio","size":len(data),"consent":True}
            self.assertEqual(post(student,"/lectures",simple).status_code,403)
            self.assertEqual(post(reviewer,"/lectures",simple).status_code,403)
            self.assertEqual(post(student,"/lectures",body).status_code,403)
            self.assertEqual(post(teacher,"/lectures",{**body,"size":5_000_000_001}).status_code,422)
            r=post(teacher,"/lectures",body);self.assertEqual(r.status_code,200,r.text);id=r.json()["id"];base="/lectures/"+id
            self.assertEqual(teacher.put("/api"+base+"/chunk?offset=1",headers=H,content=data[:100]).status_code,409)
            self.assertEqual(teacher.put("/api"+base+"/chunk?offset=0",headers=H,content=data[:100]).status_code,200)
            self.assertEqual(teacher.get("/api"+base).json()["received"],100)
            self.assertEqual(other.get("/api"+base).status_code,404)
            self.assertEqual(student.get("/api"+base).status_code,404)
            self.assertEqual(reviewer.get("/api"+base).status_code,404)
            self.assertEqual(post(teacher,base+"/complete").status_code,409)
            self.assertEqual(teacher.put("/api"+base+"/chunk?offset=100",headers=H,content=data[100:]).status_code,200)
            self.assertEqual(post(teacher,base+"/complete").status_code,200)
            self.assertEqual(teacher.get("/api"+base).json()["status"],"queued")
            # Explicit fixture for post-AI features (no AI model installed on CI).
            notes={"sections":[{"heading":"Pifaqor","body":"Düstur: $a^2+b^2=c^2$. Azərbaycan: ə, ı, ö, ü, ğ, ş, ç.","start":0,"end":1,"source_ids":["s1"],"visual_ids":[],"qa":[{"question":"Nədir?","answer":"Teorem.","role_uncertain":True}]}],"language":"az"}
            ev={"version":"BDU-2026-v1","scores":[{"id":c["id"],"score":None,"reason":"Fixture","evidence":[],"review_score":None,"review_note":""} for c in CRITERIA],"approved":False,"limitations":[]}
            with db(True) as c:c.execute("UPDATE lectures SET status='ready',notes=?,raw=?,visuals=?,evaluation=?,progress=100 WHERE id=?",(dump(notes),dump([{"id":"s1","start":0,"end":1,"text":"Test"}]),"[]",dump(ev),id))
            with db(True) as c:
                c.execute("INSERT INTO transcripts VALUES(?,?,?,?,0)",(id,dump([{"topic":"Pifaqor","text":"Düstur və misal","start":72}]),1,1))
            share=post(teacher,base+"/share").json()["token"]
            self.assertEqual(post(student,"/join",{"token":share}).status_code,200)
            detail=student.get("/api"+base).json();self.assertIn("transcript",detail);self.assertNotIn("evaluation",detail);self.assertNotIn("raw",detail)
            self.assertEqual(student.get("/api"+base+"/report").status_code,403)
            self.assertEqual(student.get("/api"+base+"/media").status_code,404)
            self.assertEqual(student.get("/api"+base+"/export/pdf").status_code,403)
            self.assertFalse(student.get("/api/lectures").json())
            self.assertEqual(put(student,base+"/save",{}).status_code,200)
            self.assertEqual(student.get("/api/lectures").json()[0]["id"],id)
            doc=teacher.get("/api"+base).json()["transcript"]
            edit=dict(index=0,revision=doc["revision"],topic="Pifaqor",text="Düstur və misal $$a^2+b^2=c^2$$")
            def change(client):
                return client.patch("/api"+base+"/transcript",headers=H,json=edit)
            self.assertEqual(change(student).status_code,403)
            self.assertEqual(change(other).status_code,404)
            self.assertEqual(change(teacher).status_code,200)
            self.assertEqual(change(teacher).status_code,409)
            block=student.get("/api"+base).json()["transcript"]["blocks"][0]
            self.assertEqual((block["start"],block["text"]),(72,edit["text"]))
            self.assertEqual(teacher.get("/api"+base+"/export/pptx").status_code,400)
            from io import BytesIO
            from pypdf import PdfReader
            from docx import Document
            for timed in ("true","false"):
                for fmt in ("docx","pdf","txt"):
                    response=teacher.get("/api"+base+"/export/"+fmt+"?timed="+timed)
                    self.assertEqual(response.status_code,200,fmt)
                    if fmt=="docx":text=" ".join(p.text for p in Document(BytesIO(response.content)).paragraphs)
                    elif fmt=="pdf":text=PdfReader(BytesIO(response.content)).pages[0].extract_text()
                    else:text=response.content.decode()
                    self.assertEqual("01:12" in text,timed=="true")
                    self.assertIn("Düstur və misal",text)
            for client,status in ((student,403),(other,404),(teacher,200)):
                result=client.post("/api"+base+"/syllabus",headers=H,files={"file":("plan.txt",b"Plan")})
                self.assertEqual(result.status_code,status)
            self.assertEqual(post(teacher,base+"/reviewers",{"email":"reviewer@example.org"}).status_code,200)
            self.assertEqual(put(teacher,base+"/evaluation",{"scores":{},"approve":False}).status_code,403)
            self.assertEqual(put(reviewer,base+"/evaluation",{"scores":{"1.1":6},"notes":{"1.1":"test"}}).status_code,400)
            self.assertEqual(post(teacher,base+"/delete-media").status_code,409)
            scores={c["id"]:c["max"] for c in CRITERIA}
            self.assertEqual(put(reviewer,base+"/evaluation",{"scores":scores,"notes":{i:"İnsan tərəfindən yoxlanıldı" for i in scores},"approve":True}).status_code,200)
            self.assertEqual(teacher.get("/api"+base).json()["evaluation"]["review_summary"]["total"],100)
            self.assertEqual(post(teacher,base+"/delete-media").status_code,200)
            self.assertFalse((config.MEDIA/id/"original").exists())
            self.assertIn("transcript",student.get("/api"+base).json())
            self.assertEqual(put(teacher,base+"/notes",{"sections":[{"heading":"Düzəliş","body":"mətn"}]}).status_code,200)
            self.assertEqual(len(teacher.get("/api"+base+"/versions").json()),1)
            self.assertEqual(post(teacher,base+"/unshare").status_code,200)
            self.assertEqual(student.get("/api"+base).status_code,404)
            self.assertEqual(post(student,"/join",{"token":share}).status_code,404)
            self.assertEqual(teacher.delete("/api"+base,headers=H).status_code,200)
    def test_rubric(self):
        self.assertEqual(len(CRITERIA),16);self.assertEqual(sum(c["max"] for c in CRITERIA),100)
        for group,_,max_score in GROUPS:
            self.assertEqual(sum(c["max"] for c in CRITERIA if c["id"].startswith(group+".")),max_score)
        for c in CRITERIA:
            self.assertEqual(sorted(n for b in c["bands"] for n in range(b["min"],b["max"]+1)),list(range(c["max"]+1)))
        self.assertIsNone(summary([{"id":CRITERIA[0]["id"],"score":5}])["total"])
if __name__=="__main__":unittest.main()
