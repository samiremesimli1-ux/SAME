import unittest
from io import BytesIO
from zipfile import ZipFile
from pypdf import PdfReader
from backend.exports import export_notes

class EquationExports(unittest.TestCase):
    def export(self,fmt):
        body=r"Sürət $v_0$."+"\n\n$$S_x = \frac{3}{4}x^2$$\n\n"+r"$$\vec{a}=\sqrt{y}$$"
        return export_notes(dict(id="test",title="Test",subject="Fizika"),
                            dict(sections=[dict(heading="Misal",body=body)]),[],fmt)[0]

    def test_editable_word(self):
        xml=ZipFile(BytesIO(self.export("docx"))).read("word/document.xml")
        self.assertEqual(xml.count(b"<m:oMath>"),3)
        for tag in (b"<m:f>",b"<m:rad>",b"<m:sSup>",b"<m:acc>"):
            self.assertIn(tag,xml)

    def test_pdf_math(self):
        page=PdfReader(BytesIO(self.export("pdf"))).pages[0]
        self.assertEqual(len(page.images),3)
        self.assertNotIn("$$",page.extract_text())

    def test_linear_text(self):
        text=self.export("txt").decode()
        self.assertIn("Sₓ = (3/4) x²",text)
        self.assertIn("v₀",text)
        self.assertIn("√(y)",text)
