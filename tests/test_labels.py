import unittest
from backend.pipeline import rank_folders, choose_title


class LabelTests(unittest.TestCase):
    def test_unrelated_and_ambiguous_folders(self):
        folder=dict(id="a",name="Analiz",group_name="231A",syllabus="İnteqral oblast parametr sərhədlər")
        self.assertIsNone(rank_folders([folder],"Analiz","Analiz sözünü qeyd etdik."))
        self.assertIsNone(rank_folders([folder],"Analiz","Tarixi hadisələr və müharibələr"))
        speech="İnteqral oblast parametr sərhədlər"
        self.assertEqual(rank_folders([folder],"Digər",speech),folder)
        other=dict(folder,id="b",group_name="231B")
        self.assertIsNone(rank_folders([folder,other],"Analiz",speech))
        self.assertEqual(rank_folders([folder,other],"Analiz",speech+" 231B"),other)

    def test_incidental_number_and_scattered_terms(self):
        folder=dict(id="a",name="Analiz",group_name="1",syllabus="İnteqral oblast parametr sərhədlər")
        self.assertIsNone(rank_folders([folder],"Analiz","Misal 1"))
        self.assertIsNone(rank_folders([folder],"Analiz","İnteqral\noblast\nparametr\nsərhədlər"))

    def test_title_needs_evidence(self):
        speech="Elektrik sahəsi haqqında danışırıq.\nElektrik sahəsinin intensivliyi.\nMexaniki hərəkət"
        candidates=["Mexaniki hərəkət","İkinci dünya müharibəsi","Elektrik sahəsi"]
        self.assertEqual(choose_title(candidates,speech,"file"),"Elektrik sahəsi")
        self.assertEqual(choose_title(["Elektrik sahəsi 1995","Dünya tarixi"],speech,"file"),"file")
