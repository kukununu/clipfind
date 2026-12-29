"use strict";
const $=id=>document.getElementById(id), ui=Object.fromEntries(Array.from(document.querySelectorAll("[id]"),el=>[el.id,el]));
const LANGS={auto:["Авто (один язык)","авто"],kk:["Қазақша","казахский"],ru:["Русский","русский"],en:["English","английский"],"kk-ru":["Қазақша + русский (бета)","казахский + русский"]};
for(const [code,[label]] of Object.entries(LANGS)){const option=document.createElement("option");option.value=code;option.textContent=label;if(code==="kk-ru")option.hidden=option.disabled=true;ui.language.append(option)}
function languageName(code){if(!code)return "";try{return LANGS[code]?.[1]||new Intl.DisplayNames(["ru"],{type:"language",fallback:"code"}).of(code)}catch{return String(code)}}
const DEFAULT_UPLOAD_LIMIT=4*1024**3;
const state={uploadLimit:DEFAULT_UPLOAD_LIMIT,xhr:null,canceling:false,id:null,job:null,file:null,ref:null,uploading:false,facePosting:false,asr:null,face:null,timer:null,seq:0,limit:80,url:null,active:null,projects:[],projectSeq:0,projectBusy:false,semantic:false,mixedBeta:false,searchTimer:null,searchController:null,remote:null};
const statusText={cancelling:"Останавливаем обработку…",cancelled:"Обработка отменена. Уберите файл, чтобы выбрать другой.",queued:"Видео в очереди.",processing:"Распознаём речь. Обычно длинные записи обрабатываются дольше.",ready:"Готово. Введи слово или фразу справа.",error:"Не удалось распознать речь."};
async function api(path,options){const res=await fetch(path,{cache:"no-store",...options});if(res.status===204)return {};let data;try{data=await res.json()}catch{throw new Error("Сервис не ответил. Проверь, запущен ли ClipFind.")}if(!res.ok){throw new Error(typeof data.detail==="string"?data.detail:"Не удалось выполнить действие.")}return data}
function message(el,txt,error=false){el.hidden=!txt;el.textContent=txt||"";el.dataset.error=String(error)}
function fmt(seconds){seconds=Math.max(0,Math.floor(seconds||0));let h=Math.floor(seconds/3600),m=Math.floor(seconds/60)%60,s=seconds%60;return (h?h+":"+String(m).padStart(2,"0"):String(m).padStart(2,"0"))+":"+String(s).padStart(2,"0")}
function ruler(){const el=ui.player;ui.time.textContent=fmt(el.currentTime);ui.duration.textContent=Number.isFinite(el.duration)?fmt(el.duration):"—:—";ui.needle.style.left=(el.duration?Math.min(100,el.currentTime/el.duration*100):0)+"%"}
for(const event of ["timeupdate","loadedmetadata","durationchange","emptied"])ui.player.addEventListener(event,ruler);
function source(url){if(state.url){URL.revokeObjectURL(state.url);state.url=null}if(url){ui.player.src=url;ui.player.hidden=false;ui.drop.hidden=true}else{ui.player.removeAttribute("src");ui.player.load();ui.player.hidden=true;ui.drop.hidden=false}ruler()}
function remembered(val){try{if(val)sessionStorage.setItem("clipfind:job",val);else sessionStorage.removeItem("clipfind:job")}catch{}}
function schedule(){clearTimeout(state.timer);state.timer=setTimeout(poll,1000)}
function busy(s){return s==="queued"||s==="processing"||s==="cancelling"}
function setUploadLimit(value){
 state.uploadLimit=Number.isSafeInteger(value)&&value>0?value:DEFAULT_UPLOAD_LIMIT;
 const gib=state.uploadLimit/1024**3,mib=state.uploadLimit/1024**2;
 const format=new Intl.NumberFormat("ru-RU",{maximumFractionDigits:2});
 ui["upload-limit"].textContent="До "+format.format(gib>=1?gib:mib)+(gib>=1?" ГиБ":" МиБ");
}
function validSize(file){
 if(!file.size){message(ui.status,"Этот файл пустой.",true);return false}
 if(file.size>state.uploadLimit){message(ui.status,"Файл больше допустимого размера. "+ui["upload-limit"].textContent+".",true);return false}
 return true;
}
function controls(){const job=state.job, blocked=state.uploading||!!state.id;
 ui.start.disabled=state.projectBusy||!state.file||blocked||state.asr===false;
 ui.pick.disabled=state.projectBusy||blocked;
 ui.language.disabled=blocked;
 const cancelJob=busy(job?.status);
 ui["cancel-job"].hidden=!state.uploading&&!cancelJob;
 ui["cancel-job"].disabled=job?.status==="cancelling"||state.canceling||state.uploading&&!state.xhr&&!cancelJob;
 ui["cancel-job"].textContent=job?.status==="cancelling"||state.canceling?"Отменяем…":state.uploading?"Отменить загрузку":"Отменить обработку";
 ui.remove.hidden=!!job?.saved||state.uploading||!state.file&&!state.id;
 ui["save-project"].hidden=job?.status!=="ready"||!!job.saved;
 ui["save-project"].disabled=projectBusy();
 ui["close-project"].hidden=!job?.saved;
 ui["close-project"].disabled=projectBusy();
 updateProjectControls();
 ui.remove.disabled=state.projectBusy||state.uploading||busy(job?.status)||busy(job?.face_status)||state.facePosting;
 const faceReady=!state.projectBusy&&job?.status==="ready"&&state.face!==false&&ui.consent.checked&&!state.facePosting&&!busy(job?.face_status);
 ui["face-pick"].disabled=!faceReady;
 ui["face-start"].disabled=!faceReady||!state.ref;
 ui.search.disabled=job?.status!=="ready"||!(job.segments?.length);
 ui["search-mode"].disabled=ui.search.disabled;
 const sem=ui["search-mode"].querySelector('option[value="semantic"]');sem.hidden=sem.disabled=!state.semantic;
 const mixed=ui.language.querySelector('option[value="kk-ru"]');mixed.hidden=mixed.disabled=!state.mixedBeta;
 if(!state.semantic&&ui["search-mode"].value==="semantic")ui["search-mode"].value="exact";
 if(!state.mixedBeta&&ui.language.value==="kk-ru")ui.language.value="auto";
 ui["filter-wrap"].hidden=job?.face_status!=="ready";
 ui.filter.disabled=job?.face_status!=="ready";
}
function choose(file){if(!file||state.id||state.uploading||state.projectBusy)return;if(!/\.mp4$/i.test(file.name)){message(ui.status,"Выбери файл с расширением .mp4.",true);return}
 if(!validSize(file))return;
 state.file=file;ui.filename.textContent=file.name;ui.media.textContent="MP4";source(URL.createObjectURL(file));state.url=ui.player.src;message(ui.status,"Файл выбран. Нажми «Распознать речь».");controls();ui.start.scrollIntoView({block:"nearest"});ui.start.focus({preventScroll:true})
}
ui.pick.addEventListener("click",()=>ui.video.click());
ui.video.addEventListener("change",()=>choose(ui.video.files[0]));
for(const name of ["dragover","dragleave","drop"])ui.stage.addEventListener(name,e=>{e.preventDefault();if(name==="dragover"&&!state.id)ui.stage.classList.add("drag");else ui.stage.classList.remove("drag");if(name==="drop")choose(e.dataTransfer.files[0])});
function uploadVideo(file,language){
 return new Promise((resolve,reject)=>{
  const xhr=new XMLHttpRequest();
  const uploadId=crypto.randomUUID().replaceAll("-","");
  xhr.clipfindUploadId=uploadId;
  const params=new URLSearchParams({filename:file.name,language,upload_id:uploadId});
  xhr.open("POST","/api/uploads?"+params);
  xhr.setRequestHeader("Content-Type","application/octet-stream");
  xhr.setRequestHeader("X-File-Size",String(file.size));
  xhr.responseType="json";
  xhr.upload.addEventListener("progress",event=>{
   if(state.xhr!==xhr)return;
   const percentage=Math.min(100,Math.floor(event.loaded*100/file.size));
   ui.progress.value=percentage;ui.percent.textContent=percentage+"%";
   if(percentage===100)message(ui.status,"Видео передано. Ждём ответа ClipFind…");
  });
  xhr.addEventListener("load",()=>{
   const result=xhr.response;
   if(xhr.status>=200&&xhr.status<300&&result?.id){resolve(result);return}
   reject(new Error(typeof result?.detail==="string"?result.detail:xhr.status===413?"Файл больше допустимого размера.":"ClipFind не принял видео. Попробуйте снова."));
  });
  xhr.addEventListener("abort",()=>reject(new DOMException("Отменено","AbortError")));
  xhr.addEventListener("error",()=>reject(new Error("Связь оборвалась. Попробуйте загрузить видео снова.")));
  state.xhr=xhr;controls();xhr.send(file);
 });
}
ui.upload.addEventListener("submit",async e=>{
 e.preventDefault();
 if(!state.file||state.id||state.uploading||!validSize(state.file))return;
 state.uploading=true;ui["progress-box"].hidden=false;
 ui.progress.setAttribute("aria-label","Ход загрузки");
 ui.progress.value=0;ui.percent.textContent="0%";
 message(ui.status,"Загружаем видео…");
 try{
  const response=await uploadVideo(state.file,ui.language.value);
  state.id=response.id;remembered(state.id);state.job={status:"queued"};state.file=null;
  state.uploading=false;state.xhr=null;controls();await poll();
 }catch(err){
  ui["progress-box"].hidden=true;
  message(ui.status,err.name==="AbortError"?"Загрузка отменена. Можно попробовать снова.":err.message,err.name!=="AbortError");
 }finally{state.uploading=false;state.xhr=null;controls()}
});
ui["cancel-job"].addEventListener("click",async()=>{
 if(state.xhr){
  const uploadId=state.xhr.clipfindUploadId;
  state.xhr.abort();
  if(uploadId)api("/api/jobs/"+encodeURIComponent(uploadId)+"/cancel",{method:"POST"}).catch(()=>{});
  return
 }
 if(!state.id||!busy(state.job?.status)||state.job?.status==="cancelling"||state.canceling)return;
 const id=state.id;state.canceling=true;controls();
 try{const job=await api("/api/jobs/"+encodeURIComponent(id)+"/cancel",{method:"POST"});if(state.id===id){if(job?.status){state.job=job;state.seq++;controls()}await poll()}}
 catch(err){if(state.id===id)message(ui.status,err.message,true)}
 finally{state.canceling=false;controls()}
});
async function poll(){if(!state.id)return;const id=state.id,token=++state.seq;try{const job=await api("/api/jobs/"+encodeURIComponent(id));if(id!==state.id||token!==state.seq)return;const was=state.job;state.job=job;
  if(job.filename)ui.filename.textContent=job.filename;
  const detected=job.status==="ready"?languageName(job.detected_language):"";
  const extension=job.filename?.split(".").pop()?.toUpperCase()||"MP4";
  ui.media.textContent=detected?extension+" · "+detected:extension;
  message(ui["asr-model"],typeof job.asr_model==="string"&&job.asr_model?"Модель: "+job.asr_model:"");
  ui["progress-box"].hidden=!busy(job.status);
  ui.progress.setAttribute("aria-label","Ход обработки");
  ui.progress.value=Math.max(0,Math.min(100,Number(job.progress)||0));ui.percent.textContent=ui.progress.value+"%";
  message(ui.status,job.message||statusText[job.status]||"",job.status==="error");
  if(job.status!=="ready")message(ui["face-status"],"Сначала добавь и обработай видео.");
  else if(state.face===false)message(ui["face-status"],"Модели поиска лица пока не подключены.");
  else if(busy(job.face_status))message(ui["face-status"],job.face_message||"Ищем лицо в кадрах…");
  else if(job.face_status==="ready")message(ui["face-status"],job.face_message||((job.face_times?.length||0)+" кадров с совпадением."));
  else if(job.face_status==="error")message(ui["face-status"],job.face_message||"Не удалось обработать фото.",true);
  else message(ui["face-status"],"Выбери лицо для поиска в кадре.");
  if(job.face_status!=="ready")ui.filter.checked=false;controls();
  if(was?.status!==job.status||was?.face_status!==job.face_status)render();
  if(busy(job.status)||busy(job.face_status)||job.face_status==="idle"&&state.facePosting)schedule()
 }catch(err){if(state.id!==id)return;message(ui.status,err.message,true);schedule()}}
