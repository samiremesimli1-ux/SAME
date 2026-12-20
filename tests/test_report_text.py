from backend.report_text import normalize_plan,comparison_rows,bad,UNKNOWN
import unittest
class ReportTextTests(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(normalize_plan("Mexaniki r ə qsl ə r v ə  rezonans ş ə rti"),"Mexaniki rəqslər və rezonans şərti")
    def test_leak(self):
        self.assertTrue(bad('Səs göstəriciləri: {"words":5055}'))
        self.assertTrue(bad('Meyarın adını təkrarlama'))
        row=comparison_rows(['Mövzu'],[dict(index=0,planned='Rəqslər',actual='Salam şagirdlər',match='bəli')])[0]
        self.assertEqual(row['actual'],UNKNOWN)
        self.assertEqual(row['match'],'məlum deyil')
