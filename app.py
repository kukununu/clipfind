from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import RLock, Event
from time import monotonic
import re
from contextlib import asynccontextmanager
import logging, os, subprocess, tempfile, uuid, shutil
from fastapi import FastAPI, File, Form, Request, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from starlette.middleware.trustedhost import TrustedHostMiddleware

root=Path(__file__).parent.resolve()
web=root/'web'
port=int(os.getenv('CLIPFIND_PORT','8876'))
LANGUAGES={'auto','kk','ru','en','kk-ru'}
video_types={'.mp4':'video/mp4','.webm':'video/webm','.mov':'video/quicktime'}
jobs={}
lock=RLock()
model=None
device=None
face_models=root/'models'/'faces'
log=logging.getLogger('uvicorn.error')
MIB=1024*1024
MAX_SECONDS=7200
AUDIO_BUDGET=MAX_SECONDS*16000*2+MIB
EXPORT_BUDGET=512*MIB
DISK_MARGIN=512*MIB
WORKSPACE_RESERVE=AUDIO_BUDGET+EXPORT_BUDGET+DISK_MARGIN
try:
    limit=int(os.getenv('CLIPFIND_UPLOAD_LIMIT_MIB','4096'))*MIB
    if not 1*MIB<=limit<=32768*MIB: raise ValueError
except ValueError as exc:
    raise RuntimeError('CLIPFIND_UPLOAD_LIMIT_MIB must be 1–32768') from exc
ACTIVE={'uploading','queued','processing','cancelling'}
TERMINAL={'cancelled','error'}

@asynccontextmanager
async def lifecycle(app):
    with tempfile.TemporaryDirectory(prefix='clipfind-') as directory:
        app.state.storage=Path(directory)
        app.state.projects=project_home()
        app.state.projects.mkdir(parents=True,exist_ok=True)
        restore_projects(app.state.projects)
        app.state.pool=ThreadPoolExecutor(1)
        try: yield
        finally:
            app.state.pool.shutdown(wait=True,cancel_futures=True)
            jobs.clear()

app=FastAPI(lifespan=lifecycle,docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=['localhost','127.0.0.1'])

@app.middleware('http')
async def guard(request, call):
    if request.method not in {'GET','HEAD'}:
        origin=request.headers.get('origin')
        if (origin and origin not in {f'http://localhost:{port}',f'http://127.0.0.1:{port}'}) or request.headers.get('sec-fetch-site') in {'same-site','cross-site'}:
            return JSONResponse({'detail':'Недопустимый источник запроса.'},403)
        cap=(10*MIB if request.url.path.endswith('/face') else limit)+65536
        declared=request.headers.get('content-length')
        if declared is not None and (not declared.isascii() or not declared.isdecimal() or len(declared)>15):
            return JSONResponse({'detail':'Некорректный размер запроса.'},400)
        if declared is not None and int(declared)>cap:
            return JSONResponse({'detail':f'Файл слишком большой. Лимит видео: {limit/MIB:g} МиБ.'},413)
        # Legacy multipart is spooled by Starlette before the handler runs.
        if request.url.path=='/api/jobs' and request.method=='POST' and declared:
            if not disk_ok(request.app.state.storage,2*int(declared)+WORKSPACE_RESERVE):
                return JSONResponse({'detail':'Недостаточно места для загрузки, звука и клипов.'},507)
    r=await call(request)
    r.headers['Cache-Control']='no-store'
    r.headers['X-Content-Type-Options']='nosniff'
    return r

@app.get('/')
def index(): return FileResponse(web/'index.html')

@app.get('/{filename}')
def static(filename: str):
    if filename not in {'styles.css','style.css','app.js','script.js','favicon.svg'} or not (web/filename).exists(): raise HTTPException(404)
    return FileResponse(web/filename)

def model_path():
    override=os.getenv('CLIPFIND_MODEL_PATH')
    if override:
        if not (Path(override)/'model.bin').is_file(): raise RuntimeError('В папке модели нет model.bin.')
        return override
    from huggingface_hub import snapshot_download
    return snapshot_download('mobiuslabsgmbh/faster-whisper-large-v3-turbo',revision='0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf',local_files_only=True,allow_patterns=['*.json','*.bin','*.txt'])

