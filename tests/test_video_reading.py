import unittest
from unittest.mock import patch
from backend.transcript import repair_math,readable_blocks,display_math

class ReadingTests(unittest.TestCase):
    def test_json_control_characters(self):
        self.assertEqual(display_math("$$S_x = \frac{3}{4}x^2$$"),r"$$S_x = \frac{3}{4}x^2$$")
        self.assertEqual(repair_math("\theta \times \beta"),r"\theta \times \beta")
        self.assertEqual(repair_math(r"\frac{1}{2}"),r"\frac{1}{2}")

    def test_fragment(self):
        tail='sükunətdədir zatən, ona görə də sürət də yoxdur, sürət də dəyişmir'
        result=readable_blocks([dict(text='Cisim '+tail+'...$$x=1$$ ...'+tail+'...$$y=2$$')])[0]['text']
        self.assertEqual(result.count(tail),1)
        self.assertIn('$$y=2$$',result)

    def test_second_read(self):
        import numpy as np
        from backend.vision import rapid_text
        with patch('backend.vision.reader') as factory:
            factory.return_value.side_effect=[([],None),([([(2,5)],'Lecture',.93)],None)]
            self.assertEqual(rapid_text(np.zeros((150,250),dtype=np.uint8)),'Lecture')