ui.remove.addEventListener("click",async()=>{if(state.job?.saved||projectBusy())return;if(state.id){if(!confirm("Удалить видео и его расшифровку из ClipFind? Исходный файл останется на компьютере."))return;try{await api("/api/jobs/"+encodeURIComponent(state.id),{method:"DELETE"})}catch(err){message(ui.status,err.message,true);return}}
 clearTimeout(state.timer);state.seq++;Object.assign(state,{id:null,job:null,file:null,ref:null,limit:80,active:null});remembered(null);source(null);clearRemote();message(ui["asr-model"],"");ui.video.value="";ui.reference.value="";ui.search.value="";ui.filter.checked=false;ui.consent.checked=false;ui.filename.textContent="Видео не выбрано";ui.media.textContent="НЕТ ФАЙЛА";ui["reference-name"].textContent="";ui["progress-box"].hidden=true;message(ui.status,"");message(ui["face-status"],"Сначала добавь и обработай видео.");controls();render();ui.pick.focus()});
ui.consent.addEventListener("change",controls);ui["face-pick"].addEventListener("click",()=>ui.reference.click());
ui.reference.addEventListener("change",()=>{state.ref=ui.reference.files[0]||null;ui["reference-name"].textContent=state.ref?.name||"";controls()});
ui["face-form"].addEventListener("submit",async e=>{e.preventDefault();if(ui["face-start"].disabled||!state.ref||!state.id)return;state.facePosting=true;controls();const data=new FormData();data.append("image",state.ref);message(ui["face-status"],"Добавляем фото…");
 try{await api("/api/jobs/"+encodeURIComponent(state.id)+"/face",{method:"POST",body:data});state.job.face_status="queued";ui.filter.checked=false;await poll();if(busy(state.job?.face_status))schedule()}catch(err){message(ui["face-status"],err.message,true)}finally{state.facePosting=false;controls()}});