def face_ready():
    return any(face_models.glob('*yunet*.onnx')) and any(face_models.glob('*sface*.onnx'))

@app.get('/api/status')
def health():
    try:
        import faster_whisper
        ready=(Path(model_path())/'model.bin').exists() and bool(shutil.which('ffmpeg')) and bool(shutil.which('ffprobe'))
    except Exception: ready=False
    from local_fastconformer import available
    from clip_search import semantic_ready
    return dict(semantic=semantic_ready(),asr=ready or (available() and bool(shutil.which('ffmpeg')) and bool(shutil.which('ffprobe'))),face=face_ready(),asr_device=device,fastconformer=available(),mixed_beta=available(),upload_limit_bytes=limit)

def get(id):
    with lock:
        if id not in jobs: raise HTTPException(404,'Видео не найдено или сеанс завершён.')
        return jobs[id]

def set_job(job,**fields):
    with lock: job.update(fields)

def run(args, timeout):
    return subprocess.run(args,capture_output=True,check=True,text=True,encoding='utf-8',errors='replace',timeout=timeout,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0).stdout.strip()

async def save_file(request, f, path, cap):
    size=0
    try:
        with path.open('xb') as out:
            while chunk:=await f.read(1024*1024):
                size+=len(chunk)
                if size>cap: raise HTTPException(413,'Файл слишком большой.')
                if await request.is_disconnected(): raise HTTPException(400,'Загрузка прервана.')
                out.write(chunk)
        if not size: raise HTTPException(400,'Файл пустой.')
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    finally: await f.close()

def load_model(preferred=None):
    global model,device
    import ctranslate2
    from faster_whisper import WhisperModel
    import ctypes
    preferred=preferred or os.getenv('CLIPFIND_ASR_DEVICE')
    if os.name=='nt' and not preferred:
        try:
            ctypes.WinDLL('cublas64_12.dll')
            ctypes.WinDLL('cudnn64_9.dll')
        except OSError: preferred='cpu'
    if preferred: device=preferred
    else:
        try: device='cuda' if ctranslate2.get_cuda_device_count() else 'cpu'
        except Exception: device='cpu'
    model=WhisperModel(model_path(),device=device,compute_type='float16' if device=='cuda' else 'int8',local_files_only=True,cpu_threads=6)

class Cancelled(Exception): pass

def disk_ok(path,required):
    try: return shutil.disk_usage(path).free>=required
    except OSError: return False

def require_disk(path,required):
    if not disk_ok(path,required):
        raise HTTPException(507,'Недостаточно места на диске для видео, звука и клипов.')

def check_cancel(job):
    signal=job.get('_cancel')
    if signal is not None and signal.is_set(): raise Cancelled

def progress_step(job,p):
    check_cancel(job)
    set_job(job,progress=p)

def ready_job(job,**data):
    with lock:
        check_cancel(job)
        job.update(status='ready',progress=100,**data)

def run_cancellable(job,args,timeout):
    start=monotonic()
    flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    check_cancel(job)
    with subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,
                          encoding='utf-8',errors='replace',creationflags=flags) as proc:
        try:
            while True:
                check_cancel(job)
                remaining=timeout-(monotonic()-start)
                if remaining<=0: raise subprocess.TimeoutExpired(args,timeout)
                try: out,err=proc.communicate(timeout=min(0.4,remaining))
                except subprocess.TimeoutExpired: continue
                check_cancel(job)
                if proc.returncode: raise subprocess.CalledProcessError(proc.returncode,args,out,err)
                return out.strip()
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()

def clean_failed_job(job):
    # Only the application-created input and audio under this transient job.
    for path in (job['path'],job['directory']/'sound.wav'):
        try: path.unlink(missing_ok=True)
        except OSError: log.warning('Could not remove temporary ClipFind file',exc_info=True)
    try: job['directory'].rmdir()
    except OSError: pass

def finish_failed(job,status,message):
    clean_failed_job(job)
    set_job(job,status=status,message=message,segments=[])

