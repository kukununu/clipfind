"""Offline Kazakh/Russian CTC ASR. Timings refer to voice activity intervals."""
from pathlib import Path
import os
from functools import lru_cache
from threading import Lock

REPO='OpenVoiceOS/stt_kk_ru_fastconformer_hybrid_large_onnx'
REVISION='489c2d5b5671509737c64b44ee6b2a2b7d619558'
RATE=16000
MODEL_LOCK=Lock()

def weights():
    explicit=os.getenv('CLIPFIND_FASTCONFORMER_PATH')
    base=Path(explicit) if explicit else Path(os.getenv('HF_HUB_CACHE') or Path(os.getenv('HF_HOME') or (Path.home()/'.cache'/'huggingface'))/'hub')/'models--OpenVoiceOS--stt_kk_ru_fastconformer_hybrid_large_onnx'/'snapshots'/REVISION
    if not all((base/name).is_file() and (base/name).stat().st_size>0 for name in ('model.onnx','vocab.txt','config.json')):
        raise FileNotFoundError('FastConformer не установлен.')
    return base

def available():
    try:
        import onnx_asr
        import onnxruntime
        weights()
        return True
    except (ImportError,OSError):
        return False

@lru_cache(maxsize=1)
def _load():
    import onnxruntime
    import onnx_asr
    opts=onnxruntime.SessionOptions()
    opts.intra_op_num_threads=6
    opts.inter_op_num_threads=1
    return onnx_asr.load_model(path=weights(),providers=['CPUExecutionProvider'],sess_options=opts)

def segments(pcm, duration, emit_progress=None):
    import numpy as np
    from faster_whisper.vad import VadOptions,get_speech_timestamps
    pcm=np.asarray(pcm,dtype=np.float32)
    if pcm.size==0:return []
    spans=get_speech_timestamps(pcm,VadOptions(min_speech_duration_ms=170,max_speech_duration_s=18,min_silence_duration_ms=400,speech_pad_ms=160),sampling_rate=RATE)
    out=[]
    with MODEL_LOCK:
        model=_load()
        for span in spans:
            first=max(0,span['start'])
            last=min(len(pcm),span['end'])
            for a in range(first,last,RATE*18):
                b=min(a+RATE*18,last)
                if b<=a:continue
                value=model.recognize(pcm[a:b],sample_rate=RATE)
                text=value.strip()
                start=round(a/RATE,2)
                end=round(min(b/RATE,duration),2)
                if text and end>start:
                    out.append(dict(start=start,end=end,text=text))
                if emit_progress:emit_progress(max(15,min(97,int(14+83*end/duration))))
    return out