const normalize=s=>s.normalize("NFKC").toLocaleLowerCase((state.job?.detected_language||state.job?.language)==="tr"?"tr":"und").replaceAll("ё","е").replace(/[^\p{L}\p{N}]+/gu," ").trim();
const words=s=>normalize(s).split(/\s+/).filter(Boolean);
function matchScore(s,q){if(!q)return 1;const n=" "+normalize(s)+" ", terms=words(q);if(!terms.length)return 1;if(n.includes(" "+terms.join(" ")+" "))return 3;return terms.every(t=>n.includes(" "+t+" "))?2:0}
function marked(el,txt,q){const terms=words(q);for(const part of txt.split(/([\p{L}\p{N}]+)/gu)){const n=normalize(part);if(n&&terms.includes(n)){const mark=document.createElement("mark");mark.textContent=part;el.append(mark)}else el.append(document.createTextNode(part))}}
function fragments(n){const x=n%100,y=n%10;return n+" "+(x>=11&&x<=14?"ФРАГМЕНТОВ":y===1?"ФРАГМЕНТ":y>=2&&y<=4?"ФРАГМЕНТА":"ФРАГМЕНТОВ")}
function setEmpty(title,text){ui["empty-title"].textContent=title;ui["empty-text"].textContent=text;ui.empty.hidden=false}