def transcribe(job):
    audio=job['directory']/'sound.wav'
    try:
        check_cancel(job)
        require_disk(job['directory'],WORKSPACE_RESERVE)
        with lock:
            check_cancel(job)
            job['status']='processing'
        set_job(job,progress=6,message='Проверяю видео и извлекаю звук…')
        try: duration=float(run_cancellable(job,['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(job['path'])],20))
        except (subprocess.SubprocessError,ValueError): raise ValueError('Не удалось прочитать видео. Попробуй MP4 (H.264).')
        if not 0<duration<=MAX_SECONDS: raise ValueError('Запись должна быть не длиннее двух часов.')
        try: run_cancellable(job,['ffmpeg','-nostdin','-v','error','-i',str(job['path']),'-vn','-ac','1','-ar','16000',str(audio)],300)
        except subprocess.SubprocessError: raise ValueError('Не удалось прочитать аудиодорожку.')
        set_job(job,progress=14,message='Распознаю речь локально…')
        from local_fastconformer import available as fast_available, segments as fast_segments
        import wave
        import numpy as np
        with wave.open(str(audio),'rb') as source:
            pcm=np.frombuffer(source.readframes(source.getnframes()),dtype='<i2').astype(np.float32)/32768.0
        check_cancel(job)
        if job['language'] in {'kk','kk-ru'} and fast_available():
            set_job(job,asr_model='FastConformer',message='Распознаю казахскую и русскую речь локально…' if job['language']=='kk-ru' else 'Распознаю казахскую речь локально…')
            rows=fast_segments(pcm,duration,lambda p:progress_step(job,p))
            ready_job(job,segments=rows,duration=duration,detected_language='kk' if job['language']=='kk' else None,message='Готово' if rows else 'Разборчивой речи не найдено.')
            return
        set_job(job,asr_model='Whisper large-v3-turbo')
        def recognize():
            if model is None: load_model()

            stream,info=model.transcribe(pcm,language=None if job['language']=='auto' else job['language'],vad_filter=True,beam_size=3,condition_on_previous_text=False)
            rows=[]
            for s in stream:
                if s.text.strip():
                    rows.append(dict(start=round(s.start,2),end=round(min(duration,s.end),2),text=s.text.strip()))
                progress_step(job,max(15,min(97,int(14+83*s.end/duration))))
            return rows,info.language
        try: rows,lang=recognize()
        except Exception as e:
            if device!='cuda' or not any(k in str(e).lower() for k in ('cuda','cudnn','cublas','dll','library')): raise
            load_model('cpu')
            set_job(job,message='CUDA недоступна, распознаю на процессоре…')
            rows,lang=recognize()
        ready_job(job,segments=rows,duration=duration,detected_language=lang,message='Готово' if rows else 'Разборчивой речи не найдено.')
    except Cancelled:
        finish_failed(job,'cancelled','Обработка отменена.')
    except Exception as e:
        if job.get('_cancel') is not None and job['_cancel'].is_set():
            finish_failed(job,'cancelled','Обработка отменена.')
        else:
            log.exception('ASR processing failed')
            message=e.detail if isinstance(e,HTTPException) else str(e) if isinstance(e,ValueError) else 'Не удалось обработать видео.'
            finish_failed(job,'error',message)
    finally:
        try: audio.unlink(missing_ok=True)
        except OSError: log.warning('Could not remove temporary ClipFind audio',exc_info=True)

def allocate_job(request,name,language,key=None,raw=False):
    name=Path(name or '').name
    ext=Path(name).suffix.lower()
    if ext not in video_types: raise HTTPException(415,'Выбери MP4, MOV или WebM.')
    if language not in LANGUAGES: raise HTTPException(400,'Неизвестный язык.')
    if language=='kk-ru':
        from local_fastconformer import available
        if not available(): raise HTTPException(503,'FastConformer не установлен.')
    if key is None: key=uuid.uuid4().hex
    if not re.fullmatch('[0-9a-f]{32}',key): raise HTTPException(400,'Некорректный номер загрузки.')
    directory=request.app.state.storage/key
    with lock:
        ephemeral=[j for j in jobs.values() if not j.get('saved') and j['status'] not in TERMINAL]
        busy=any(j['status'] in ACTIVE for j in ephemeral)
        if key in jobs or len(ephemeral)>=2 or any(j['status']=='uploading' for j in ephemeral) or (busy and not raw):
            raise HTTPException(409,'Загрузка занята. Дождись завершения или освободи место в очереди.')
        terminal=[j for j in jobs.values() if j['status'] in TERMINAL and not j['directory'].exists()]
        for stale in terminal[:-12]: jobs.pop(stale['id'],None)
        directory.mkdir()
        job=jobs[key]=dict(id=key,path=directory/('video'+ext),directory=directory,status='uploading',progress=0,
                      message='Загрузка видео.',segments=[],face_times=[],face_status='idle',face_message='',
                      filename=name,language=language,saved=False,_cancel=Event())
        return job

def queue_job(request,job):
    with lock:
        check_cancel(job)
        job.update(status='queued',message='В очереди на обработку.')
        request.app.state.pool.submit(transcribe,job)
    return {'id':job['id']}

def abandon_upload(job):
    clean_failed_job(job)
    with lock: jobs.pop(job['id'],None)

@app.post('/api/uploads',status_code=202)
async def raw_upload(request:Request,filename:str,language:str='auto',upload_id:str|None=None):
    from starlette.requests import ClientDisconnect
    from starlette.concurrency import run_in_threadpool
    if request.headers.get('content-type','').split(';',1)[0].strip().lower()!='application/octet-stream':
        raise HTTPException(415,'Передай исходный видеофайл.')
    size=request.headers.get('x-file-size','')
    if not re.fullmatch('[0-9]{1,15}',size): raise HTTPException(400,'Укажи размер видео.')
    size=int(size)
    if not size: raise HTTPException(400,'Файл пуст.')
    if size>limit: raise HTTPException(413,f'Файл слишком большой. Лимит: {limit/MIB:g} МиБ.')
    if request.headers.get('content-length') and int(request.headers['content-length'])!=size:
        raise HTTPException(400,'Размер видео не совпадает с запросом.')
    require_disk(request.app.state.storage,size+WORKSPACE_RESERVE)
    job=allocate_job(request,filename,language,upload_id,raw=True)
    received=0
    next_check=0
    try:
        with job['path'].open('xb') as f:
            async for chunk in request.stream():
                check_cancel(job)
                if received+len(chunk)>size: raise HTTPException(413,'Размер видео превысил заявленный.')
                if received>=next_check:
                    require_disk(request.app.state.storage,size-received+WORKSPACE_RESERVE)
                    next_check=received+32*MIB
                if chunk:
                    await run_in_threadpool(f.write,chunk)
                    received+=len(chunk)
        if received!=size: raise HTTPException(400,'Видео загрузилось не полностью.')
        if await request.is_disconnected(): raise Cancelled
        return queue_job(request,job)
    except (Cancelled,ClientDisconnect):
        abandon_upload(job)
        raise HTTPException(409,'Загрузка отменена.')
    except OSError as exc:
        abandon_upload(job)
        raise HTTPException(507,'Не удалось записать видео: проверь свободное место.') from exc
    except BaseException:
        abandon_upload(job)
        raise

@app.post('/api/jobs',status_code=202)
async def new(request: Request,video:UploadFile=File(...),language:str=Form('auto')):
    require_disk(request.app.state.storage,(video.size or 0)+WORKSPACE_RESERVE)
    job=allocate_job(request,video.filename,language)
    try:
        await save_file(request,video,job['path'],limit)
        return queue_job(request,job)
    except BaseException:
        abandon_upload(job)
        raise

@app.post('/api/jobs/{id}/cancel',status_code=202)
def cancel_processing(id:str):
    with lock:
        job=get(id)
        if job['status']=='cancelled': return public_job(job)
        if job.get('saved') or job['status'] not in ACTIVE: raise HTTPException(409,'Обработка уже закончилась.')
        job['_cancel'].set()
        job.update(status='cancelling',message='Останавливаю обработку.')
        return public_job(job)

@app.get('/api/jobs/{id}')
def progress(id:str):
    job=get(id)
    with lock: return public_job(job)

@app.get('/api/jobs/{id}/video')
def video(id:str):
    path=get(id)['path']
    if not path.is_file(): raise HTTPException(404,'Видео недоступно.')
    return FileResponse(path,media_type=video_types[path.suffix])

def match(job,ref):
    try:
        from face_scan import scan
        set_job(job,face_status='processing',face_message='Ищу лицо в кадрах…')
        times=scan(job['path'],ref,progress=lambda p: set_job(job,face_progress=int(p)))
        set_job(job,face_times=times,face_status='ready',face_progress=100,face_message=f'Совпадений в выбранных кадрах: {len(times)}')
    except Exception as e:
        log.exception('Face processing failed')
        set_job(job,face_status='error',face_times=[],face_message=str(e) if isinstance(e,(ValueError,RuntimeError)) else 'Не удалось обработать фото.')
    finally: ref.unlink(missing_ok=True)

@app.post('/api/jobs/{id}/face',status_code=202)
async def attach_face(request:Request,id:str,image:UploadFile=File(...)):
    job=get(id)
    if not face_ready(): raise HTTPException(503,'Модели YuNet и SFace не готовы.')
    ext=Path(image.filename or '').suffix.lower()
    if ext not in {'.jpg','.jpeg','.png','.webp'}: raise HTTPException(415,'Добавь фото JPG, PNG или WebP.')
    with lock:
        if job['status']!='ready' or job['face_status'] in {'queued','processing'} or job.get('_saving'): raise HTTPException(409,'Дождись окончания обработки.')
        set_job(job,face_status='queued',face_times=[],face_progress=0,face_message='Загружаю фото…')
    ref=job['directory']/('reference'+ext)
    try: await save_file(request,image,ref,10*1024*1024)
    except BaseException:
        set_job(job,face_status='idle'); raise
    request.app.state.pool.submit(match,job,ref)
    return {'ok':True}

@app.delete('/api/jobs/{id}')
def remove(id:str):
    with lock:
        job=get(id)
        if job['status'] in ACTIVE or job['face_status'] in {'queued','processing'} or job.get('exporting') or job.get('_saving'): raise HTTPException(409,'Дождись обработки перед удалением.')
        try:
            old=job.get('_transient_directory')
            if old is not None and old.exists(): shutil.rmtree(old)
            if job['directory'].exists(): shutil.rmtree(job['directory'])
        except PermissionError: raise HTTPException(409,'Останови видео и попробуй ещё раз.')
        del jobs[id]
        from clip_search import clear_search_cache
        clear_search_cache()
    return {'ok':True}



@app.get('/api/benchmark')
def benchmark():
    import json
    out={}
    for key,name in [('face','face_benchmark_results.json'),('asr','benchmark_asr.json'),('app','benchmark_app.json'),('asr_small','benchmark_asr_small.json'),('asr_en','benchmark_asr_en.json'),('asr_fastconformer','benchmark_asr_fastconformer.json'),('asr_fastconformer_app','benchmark_asr_fastconformer_app.json'),('asr_codeswitch','benchmark_asr_codeswitch.json'),('asr_sybyrla','benchmark_asr_sybyrla_community.json')]:
        source=root/name
        if source.is_file():
            try: out[key]=json.loads(source.read_text(encoding='utf-8-sig'))
            except (OSError,ValueError): pass
    english=out.get('asr_en',{}).get('test_seconds_by_language',{}).get('en')
    if english and 'asr' in out:
        out['asr'].setdefault('test_seconds_by_language',{})['en']=english
    return out






@app.get('/api/jobs/{id}/clip')
def export_clip(id:str,start:float,end:float,request:Request):
    import math
    from starlette.background import BackgroundTask
    if request.headers.get('sec-fetch-site') in {'cross-site','same-site'}:
        raise HTTPException(403,'Скачай клип со страницы ClipFind.')
    job=get(id)
    with lock:
        if job['status']!='ready' or job.get('_saving'): raise HTTPException(409,'Дождись окончания распознавания или сохранения.')
        duration=job['duration']
        if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end <= duration+0.01):
            raise HTTPException(400,'Начало и конец должны быть внутри видео; конец должен быть позже начала.')
        end=min(duration,end)
        if end-start<0.2 or end-start>300:
            raise HTTPException(400,'Длина клипа: от 0,2 секунды до 5 минут.')
        if any(other.get('exporting') for other in jobs.values()):
            raise HTTPException(409,'Уже готовится другой клип. Попробуй через несколько секунд.')
        require_disk(request.app.state.storage,EXPORT_BUDGET+DISK_MARGIN)
        job['exporting']=True
    target=Path(request.app.state.storage)/(uuid.uuid4().hex+'.mp4')
    try:
        run(['ffmpeg','-nostdin','-hide_banner','-v','error','-ss',f'{start:.6f}','-i',str(job['path']),
             '-t',f'{end-start:.6f}','-map','0:v:0','-map','0:a:0?','-sn','-dn',
             '-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2',
             '-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
             '-c:a','aac','-b:a','160k','-movflags','+faststart','-map_metadata','-1',
             '-map_chapters','-1','-fs',str(EXPORT_BUDGET),str(target)],300)
        if not target.is_file() or target.stat().st_size<128:
            raise OSError('FFmpeg produced no usable output')
        actual=float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(target)],20))
        if not math.isfinite(actual) or actual+0.2<end-start:
            raise OSError('FFmpeg output was truncated or the export size cap was reached')
    except subprocess.TimeoutExpired:
        target.unlink(missing_ok=True)
        raise HTTPException(504,'Клип не успел сохраниться. Попробуй выбрать более короткий фрагмент.')
    except (OSError,ValueError,subprocess.CalledProcessError):
        target.unlink(missing_ok=True)
        log.exception('Clip export failed')
        raise HTTPException(422,'Не удалось вырезать клип. Попробуй MP4 с дорожкой видео.')
    finally:
        set_job(job,exporting=False)
    return FileResponse(target,media_type='video/mp4',filename='ClipFind-clip.mp4',background=BackgroundTask(target.unlink,missing_ok=True))




