"""Hugging Face Whisper-family models on the re-hear cuts (copied from Gatchaman PS2, CPU).
Run with work/asr/venv:  work/asr/venv/Scripts/python.exe -X utf8 tools/asr_hf.py MODEL
  MODEL: litagin/anime-whisper | kotoba-tech/kotoba-whisper-v2.0
Reads work/asr/rehear/wav/*.wav, writes work/asr/rehear/<model>/<cut>.txt. Models cached in work/asr/hf."""
import glob
import os
import sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["HF_HOME"] = os.path.join(ROOT, "work", "asr", "hf")
import torch, librosa
from transformers import pipeline

model = sys.argv[1]
out = os.path.join(ROOT, "work", "asr", "rehear", model.split("/")[-1])
os.makedirs(out, exist_ok=True)
kw = dict(language="Japanese", task="transcribe")
if "anime" in model:
    kw = dict(language="Japanese", do_sample=False, num_beams=5, no_repeat_ngram_size=5, max_new_tokens=64)
p = pipeline("automatic-speech-recognition", model=model, device="cpu", torch_dtype=torch.float32)
for f in sorted(glob.glob(os.path.join(ROOT, "work", "asr", "rehear", "wav", "*.wav"))):
    c = os.path.splitext(os.path.basename(f))[0]
    y, _ = librosa.load(f, sr=16000, mono=True)
    t = p(y, generate_kwargs=kw)["text"].strip()
    open(os.path.join(out, c + ".txt"), "w", encoding="utf-8").write(t + "\n")
    print(c, t, flush=True)
