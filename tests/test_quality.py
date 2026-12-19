import unittest
from backend.quality import compare,normalize
class QualityTest(unittest.TestCase):
    def test_azerbaijani(self):
        self.assertEqual(normalize("İŞ, IŞIQ! ƏLİ"),"iş ışıq əli")
        self.assertEqual(compare("Bu bir dərsdir.","Bu bir dərsdir.")["wer"],0)
        self.assertAlmostEqual(compare("Bu bir dərsdir.","Bu dərsdir.")["wer"],1/3)
        self.assertGreater(compare("Əli","Ali")["cer"],0)