def project_home():
    return Path(os.getenv('CLIPFIND_PROJECTS_DIR') or (Path(os.getenv('LOCALAPPDATA',Path.home()))/'ClipFind'/'Projects')).expanduser().resolve()

def now_iso():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()

SAVE_KEYS=('id','filename','language','detected_language','asr_model','duration','segments','saved_at','updated_at')

def write_project(path, job):
    import json
    output={k:job.get(k) for k in SAVE_KEYS}
    output['video']=job['path'].name
    output['schema']=1
    draft=path/'project.json.next'
    with draft.open('w',encoding='utf-8') as f:
        json.dump(output,f,ensure_ascii=False,allow_nan=False,separators=(',',':'))
        f.flush()
        os.fsync(f.fileno())
    os.replace(draft,path/'project.json')

def restore_projects(base):
    import json,re,math
    for directory in base.iterdir():
        if directory.is_symlink() or directory.is_junction() or not directory.is_dir() or directory.resolve().parent!=base or not re.fullmatch('[0-9a-f]{32}',directory.name):
            continue
        meta=directory/'project.json'
        if not meta.is_file() or meta.is_symlink():continue
        try:
            doc=json.loads(meta.read_text(encoding='utf-8'))
            if doc['schema']!=1 or doc['id']!=directory.name:continue
            if doc['video'] not in {'video'+ext for ext in video_types}:continue
            media=directory/doc['video']
            if not media.is_file() or media.is_symlink():continue
            dur=float(doc['duration'])
            if not math.isfinite(dur) or not 0<dur<=7200:continue
            segs=doc['segments']
            if not isinstance(segs,list) or len(segs)>100000:continue
            for row in segs:
                if not isinstance(row['text'],str) or not 0<=row['start']<=row['end']<=dur+.01:
                    raise ValueError('invalid segment')
            clean={k:doc.get(k) for k in SAVE_KEYS}
            clean.update(path=media,directory=directory,status='ready',saved=True,progress=100,message='Открыт сохранённый проект.',face_times=[],face_status='idle',face_message='')
            jobs[clean['id']]=clean
        except (OSError,ValueError,TypeError,KeyError,OverflowError):
            log.warning('Skipping unreadable local ClipFind project')

