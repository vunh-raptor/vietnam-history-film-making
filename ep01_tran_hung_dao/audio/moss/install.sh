#!/bin/bash
# Cai MOSS-SoundEffect v2.0 (Apache 2.0) vao moi truong rieng, roi tai trong so ~11 GB. Chay lai duoc.
cd "$(dirname "$0")"; export HF_HUB_DISABLE_SYMLINKS_WARNING=1 PIP_DISABLE_PIP_VERSION_CHECK=1
[ -d .venv ] || py -3.13 -m venv .venv
.venv/Scripts/python -m pip install -q --no-cache-dir torch==2.9.0 torchaudio==2.9.0 torchvision==0.24.0 --index-url https://download.pytorch.org/whl/cu128 || exit 1
.venv/Scripts/python -m pip install -q --no-cache-dir "numpy>=2.1,<2.4" einops==0.8.2 pillow==12.2.0 tqdm safetensors==0.7.0 transformers==4.57.1 diffusers==0.37.1 ftfy regex soundfile==0.13.1 imageio typing-extensions descript-audiotools==0.7.2 || exit 1
.venv/Scripts/python -m pip install -q --no-deps -e src/moss_soundeffect_v2 || exit 1
.venv/Scripts/python -c "from huggingface_hub import snapshot_download; print(snapshot_download('OpenMOSS-Team/MOSS-SoundEffect-v2.0'))" || exit 1
.venv/Scripts/python -c "import torch; print('cuda',torch.cuda.is_available())"; echo XONG
