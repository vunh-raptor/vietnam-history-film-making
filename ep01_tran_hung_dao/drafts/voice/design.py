"""Tạo giọng ứng viên bằng VoxCPM2: python design.py <thư mục ra> <mô tả.json> <hạt đầu> <số hạt>"""
import json, os, sys, time
os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.stdout.reconfigure(encoding="utf8", line_buffering=True)
import numpy as np, soundfile as sf, torch
from huggingface_hub import snapshot_download
from voxcpm import VoxCPM

out, spec, first, count = sys.argv[1], json.load(open(sys.argv[2], encoding="utf8")), int(sys.argv[3]), int(sys.argv[4])
model = VoxCPM.from_pretrained(snapshot_download("openbmb/VoxCPM2", local_files_only=True), load_denoiser=False, optimize=False, device="cuda")
rate = model.tts_model.sample_rate
os.makedirs(out, exist_ok=True)
for name, how in spec["voices"].items():
    for seed in range(first, first + count):
        path = f"{out}/{name}_{seed}.wav"
        if os.path.exists(path):
            continue
        t = time.time(); torch.manual_seed(seed)
        wav = np.asarray(model.generate(text=f"({how}){spec['text']}", cfg_value=2.0, inference_timesteps=16), "f4").ravel()
        sf.write(path, wav, rate, subtype="PCM_24")
        print(f"{name}_{seed}: {len(wav)/rate:.1f} s tiếng, làm trong {time.time()-t:.0f} s")