def public_job(job):
    return {k:v for k,v in job.items() if k not in {'path','directory','_transient_directory'} and not k.startswith('_')}

@app.get('/api/projects')
def saved_projects():
    visible=('id','filename','duration','language','detected_language','saved_at','updated_at')
    with lock:
        return {'projects':[{k:j.get(k) for k in visible} for j in sorted(jobs.values(),key=lambda item:item.get('updated_at') or '',reverse=True) if j.get('saved')]}

@app.post('/api/jobs/{id}/save')
def save_project(id:str, request:Request):
    job=get(id)
    with lock:
        if job['status']!='ready' or job['face_status'] in {'queued','processing'} or job.get('exporting') or job.get('_saving'):
            raise HTTPException(409,'Дождись окончания обработки.')
        if job.get('saved'):return public_job(job)
        orig=job['directory']
        source=job['path']
        dest=request.app.state.projects/id
        if dest.exists():raise HTTPException(409,'Такой проект уже есть на диске.')
        job['_saving']=True
    tmp=request.app.state.projects/(id+'.pending')
    dest_created=False
    tmp_created=False
    try:
        if shutil.disk_usage(request.app.state.projects).free < source.stat().st_size+100*1024*1024:
            raise HTTPException(507,'На диске мало места для сохранения копии видео.')
        tmp.mkdir()
        tmp_created=True
        newfile=tmp/source.name
        shutil.copyfile(source,newfile)
        stamp=now_iso()
        snapshot=dict(job,path=newfile,saved_at=stamp,updated_at=stamp)
        write_project(tmp,snapshot)
        os.replace(tmp,dest)
        dest_created=True
        with lock:
            job.update(directory=dest,path=dest/source.name,saved=True,saved_at=stamp,updated_at=stamp)
            try: shutil.rmtree(orig)
            except OSError:job['_transient_directory']=orig
            return public_job(job)
    except HTTPException:raise
    except OSError:
        log.exception('Local project save failed')
        raise HTTPException(500,'Не удалось сохранить проект на диск. Проверь свободное место и права доступа.')
    finally:
        if tmp_created and not dest_created and tmp.exists() and not tmp.is_symlink() and not tmp.is_junction():
            try: shutil.rmtree(tmp)
            except OSError:log.warning('Could not remove incomplete save',exc_info=True)
        with lock:job.pop('_saving',None)

