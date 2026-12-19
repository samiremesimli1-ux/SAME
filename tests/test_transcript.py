import unittest

from backend.transcript import edit_batch, append_blocks


class TranscriptTest(unittest.TestCase):
    def test_merge_across_batches_keep_first_timestamp_and_distinct_numbers(self):
        blocks=[]
        raw=[{"start":4,"text":"A"},{"start":22,"text":"B"}]
        def response(first, topic, text, continues=False):
            return {"first":first,"topic":topic,"text":text,"continues":continues}
        sentence="Ən kiçik tarif iki vahiddir."
        append_blocks(raw,blocks,[response(2,"Tarif",sentence)])
        append_blocks([{"start":70,"text":"C"},{"start":95,"text":"D"}],blocks,
                   [response(1,"Tariflər",sentence+" Sonrakı tarif 3-dür.",True),
                                             response(2,"Yeni mövzu","Yeni izah.")])
        self.assertEqual([x["start"] for x in blocks],[22,95])
        self.assertEqual(blocks[0]["text"].count(sentence),1)
        self.assertIn("3-dür",blocks[0]["text"])

    def test_noise_and_invalid_times(self):
        raw=[{"start":10,"text":"[noise]"}]
        blocks=[]
        edit_batch(raw,blocks,lambda *a,**k:{"paragraphs":[]})
        self.assertEqual(blocks,[])
        with self.assertRaises(ValueError):
            append_blocks(raw,blocks,[{"first":0}])

    def test_remove_classroom_dialogue(self):
        from backend.transcript import clean_prose,readable_blocks
        lesson="Sürət niyə dəyişir? Təcil sıfırdan fərqlidir."
        chatter="O dərsi saxlayaq əlcəkmə olmasaq, indiyə qədər baxaq?"
        text="Səsim gəlir? "+lesson+" "+chatter+"\n\n$$v_x=gt$$"
        result=readable_blocks([dict(start=7,text=text)])[0]
        self.assertIn(lesson,result['text'])
        self.assertNotIn('əlcəkmə',result['text'])
        self.assertNotIn('Səsim',result['text'])
        self.assertIn('$$v_x=gt$$',result['text'])
        self.assertEqual(result['start'],7)
        sample=chr(96)*3+'\nprint("Səsim gəlir?")\n\n\n'+chr(96)*3
        self.assertEqual(clean_prose(sample),sample)

    def test_noise_is_filtered_on_fallback(self):
        text="Səsim gəlir? Sükunətdə sürət sıfırdır. O dərsi saxlayaq əlcəkmə olmasaq, indiyə qədər baxaq?"
        blocks=[]
        edit_batch([dict(start=0,text=text)],blocks,lambda *a,**kw:dict(topic="Fizika",paragraphs=[text]))
        self.assertEqual(blocks[0]['text'],'Sükunətdə sürət sıfırdır.')
