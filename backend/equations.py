"""Convert lecture math through MathML, preserving text outside delimiters."""
from functools import lru_cache
from xml.etree import ElementTree as ET
from io import BytesIO
import re
from .transcript import repair_math

MATH = re.compile(r"\x60{3}[\s\S]*?\x60{3}|\x60[^\x60\n]+\x60|\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\((.+?)\\\)|(?<!\\)\$([^$\n]+?)\$")
SUP = str.maketrans("0123456789+-=()in","⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁱⁿ")
SUB = str.maketrans("0123456789+-=()aehijklmnoprstuvx","₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ")


def parts(text):
    pos=0
    for m in MATH.finditer(text):
        if not m.lastindex:continue
        if m.start()>pos:yield "text",text[pos:m.start()]
        yield ("display" if m.lastindex<=2 else "inline"),repair_math(m[m.lastindex])
        pos=m.end()
    if pos<len(text):yield "text",text[pos:]


@lru_cache(maxsize=128)
def mathml(expr,display):
    from latex2mathml.converter import convert
    if len(expr)>2000 or expr.count("{")>180 or re.search(r"\\(?:def|newcommand|renewcommand|href|includegraphics|style|color|rule|hspace|vspace|kern|raisebox)\b",expr):
        raise ValueError("Unsupported expression")
    return convert(expr,display="block" if display else "inline")


def script(value,upper):
    table=SUP if upper else SUB
    if all(ord(c) in table for c in value):return value.translate(table)
    return ("^" if upper else "_")+(value if len(value)==1 else "("+value+")")


def linear(node):
    tag=node.tag.split("}")[-1]
    if tag=="mspace":return " "
    if not len(node):return node.text or ""
    a=[linear(c) for c in node]
    if tag=="mfrac":
        return "/".join(v if re.fullmatch(r"[\w.]+",v) else "("+v+")" for v in a)
    if tag=="msqrt":return "√("+"".join(a)+")"
    if tag=="mroot":return "root("+a[1]+", "+a[0]+")"
    if tag in ("msub","munder"):return a[0]+script(a[1],False)
    if tag in ("msup","mover"):
        accent={"→":"\u20d7","¯":"\u0305","˙":"\u0307","^":"\u0302"}.get(a[1])
        if tag=="mover" and accent:return a[0]+accent
        return a[0]+script(a[1],True)
    if tag in ("msubsup","munderover"):return a[0]+script(a[1],False)+script(a[2],True)
    if tag=="mtr":return ", ".join(a)
    if tag=="mtable":return "; ".join(a)
    out=[]
    for i,(n,v) in enumerate(zip(node,a)):
        if n.tag.endswith("mfrac") and i+1<len(a) and a[i+1][:1].isalnum():v="("+v+") "
        if v in {"=","≤","≥","≠","≈","→","×","+"}:v=" "+v+" "
        out.append(v)
    return "".join(out).strip()


def plain(expr):
    try:return linear(ET.fromstring(mathml(expr,False))) or expr
    except Exception:return expr


def plain_document(text):
    return "".join(v if k=="text" else plain(v) for k,v in parts(text))


def picture(expr,display,max_width):
    import ziamath,resvg_py
    math=ziamath.Math(mathml(expr,display),size=15 if display else 12)
    w,h=math.getsize()
    w,h=w+2,h+2
    scale=min(1,max_width/w,260/h)
    width,height=w*scale,h*scale
    png=resvg_py.svg_to_bytes(svg_string=math.svg(),skip_system_fonts=True,
                              width=max(1,round(width*4)),height=max(1,round(height*4)))
    return png,width,height


def word_body(doc,text):
    from docx.shared import Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import parse_xml
    from docx.oxml.ns import nsdecls
    import mathml2omml
    p=None
    for kind,v in parts(text):
        display=kind=="display"
        if kind=="text":
            if p is None:v=v.lstrip("\n")
            if v.endswith("\n\n"):v=v.rstrip("\n")
            if v:
                if p is None:p=doc.add_paragraph()
                p.add_run(v)
            continue
        if display or p is None:p=doc.add_paragraph()
        if display:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        try:
            xml=mathml2omml.convert(mathml(v,display))
            # mathml2omml 0.0.2 closes the outer element instead of its properties for arrows.
            xml=xml.replace('</m:groupChr><m:e>', '</m:groupChrPr><m:e>')
            xml=xml.replace("<m:oMath>","<m:oMath "+nsdecls("m","w")+">",1)
            equation=parse_xml(xml)
            from docx.oxml.ns import qn
            for group in equation.iter(qn("m:groupChr")):
                props=group.find(qn("m:groupChrPr"))
                arrow=props.find(qn("m:chr"))
                if arrow is not None and arrow.get(qn("m:val"))=="→":
                    group.tag=qn("m:acc")
                    props.tag=qn("m:accPr")
                    props.clear()
                    arrow.set(qn("m:val"),"\u20d7")
                    props.append(arrow)
            p._p.append(equation)
        except Exception:
            try:
                png,w,h=picture(v,display,420)
                p.add_run().add_picture(BytesIO(png),width=Pt(w),height=Pt(h))
            except Exception:p.add_run(plain(v))
        if display:p=None


def pdf_body(story,content,style,width):
    from reportlab.platypus import Paragraph, Spacer, Image
    from xml.sax.saxutils import escape
    from base64 import b64encode
    buffer=[]
    def flush():
        if buffer:
            story.append(Paragraph("".join(buffer),style))
            buffer.clear()
    for kind,v in parts(content):
        if kind=="text":
            for i,line in enumerate(v.split("\n")):
                if i:flush()
                if line.strip():buffer.append(escape(line))
            continue
        display=kind=="display"
        if display:flush()
        try:
            png,w,h=picture(v,display,width)
            if display:
                story.extend([Spacer(1,8),Image(BytesIO(png),width=w,height=h),Spacer(1,6)])
            else:
                src="data:image/png;base64,"+b64encode(png).decode("ascii")
                buffer.append(f'<img src="{src}" width="{w:.2f}" height="{h:.2f}" valign="middle"/>')
        except Exception:
            buffer.append(escape(plain(v)))
            if display:flush()
    flush()
