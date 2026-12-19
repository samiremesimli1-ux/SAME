from io import BytesIO
from pathlib import Path
import re
from .config import MEDIA
from .equations import plain_document,word_body,pdf_body
def text_document(row,notes,visuals):
    out=[row["title"],row["subject"],""]
    for s in notes.get("sections",[]):
        out += [s["heading"],s["body"]]
        for q in s.get("qa",[]): out += ["Sual: "+q["question"],"Cavab: "+q["answer"]]
        for v in visuals:
            if v["id"] in s.get("visual_ids",[]): out += ["Vizual: "+v["title"],v["text"],v["description"],*v["formulas"]]
        out.append("")
    return "\n".join(out)
def export_notes(row,notes,visuals,fmt):
    b=BytesIO()
    if fmt=="txt": return plain_document(text_document(row,notes,visuals)).encode("utf-8"), "text/plain; charset=utf-8"
    if fmt=="docx":
        from docx import Document
        from docx.shared import Inches
        doc=Document(); doc.add_heading(row["title"],0); doc.add_paragraph(row["subject"])
        for s in notes["sections"]:
            doc.add_heading(s["heading"],1); word_body(doc,s["body"])
            for q in s.get("qa",[]): word_body(doc,"Sual: "+q["question"]+"\nCavab: "+q["answer"])
            for v in visuals:
                if v["id"] not in s.get("visual_ids",[]): continue
                doc.add_heading(v["title"],2); doc.add_paragraph(v["text"]+"\n"+v["description"]+"\n"+"\n".join(v["formulas"]))
                path=MEDIA/row["id"]/"visuals"/v["file"]
                if path.exists(): doc.add_picture(str(path),width=Inches(5.8))
        doc.save(b); return b.getvalue(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if fmt=="pdf": return pdf_text(row["title"],text_document(row,notes,visuals).partition("\n")[2],row["id"],visuals),"application/pdf"
    raise ValueError("Unsupported format")
def pdf_text(title,content,lecture_id=None,visuals=None):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as FlowImage
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader
    from xml.sax.saxutils import escape
    import os
    candidates=[os.getenv("PDF_FONT",""),str(Path(__file__).parent/"fonts"/"DejaVuSans.ttf"),"/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","C:/Windows/Fonts/arial.ttf"]
    font=next((p for p in candidates if p and Path(p).is_file()),None)
    if not font: raise RuntimeError("Unicode PDF font missing; set PDF_FONT")
    pdfmetrics.registerFont(TTFont("SunbulUnicode",font))
    styles=getSampleStyleSheet()
    for st in styles.byName.values(): st.fontName="SunbulUnicode"
    out=BytesIO(); story=[Paragraph(escape(title),styles["Title"])]
    style=styles["BodyText"]
    style.autoLeading="max"
    style.leading=15
    pdf_body(story,content,style,A4[0]-156)
    for v in visuals or []:
        path=MEDIA/lecture_id/"visuals"/v["file"]
        if path.exists():
            w,h=ImageReader(str(path)).getSize(); scale=min(460/w,300/h)
            story.extend([Spacer(1,10),Paragraph(escape(v["title"]),styles["Heading2"]),FlowImage(str(path),width=w*scale,height=h*scale)])
    SimpleDocTemplate(out,pagesize=A4,title=title).build(story)
    return out.getvalue()
