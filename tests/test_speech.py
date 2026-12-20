import unittest
from types import SimpleNamespace
from unittest.mock import patch, Mock
from backend import pipeline


class SpeechTest(unittest.TestCase):
    def test_repeated_output_does_not_win_on_segment_count(self):
        row=dict(start=0,end=3,text="Repeated phrase",avg_logprob=-.3)
        original=dict(start=0,end=9,text="One sufficiently long sentence with distinct words.",avg_logprob=-.1)
        self.assertGreater(pipeline.speech_quality([original]),pipeline.speech_quality([row]*10))

    @patch("backend.pipeline.progress")
    def test_low_confidence_retries_original_without_prompt(self,progress):
        def result(text,score):
            segment=SimpleNamespace(start=0,end=3,text=text,avg_logprob=score,no_speech_prob=.1)
            return [segment],SimpleNamespace(language="az",duration=3,duration_after_vad=3)
        model=Mock()
        model.transcribe.side_effect=[result("Uncertain speech",-1.2),result("A better reading",-.1)]
        with patch.dict("sys.modules",{"faster_whisper":SimpleNamespace(WhisperModel=lambda *a,**k:model)}):
            rows,lang=pipeline.transcribe("filtered.wav","az","test","topic","original.wav")
        self.assertEqual(rows[0]["text"],"A better reading")
        self.assertEqual(lang,"az")
        second=model.transcribe.call_args
        self.assertEqual(second.args,("original.wav",))
        self.assertIsNone(second.kwargs["hotwords"])
        self.assertEqual(second.kwargs["language"],"az")
        self.assertEqual(second.kwargs["temperature"],0)
