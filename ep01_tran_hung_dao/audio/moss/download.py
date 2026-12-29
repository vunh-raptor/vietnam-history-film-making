# tai trong so MOSS, tu noi lai khi dut mang
import time,sys
from huggingface_hub import snapshot_download
for i in range(60):
    try: print(snapshot_download('OpenMOSS-Team/MOSS-SoundEffect-v2.0',max_workers=1,etag_timeout=30)); print('XONG'); break
    except Exception as e: print(i,type(e).__name__,str(e)[:120],flush=True); time.sleep(8)