from pydantic import BaseModel, Field

class TranscriptEdit(BaseModel):
    text: str = Field(...,min_length=1,max_length=4000)

@app.patch('/api/jobs/{id}/segments/{index}')
def edit_segment(id:str,index:int,payload:TranscriptEdit):
    text=payload.text.strip()
    if not text:raise HTTPException(400,'Реплика не может быть пустой.')
    job=get(id)
    with lock:
        if job['status']!='ready' or job.get('_saving'):raise HTTPException(409,'Дождись окончания обработки.')
        if not 0<=index<len(job['segments']):raise HTTPException(404,'Реплика не найдена.')
        rows=list(job['segments'])
        rows[index]=dict(rows[index],text=text)
        stamp=now_iso()
        if job.get('saved'):
            try: write_project(job['directory'],dict(job,segments=rows,updated_at=stamp))
            except OSError:raise HTTPException(500,'Не удалось сохранить исправление.')
            try: (job['directory']/'semantic-index.npz').unlink(missing_ok=True)
            except OSError: pass
        job.update(segments=rows,updated_at=stamp)
        from clip_search import clear_search_cache
        clear_search_cache()
        return public_job(job)






class TranscriptQuery(BaseModel):
    query: str=Field(...,min_length=1,max_length=400)
    mode: str='forms'
    limit: int=Field(20,ge=1,le=50)

@app.post('/api/jobs/{id}/search')
def search_project(id:str, payload:TranscriptQuery):
    if payload.mode not in {'exact','forms','semantic'}:raise HTTPException(400,'Выбери способ поиска.')
    query=payload.query.strip()
    if not query:raise HTTPException(400,'Введи слово или фразу.')
    job=get(id)
    with lock:
        if job['status']!='ready':raise HTTPException(409,'Сначала распознай речь.')
        rows=job['segments']
        lang=job.get('detected_language') or job.get('language') or 'auto'
        index_file=job['directory']/'semantic-index.npz' if job.get('saved') and payload.mode=='semantic' else None
    from clip_search import search,semantic_ready
    if payload.mode=='semantic' and not semantic_ready():raise HTTPException(503,'Локальная модель поиска по смыслу не установлена.')
    try:
        results=search(rows,query,payload.mode,lang,payload.limit,index_file=index_file)
    except ValueError:
        raise HTTPException(400,'Сократи запрос до 50 слов.')
    except (RuntimeError,OSError):
        log.exception('Local transcript search failed')
        raise HTTPException(503,'Не удалось выполнить поиск. Попробуй поиск по словам.')
    return {'matches':results,'mode':payload.mode}