const SEARCH_HINT={exact:"Слова в исходной форме. Фраза целиком — выше в списке.",forms:"Ищет слова и их формы.",semantic:"Ищет близкие по смыслу фрагменты, даже без совпадения слов."};
function clearRemote(){
 clearTimeout(state.searchTimer);
 if(state.searchController)state.searchController.abort();
 state.searchController=null;state.remote=null;
}
function requestSearch(){
 clearRemote();state.limit=80;
 const id=state.id,mode=ui["search-mode"].value||"exact",query=ui.search.value.trim();
 if(!id||state.job?.status!=="ready"||!query||mode==="exact"){render();return}
 if(mode==="semantic"&&!state.semantic){render();return}
 const ctrl=new AbortController(),remote={id,mode,query,status:"waiting",matches:new Map()};
 state.searchController=ctrl;state.remote=remote;
 state.searchTimer=setTimeout(async()=>{
  try{
   const payload=await api("/api/jobs/"+encodeURIComponent(id)+"/search",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({query,mode,limit:20}),signal:ctrl.signal});
   if(state.remote!==remote||ctrl.signal.aborted)return;
   if(payload.mode!==mode||!Array.isArray(payload.matches))throw new Error("ClipFind вернул результат в другом режиме.");
   const matches=new Map();
   for(const item of payload.matches){
    if(Number.isInteger(item?.index)&&item.index>=0&&Number.isFinite(item.score)&&!matches.has(item.index))matches.set(item.index,{score:item.score,rank:matches.size})
   }
   remote.status="ready";remote.matches=matches;
  }catch(err){
   if(state.remote!==remote||ctrl.signal.aborted)return;
   remote.status="error";remote.error=err.message||"Не удалось выполнить поиск.";
  }finally{
   if(state.remote===remote&&!ctrl.signal.aborted){state.searchController=null;render()}
  }
 },220);
 render();
}
function render(){const segs=Array.isArray(state.job?.segments)?state.job.segments:[], q=ui.search.value.trim(), times=Array.isArray(state.job?.face_times)?state.job.face_times:[];
 const mode=ui["search-mode"].value||"exact", usingRemote=!!q&&mode!=="exact";
 const remote=usingRemote&&state.remote?.id===state.id&&state.remote?.mode===mode&&state.remote?.query===q?state.remote:null;
 let hint=!ui.search.disabled?SEARCH_HINT[mode]||"":"";
 if(remote?.status==="error")hint=remote.error+" Можно вручную выбрать «Точно».";
 else if(usingRemote&&ui.filter.checked)hint+=" Фильтр лица применяется к первым 20 результатам поиска.";
 message(ui["search-help"],hint,remote?.status==="error");
 let rows=segs.map((s,index)=>({s,index})).filter(({s})=>Number.isFinite(s?.start)&&Number.isFinite(s.end)&&typeof s.text==="string"&&s.text.trim()).map(({s,index})=>({s,index,score:usingRemote?0:matchScore(s.text,q),hit:remote?.matches.get(index),inFrame:times.some(t=>t>=s.start-1.5&&t<=s.end+1.5)})).filter(r=>(usingRemote?r.hit:!!r.score)&&(!ui.filter.checked||r.inFrame)).sort((a,b)=>usingRemote?a.hit.rank-b.hit.rank:b.score-a.score||a.s.start-b.s.start);
 ui.count.textContent=fragments(rows.length);ui.results.replaceChildren();ui.empty.hidden=!!rows.length;ui.more.hidden=rows.length<=state.limit;
 if(!rows.length){if(state.job?.status==="ready"){if(usingRemote&&remote?.status==="waiting")setEmpty("Ищем фрагменты","Результаты появятся здесь.");else if(usingRemote&&remote?.status==="error")setEmpty("Поиск не выполнен","Выбери «Точно» или попробуй снова.");else if(q||ui.filter.checked)setEmpty("Ничего не найдено",ui.filter.checked?"Попробуй убрать фильтр по лицу или измени запрос.":"Попробуй другое слово или короткую фразу.");else setEmpty("Нет распознанных реплик","Попробуй видео с более чёткой речью.")}else if(busy(state.job?.status))setEmpty("Расшифровка готовится","Когда обработка закончится, здесь появятся фразы.");else setEmpty("Расшифровки пока нет","После распознавания здесь появятся фразы с таймкодами.");return}
 const group=document.createDocumentFragment();for(const row of rows.slice(0,state.limit)){
  const {s}=row,b=document.createElement("button"),t=document.createElement("time"),body=document.createElement("span"),arrow=document.createElement("span");
  b.className="result";b.type="button";b.setAttribute("aria-label",fmt(s.start)+" "+s.text);b.setAttribute("aria-current",String(state.active===s.start));t.textContent=fmt(s.start);marked(body,s.text,q);
  if(row.inFrame&&state.job?.face_status==="ready"){const tag=document.createElement("small");tag.textContent="Лицо найдено рядом с фрагментом";body.append(tag)}
  arrow.textContent="↗";arrow.setAttribute("aria-hidden","true");b.append(t,body,arrow);b.addEventListener("click",()=>{try{ui.player.currentTime=s.start}catch{message(ui.status,"Не удалось открыть таймкод. Проверь, воспроизводится ли видео.",true);return}state.active=s.start;ui.results.querySelectorAll("[aria-current=true]").forEach(x=>x.setAttribute("aria-current","false"));b.setAttribute("aria-current","true");if(window.matchMedia("(max-width: 680px)").matches)ui.player.scrollIntoView({block:"nearest"});ui.player.play().catch(()=>{})});const wrap=document.createElement("div"),cut=document.createElement("button");wrap.className="result-row";cut.type="button";cut.className="secondary cut";cut.textContent="Вырезать";cut.setAttribute("aria-label","Вырезать фрагмент с "+fmt(s.start));cut.addEventListener("click",()=>openClip(s));const tools=document.createElement("div"),edit=document.createElement("button");tools.className="result-tools";edit.type="button";edit.className="secondary";edit.textContent="Править";edit.setAttribute("aria-label","Исправить реплику с "+fmt(s.start));edit.addEventListener("click",()=>openEdit(row.index,s));tools.append(edit,cut);wrap.append(b,tools);group.append(wrap)
 }ui.results.append(group)
}
ui.search.addEventListener("input",requestSearch);ui["search-mode"].addEventListener("change",requestSearch);ui.filter.addEventListener("change",()=>{state.limit=80;render()});ui.more.addEventListener("click",()=>{state.limit+=80;render()});
document.addEventListener("keydown",e=>{if(e.key==="/"&&!ui.search.disabled&&!e.altKey&&!e.metaKey&&!e.ctrlKey&&!e.target.closest("input, textarea, select, [contenteditable]")){e.preventDefault();ui.search.focus()}});
setUploadLimit(DEFAULT_UPLOAD_LIMIT);
(async()=>{try{const info=await api("/api/status");setUploadLimit(info.upload_limit_bytes);state.asr=info.asr;state.face=info.face;state.semantic=info.semantic===true;state.mixedBeta=info.mixed_beta===true;controls();if(info.asr===false)message(ui.status,"Модель речи не подключена. Проверь запуск ClipFind.",true)}catch(err){message(ui.status,err.message,true)}let id;try{id=sessionStorage.getItem("clipfind:job")}catch{}if(id&&/^[a-z0-9_-]{1,100}$/i.test(id)){try{const job=await api("/api/jobs/"+encodeURIComponent(id));state.id=id;ui.filename.textContent=job.filename||"Сохранённое видео";ui.media.textContent="MP4";source("/api/jobs/"+encodeURIComponent(id)+"/video");await poll();renderProjects()}catch{remembered(null)}}controls()})();

