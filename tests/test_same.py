import unittest
from unittest.mock import patch
from backend.transcript import edit_batch
from backend.pipeline import evaluate

class SameTests(unittest.TestCase):
    raw=[dict(id="s1",start=0,end=24,text="İkiqat inteqralda əvvəlcə daxili inteqral hesablanır.")]

    def test_bad_response_preserves_speech(self):
        blocks=[]
        edit_batch(self.raw,blocks,lambda *a,**kw:dict(topic="Qısa mövzu adı",paragraphs=["## Transkript · AI konspekti alınmadı"]))
        self.assertEqual(blocks[0]["text"],self.raw[0]["text"])

    def test_use_board_in_section(self):
        def model(prompt,schema):
            self.assertIn("x=4",prompt)
            self.assertNotIn("x=9",prompt)
            return dict(topic="Həll",paragraphs=["Tənliyin həlli $$x=4$$ alınır."])
        blocks=[]
        edit_batch(self.raw,blocks,model,[dict(time=12,formulas=["x=4"]),dict(time=100,formulas=["x=9"])])
        self.assertIn("$$x=4$$",blocks[0]["text"])

    def test_only_syllabus_skipped(self):
        def model(prompt,schema):
            return {k:dict(reason="İnteqralın hesablanması konkret nümunə ilə izah edilir.",score=2,evidence_ids=["s1"]) for k in schema["required"]}
        with patch("backend.pipeline.chat",model):
            ev=evaluate(self.raw,[],[],dict(syllabus="",refs=""),{})
        self.assertEqual([x["id"] for x in ev["scores"] if x["score"] is None],["1.1","1.2","1.3","1.4"])

    def test_math_layout(self):
        from backend.transcript import display_math
        text=display_math(r"Burada $x$ dəyişəndir. \[\int x\,dx=x^2/2+C\] Nəticə $y=3$ alınır.")
        self.assertIn("$x$",text)
        self.assertIn("\n\n$$y=3$$\n\n",text)
        self.assertEqual(display_math(text),text)

    def test_bounds_require_agreement(self):
        from backend.transcript import rectangle_log
        source="İkiqat inteqral, loqarifm, hissə-hissə. Cavabımız birə bərabərdir."
        board=[{"math":[r"1\le x\le e,0\le y<1 \int_{1}^{e}\ln x\,dx"]}]
        self.assertIn("=1.$$",rectangle_log(source,board))
        self.assertIsNone(rectangle_log(source.replace("birə","ikiyə"),board))
