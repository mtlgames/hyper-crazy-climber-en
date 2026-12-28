"""listen.py: transcribe audio or video files to find spoken Japanese (recon only, needs faster-whisper).

  work/venv/Scripts/python -X utf8 tools/listen.py FILE..

Prints per file the segments whisper heard with its no-speech probability. VAD is off on purpose: short
shouts over music are dropped by it. Segments in silence or music can be hallucinated, so read them
against what the scene shows.
"""
import subprocess
import sys

import numpy as np
from faster_whisper import WhisperModel


def decode(path):
    """16 kHz mono float samples through ffmpeg (faster-whisper's own decoder depends on the PyAV version)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    model = WhisperModel("small", device="cpu", compute_type="int8")
    for path in sys.argv[1:]:
        segments, _ = model.transcribe(decode(path),language="ja", condition_on_previous_text=False)
        print(f"== {path}", flush=True)
        for s in segments:
            print(f"  {s.start:6.1f}-{s.end:6.1f} nospeech={s.no_speech_prob:.2f} logp={s.avg_logprob:.2f} {s.text}",
                  flush=True)


if __name__ == "__main__":
    main()