(async()=>{try{
 const data=await api("/api/benchmark"), face=data?.face, run=face?.overall;
 if(!run||![run.tp,run.positive,run.fp,run.negative,face.seconds_of_video].every(Number.isFinite))return;
 ui["quality-result"].textContent=run.tp+" из "+run.positive+" кадров с нужным лицом найдено · "+run.fp+" ложных совпадений из "+run.negative+" кадров без него.";
 ui["quality-caveat"].textContent="Проверка на тестовом ролике: "+new Intl.NumberFormat("ru-RU",{maximumFractionDigits:1}).format(face.seconds_of_video)+" сек. в синтетических условиях. Точность ваших видео может отличаться.";
 ui.quality.hidden=false;
}catch{}})();

(async()=>{try{
 const d=await api("/api/benchmark"), by={...(d?.asr?.test_seconds_by_language??d?.test_seconds_by_language??{}),...(d?.asr_en?.test_seconds_by_language??{})};
 const rows=Object.entries(by||{}).filter(([,v])=>Number.isFinite(v?.summary?.clips)&&v.summary.clips>0&&Number.isFinite(v.summary.wer));
 if(!rows.length)return;
 const f=new Intl.NumberFormat("ru-RU",{style:"percent",maximumFractionDigits:1}), count=new Intl.NumberFormat("ru-RU");
 const results=rows.map(([code,{summary:row}])=>languageName(code)+": "+f.format(row.wer)+" (записей: "+count.format(row.clips)+")");
 const fc=d?.asr_fastconformer_app?.test_seconds_by_language?.kk?.summary;
 const add=Number.isFinite(fc?.wer)&&Number.isFinite(fc?.clips)?" FastConformer в приложении (казахский, пропуск тишины): "+f.format(fc.wer)+" (записей: "+count.format(fc.clips)+").":"";
 ui["quality-asr"].textContent="Whisper Turbo, доля ошибок в словах (WER): "+results.join(" · ")+"."+add+" Проверено на публичных записях чтения FLEURS, не на интервью.";
 ui["quality-asr"].hidden=false;ui.quality.hidden=false;
}catch{}})();

