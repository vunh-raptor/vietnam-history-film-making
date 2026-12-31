"""Đọc câu mới bằng giọng mẫu. python clone.py <việc.json>: [{ref, ref_text, text, how, seed, out, mode}]  mode: full = kèm lời của mẫu, ref = chỉ nghe mẫu"""
import json, os, sys, time
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
import numpy as np, soundfile as sf, torch
from huggingface_hub import snapshot_download
from voxcpm import VoxCPM
jobs = [j for j in json.load(open(sys.argv[1], encoding="utf8")) if not os.path.exists(j["out"])]
model = VoxCPM.from_pretrained(snapshot_download("openbmb/VoxCPM2", local_files_only=True), load_denoiser=False, optimize=False, device="cuda")
rate = model.tts_model.sample_rate
for j in jobs:
    t = time.time(); torch.manual_seed(j["seed"])
    how = f"({j['how']})" if j.get("how") else ""
    extra = dict(prompt_wav_path=j["ref"], prompt_text=j["ref_text"]) if j["mode"] == "full" else {}
    wav = np.asarray(model.generate(text=how + j["text"], reference_wav_path=j["ref"], cfg_value=j.get("cfg", 2.0), inference_timesteps=j.get("steps", 16), **extra), "f4").ravel()
    os.makedirs(os.path.dirname(j["out"]), exist_ok=True); sf.write(j["out"], wav, rate, subtype="PCM_24")
    print(f"{os.path.basename(j['out'])}: {len(wav)/rate:.2f} s tiếng, làm trong {time.time()-t:.0f} s")
