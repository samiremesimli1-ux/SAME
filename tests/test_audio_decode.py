import io
import unittest
import wave

from faster_whisper.audio import decode_audio


class AudioDecodeTest(unittest.TestCase):
    def test_whisper_reads_pipeline_pcm(self):
        audio = io.BytesIO()
        with wave.open(audio, "wb") as wav:
            wav.setparams((1, 2, 16000, 0, "NONE", "NONE"))
            wav.writeframes(bytes(32000))
        audio.seek(0)
        self.assertEqual(decode_audio(audio).shape, (16000,))