function formatInput(seconds){const ms=Math.max(0,Math.round(seconds*1000)),whole=Math.floor(ms/1000),fractional=ms%1000;return fmt(whole)+(fractional?"."+String(fractional).padStart(3,"0").replace(/0+$/,""):"")}
function parseInput(value){
 const txt=value.trim().replace(",",".");
 if(/^\d+(?:\.\d+)?$/.test(txt))return Number(txt);
 const parts=txt.split(":");if(parts.length<2||parts.length>3||!parts.slice(0,-1).every(v=>/^\d+$/.test(v))||!/^\d{1,2}(?:\.\d+)?$/.test(parts.at(-1)))return NaN;
 const n=parts.map(Number);if(n.at(-1)>=60||n.length===3&&n[1]>=60)return NaN;
 return n.reduce((acc,v)=>acc*60+v,0)
}
let clipOwner=null,clipBusy=false;
function openClip(segment){
 if(!state.id||!state.job||state.job.status!=="ready")return;
 clipOwner=state.id;ui["clip-start"].value=formatInput(segment.start);ui["clip-end"].value=formatInput(segment.end);
 ui["clip-quote"].textContent=segment.text;
 message(ui["clip-status"],"");ui["clip-dialog"].showModal();
}
function closeClip(){if(clipBusy)return;ui["clip-dialog"].close();clipOwner=null}
ui["clip-close"].addEventListener("click",closeClip);
ui["clip-cancel"].addEventListener("click",closeClip);
ui["clip-dialog"].addEventListener("cancel",e=>{e.preventDefault();closeClip()});
ui["clip-form"].addEventListener("submit",async e=>{
 e.preventDefault();const owner=clipOwner;
 if(clipBusy||!owner||owner!==state.id)return;
 const start=parseInput(ui["clip-start"].value),requestedEnd=parseInput(ui["clip-end"].value),duration=Number(state.job.duration)||ui.player.duration;
 if(!Number.isFinite(start)||!Number.isFinite(requestedEnd)){message(ui["clip-status"],"Используй секунды или формат 00:15.5.",true);return}
 const end=Number.isFinite(duration)?Math.min(requestedEnd,duration):requestedEnd;
 if(start<0||end-start<0.2-1e-9||end-start>300||Number.isFinite(duration)&&requestedEnd>duration+0.01){message(ui["clip-status"],"Выбери отрезок от 0,2 секунды до 5 минут в пределах видео.",true);return}
 const disabled=["clip-start","clip-end","clip-close","clip-cancel","clip-download"].map(id=>ui[id]);
 clipBusy=true;disabled.forEach(el=>el.disabled=true);message(ui["clip-status"],"Готовим MP4. Исходное видео останется без изменений.");
 try{
  const params=new URLSearchParams({start:String(start),end:String(end)});
  const res=await fetch("/api/jobs/"+encodeURIComponent(owner)+"/clip?"+params,{cache:"no-store"});
  if(!res.ok){let base="Не удалось вырезать фрагмент.";try{const error=await res.json();if(typeof error.detail==="string")base=error.detail}catch{}throw new Error(base)}
  if(!(res.headers.get("content-type")||"").includes("video/mp4"))throw new Error("ClipFind не вернул файл MP4.");
  const blob=await res.blob();if(!blob.size)throw new Error("Получен пустой файл.");
  const url=URL.createObjectURL(blob),a=document.createElement("a");a.href=url;a.download="ClipFind-clip.mp4";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
  message(ui["clip-status"],"MP4 отправлен в загрузки браузера.");
 }catch(err){message(ui["clip-status"],err.message,true)}
 finally{clipBusy=false;disabled.forEach(el=>el.disabled=false)}
});

