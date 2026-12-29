from pathlib import Path
from huggingface_hub import snapshot_download
from urllib.request import urlopen
from hashlib import sha256
import re

root=Path(__file__).resolve().parent
snapshot_download('mobiuslabsgmbh/faster-whisper-large-v3-turbo',revision='0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf',allow_patterns=['*.json','*.bin','*.txt'])
from local_fastconformer import REPO, REVISION
snapshot_download(REPO,revision=REVISION,allow_patterns=['model.onnx','vocab.txt','config.json'])
folder=root/'models'/'faces'
folder.mkdir(parents=True,exist_ok=True)
docs=(root/'FACE_SETUP.md').read_text(encoding='utf-8-sig')
for name, upstream in [('face_detection_yunet_2026may.onnx','face_detection_yunet'),('face_recognition_sface_2021dec.onnx','face_recognition_sface')]:
    target=folder/name
    if target.is_file(): continue
    with urlopen(f'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/{upstream}/{name}',timeout=120) as response:
        data=response.read(64*1024*1024+1)
    if len(data)>64*1024*1024 or len(data)<200000 or sha256(data).hexdigest() not in docs.lower():
        raise ValueError(f'Checksum mismatch: {name}')
    swap=target.with_suffix('.tmp')
    swap.write_bytes(data)
    swap.replace(target)
from setup_clip_search import main as setup_semantic
setup_semantic()
print('Models ready.')