function resetWorkspace(){
 clearTimeout(state.timer);state.seq++;
 Object.assign(state,{id:null,job:null,file:null,ref:null,limit:80,active:null});remembered(null);source(null);clearRemote();message(ui["asr-model"],"");
 ui.video.value="";ui.reference.value="";ui.search.value="";ui.filter.checked=false;ui.consent.checked=false;ui.filename.textContent="Видео не выбрано";ui.media.textContent="НЕТ ФАЙЛА";ui["reference-name"].textContent="";ui["progress-box"].hidden=true;
 message(ui.status,"");message(ui["face-status"],"Сначала добавь и обработай видео.");controls();render();
}
function projectBusy(){
 return state.projectBusy||state.uploading||state.facePosting||busy(state.job?.status)||busy(state.job?.face_status);
}
function updateProjectControls(){
 const disabled=projectBusy();
 for(const el of ui["project-list"].querySelectorAll("button"))el.disabled=disabled||el.dataset.open===state.id;
}
function renderProjects(){
 ui["project-count"].textContent=String(state.projects.length);
 ui["project-list"].replaceChildren();
 for(const p of state.projects){
  const row=document.createElement("div"),details=document.createElement("div"),title=document.createElement("strong"),sub=document.createElement("span"),open=document.createElement("button"),del=document.createElement("button");
  row.className="project-row";title.textContent=p.filename||"Видео без названия";sub.className="quiet";
  const meta=[Number.isFinite(p.duration)?fmt(p.duration):"",languageName(p.detected_language||p.language)];
  const date=new Date(p.updated_at||p.saved_at);if(Number.isFinite(date.getTime()))meta.push(date.toLocaleDateString("ru-RU"));
  sub.textContent=meta.filter(Boolean).join(" · ");details.append(title,sub);
  open.type=del.type="button";open.className="secondary";del.className="secondary delete-project";
  open.textContent=p.id===state.id?"Открыт":"Открыть";open.dataset.open=p.id;
  open.setAttribute("aria-label","Открыть проект "+title.textContent);del.textContent="Удалить";
  del.setAttribute("aria-label","Удалить сохранённый проект "+title.textContent);
  open.addEventListener("click",()=>openProject(p.id));del.addEventListener("click",()=>deleteProject(p.id,title.textContent));
  row.append(details,open,del);ui["project-list"].append(row)
 }
 updateProjectControls();
}
async function refreshProjects(initial=false){
 const token=++state.projectSeq;
 try{
  const data=await api("/api/projects");if(token!==state.projectSeq)return false;
  state.projects=Array.isArray(data.projects)?data.projects.filter(p=>typeof p?.id==="string"&&p.id):[];
  if(initial&&state.projects.length&&!state.id)ui["project-panel"].open=true;
  renderProjects();
  message(ui["project-status"],state.projects.length?"":"Сохранённых проектов пока нет. После распознавания нажми «Сохранить на этом ПК».");
  return true;
 }catch(err){if(token===state.projectSeq){ui["project-count"].textContent="НЕТ СВЯЗИ";message(ui["project-status"],err.message,true)}return false}
}
async function openProject(id){
 if(projectBusy()||id===state.id)return;
 const replacing=state.file||state.id&&!state.job?.saved;
 if(replacing&&!confirm("Открыть сохранённый проект? Текущая несохранённая работа будет закрыта."))return;
 state.projectBusy=true;controls();
 try{
  const job=await api("/api/jobs/"+encodeURIComponent(id));
  if(!job.saved)throw new Error("Этот проект больше не сохранён. Обнови список.");
  if(state.id&&!state.job?.saved)await api("/api/jobs/"+encodeURIComponent(state.id),{method:"DELETE"});
  resetWorkspace();state.id=id;state.job=job;remembered(id);
  source("/api/jobs/"+encodeURIComponent(id)+"/video");
  ui.media.textContent="MP4";ui.filename.textContent=job.filename||"Сохранённое видео";
  await poll();render();renderProjects();
  ui.stage.scrollIntoView({block:"nearest"});ui.player.focus({preventScroll:true})
 }catch(err){message(ui["project-status"],err.message,true)}
 finally{state.projectBusy=false;controls()}
}
async function deleteProject(id,label){
 if(projectBusy()||!confirm("Удалить сохранённый проект «"+label+"» с этого ПК? Копия видео и исправленная расшифровка будут удалены. Исходный файл не изменится."))return;
 state.projectBusy=true;controls();
 try{
  if(id===state.id){ui.player.pause();source(null)}
  await api("/api/jobs/"+encodeURIComponent(id),{method:"DELETE"});
  if(id===state.id)resetWorkspace();
  await refreshProjects();
 }catch(err){if(id===state.id)source("/api/jobs/"+encodeURIComponent(id)+"/video");message(ui["project-status"],err.message,true)}
 finally{state.projectBusy=false;controls()}
}
ui["save-project"].addEventListener("click",async()=>{
 if(projectBusy()||!state.id||state.job?.saved||state.job?.status!=="ready")return;
 state.projectBusy=true;controls();
 try{
  const next=await api("/api/jobs/"+encodeURIComponent(state.id)+"/save",{method:"POST"});
  if(next?.saved!==true)throw new Error("ClipFind не подтвердил сохранение проекта.");
  state.job=next;ui["project-panel"].open=true;
  if(await refreshProjects())message(ui["project-status"],"Проект сохранён на этом ПК.");
 }catch(err){message(ui.status,err.message,true)}
 finally{state.projectBusy=false;controls()}
});
ui["close-project"].addEventListener("click",()=>{if(projectBusy()||!state.job?.saved)return;resetWorkspace();renderProjects();ui["project-panel"].open=true;ui.pick.focus()});
let editTarget=null,editBusy=false;
function openEdit(index,segment){
 if(!state.id||state.job?.status!=="ready")return;
 editTarget={id:state.id,index};
 ui["edit-time"].textContent="РЕПЛИКА · "+fmt(segment.start);
 ui["edit-text"].value=segment.text;message(ui["edit-status"],"");
 ui["edit-dialog"].showModal();ui["edit-text"].focus();
}
function closeEdit(){if(editBusy)return;ui["edit-dialog"].close();editTarget=null}
ui["edit-x"].addEventListener("click",closeEdit);ui["edit-cancel"].addEventListener("click",closeEdit);
ui["edit-dialog"].addEventListener("cancel",e=>{e.preventDefault();closeEdit()});
ui["edit-form"].addEventListener("submit",async e=>{
 e.preventDefault();if(editBusy||!editTarget||editTarget.id!==state.id)return;
 const txt=ui["edit-text"].value.trim();
 if(!txt||txt.length>4000){message(ui["edit-status"],"Введи текст реплики: не больше 4 000 символов.",true);return}
 const {id,index}=editTarget,disabled=["edit-text","edit-x","edit-cancel","edit-submit"].map(k=>ui[k]);editBusy=true;disabled.forEach(el=>el.disabled=true);
 try{
  const next=await api("/api/jobs/"+encodeURIComponent(id)+"/segments/"+index,{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:txt})});
  if(state.id!==id)return;
  if(!Array.isArray(next?.segments))throw new Error("ClipFind не вернул обновлённую расшифровку.");
  state.job=next;requestSearch();
  message(ui.status,next.saved?"Текст исправлен и сохранён в проекте.":"Текст исправлен. Чтобы оставить проект на ПК, нажми «Сохранить на этом ПК».");
  editBusy=false;closeEdit();
  if(!ui.search.disabled)ui.search.focus({preventScroll:true});
  if(next.saved)await refreshProjects();
 }catch(err){message(ui["edit-status"],err.message,true)}
 finally{editBusy=false;disabled.forEach(el=>el.disabled=false)}
});
refreshProjects(true);
