"""Offline transcript retrieval for ClipFind; no network calls and no model training."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
import os
import re
import unicodedata

_TOKEN = re.compile(r"[^\W_]+", flags=re.UNICODE)
_LATIN = re.compile(r"^[a-z]+$")
_CYRILLIC = re.compile(r"^[а-яәіңғүұқөһ]+$")
_KK_DISTINCT = set("әіңғүұқөһ")
# Ordinary suffixes only; deliberately no arbitrary prefix matching or derivational endings.
_KK_CASES = ("ның", "нің", "дың", "дің", "тың", "тің", "ға", "ге", "қа", "ке",
             "ны", "ні", "ды", "ді", "ты", "ті", "да", "де", "та", "те",
             "нан", "нен", "дан", "ден", "тан", "тен", "мен", "бен", "пен", "ыны", "іні", "ының", "інің", "ына", "іне", "ында", "інде", "ынан", "інен", "ын", "ін")
_KK_PLURAL = ("лар", "лер", "дар", "дер", "тар", "тер")
_KK_POSSESSIVE = ("ымыз", "іміз", "мыз", "міз", "ыңыз", "іңіз", "ңыз", "ңіз")
_RU_NOUN = ("иями", "ьями", "ями", "ами", "иях", "ьях", "ием", "ией",
            "иям", "ия", "ию", "ии", "ие", "ев", "ов", "ей", "ом", "ем",
            "ам", "ям", "ах", "ях", "ою", "ею", "а", "я", "ы", "и",
            "е", "у", "ю", "о")
_RU_ADJ = ("ыми", "ими", "ого", "его", "ому", "ему", "ую", "юю", "ой", "ей",
           "ый", "ий", "ая", "яя", "ое", "ее", "ые", "ие", "ым", "им", "ом", "ем", "ых", "их")
_RU_VERB = ("ешь", "ишь", "ете", "ите", "аем", "яют", "ают", "уют", "ивают",
            "ать", "ять", "еть", "ить", "уть", "ала", "яла", "ела", "ила", "ула",
            "али", "яли", "ели", "или", "ули", "ало", "яло", "ело", "ило", "уло",
            "ал", "ял", "ел", "ил", "ул")
_EN_IRREGULAR = {"was":"be", "were":"be", "been":"be", "saw":"see", "seen":"see",
                 "went":"go", "gone":"go", "made":"make", "took":"take", "taken":"take",
                 "bought":"buy", "brought":"bring", "children":"child",
                 "people":"person", "men":"man", "women":"woman", "mice":"mouse"}
_EN_COMMON = frozenset("a about an and are as at be been being by can could did do does for from had has have how i if in is it its me my of on or our she so than that the their them then there these they this those to too up us was we were what when where which who why will with would you your".split())
_RU_COMMON = frozenset("а без был была были бы в во вот вы где да для до его ее если есть еще же за и из или их к как когда ли мне мы на над не него нее нет но ну о об он она они от по под при про с со так там то у уже что это я".split())
_KK_COMMON = frozenset("ал бұл мен және да де деп еді екен ең не қалай қайда қашан болса үшін бар жоқ ол бір біз сіз олар".split())
_STOP = _EN_COMMON | _RU_COMMON | _KK_COMMON


def _tokens(text: str) -> tuple[str, ...]:
    return tuple(_TOKEN.findall(unicodedata.normalize("NFKC", str(text)).casefold().replace("ё", "е")))


def _strip(word, suffixes, length):
    return {word[:-len(suffix)] for suffix in suffixes
            if len(word) - len(suffix) >= length and word.endswith(suffix)}


@lru_cache(maxsize=8192)
def _variants(word: str, language: str):
    forms = {word}
    if _LATIN.fullmatch(word):
        if language not in {"en","ru","kk","kk-ru","kk_ru","mixed","auto",""}:
            return frozenset(forms)
        if word in _EN_IRREGULAR:
            forms.add(_EN_IRREGULAR[word])
        if len(word) > 4 and word.endswith(("ies","ied")):
            forms.add(word[:-3] + "y")
        if len(word) >= 4 and word.endswith("s") and not word.endswith(("ss","us","is")):
            forms.add(word[:-1])
        if len(word) > 4 and word.endswith(("ches","shes","xes","zes","sses","oes")):
            forms.add(word[:-2])
        for base in _strip(word, ("ing","ed"), 3):
            forms.add(base)
            if base[-1] == base[-2] and base[-1] not in "aeioulsz":
                forms.add(base[:-1])
            elif base[-1] not in "aeiou":
                forms.add(base + "e")
        return frozenset(forms)
    if not _CYRILLIC.fullmatch(word):
        return frozenset(forms)
    kk = language in {"kk","kk-ru","kk_ru","mixed","auto",""}
    ru = language in {"ru","kk-ru","kk_ru","mixed","auto",""}
    if _KK_DISTINCT.intersection(word):
        ru = False
        kk = True
    if kk:
        case_forms = _strip(word,_KK_CASES,3)
        forms.update(case_forms)
        for candidate in case_forms | {word}:
            forms.update(_strip(candidate,_KK_PLURAL + _KK_POSSESSIVE,3))
    if ru:
        for word0 in {word} | _strip(word,("ся","сь"),4):
            for group in (_RU_NOUN,_RU_ADJ,_RU_VERB):
                choices = _strip(word0,group,3)
                if choices:
                    # Remove only the longest inflection from each part-of-speech group.
                    forms.add(min(choices, key=lambda s:(len(s),s)))
    return frozenset(forms)


def _positions(query, words):
    n = len(query)
    return [i for i in range(len(words)-n+1) if words[i:i+n] == query]


def _lexical(query, words, mode, language):
    positions = _positions(query, words)
    if positions:
        return min(1.0,0.94 + 0.03 * min(len(positions),2) + 0.01 * len(query) / max(1,len(words)))
    if mode == "exact":
        return 0.0
    key = tuple(token for token in query if token not in _STOP) or query
    variants = [_variants(token,language) for token in key]
    cand = [_variants(token,language) for token in words]
    # Match all important query tokens, each against a different transcript token.
    match = {}
    edges = [[j for j,v in enumerate(cand) if v & target] for target in variants]
    if not all(edges):
        return 0.0
    def augment(i, visited):
        for j in edges[i]:
            if j in visited:
                continue
            visited.add(j)
            if j not in match or augment(match[j],visited):
                match[j] = i
                return True
        return False
    if not all(augment(i,set()) for i in sorted(range(len(key)),key=lambda i:len(edges[i]))):
        return 0.0
    chosen = sorted(match)
    coverage = len(key)/(chosen[-1]-chosen[0]+1)
    same = sum(words[j] == key[i] for j,i in match.items()) / len(key)
    return 0.67 + 0.13 * coverage + 0.10 * same


def _embed_dir():
    return Path(os.environ.get("CLIPFIND_E5_DIR") or Path(__file__).resolve().parent/"models"/"clipfind-e5")


def semantic_ready() -> bool:
    """True if the selected local files and Python runtime dependencies exist."""
    import importlib.util
    folder = _embed_dir()
    return ((folder/"model.onnx").is_file() and (folder/"tokenizer.json").is_file()
            and all(importlib.util.find_spec(name) is not None
                    for name in ("numpy","onnxruntime","tokenizers")))


class SearchUnavailable(RuntimeError):
    """The requested semantic model isn't available locally."""


@lru_cache(maxsize=1)
def _engine(folder):
    import onnxruntime as ort
    from tokenizers import Tokenizer
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = min(os.cpu_count() or 4,6)
    opts.inter_op_num_threads = 1
    model = ort.InferenceSession(str(folder/"model.onnx"), sess_options=opts,
                                 providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(str(folder/"tokenizer.json"))
    tokenizer.enable_truncation(max_length=256)
    tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>") or 1,pad_token="<pad>")
    return model,tokenizer


def _vectors(texts, folder, prefix):
    import numpy as np
    sess,tok = _engine(folder)
    tensors = []
    for i in range(0,len(texts),24):
        encoded = tok.encode_batch([prefix + texts[j] for j in range(i,min(i+24,len(texts)))])
        mask = np.asarray([tokens.attention_mask for tokens in encoded],dtype=np.int64)
        all_inputs = {"input_ids": np.asarray([tokens.ids for tokens in encoded],dtype=np.int64),
                      "attention_mask":mask,
                      "token_type_ids":np.zeros_like(mask)}
        names = [x.name for x in sess.get_inputs()]
        out = sess.run(None,{name:all_inputs[name] for name in names})[0]
        if out.ndim == 3:
            out = (out*mask[:,:,None]).sum(axis=1)/np.maximum(1,mask.sum(axis=1))[:,None]
        out = np.asarray(out,dtype=np.float32)
        out /= np.maximum(1e-12,np.linalg.norm(out,axis=1,keepdims=True))
        tensors.append(out)
    return np.concatenate(tensors,axis=0)


# Transcript vectors stay in memory, indexed by the exact text tuple. Corrections naturally
# invalidate the cache. First search on a transcript can take longer than subsequent searches.
@lru_cache(maxsize=2)
def _passages(folder, texts):
    return _vectors(texts,folder,"passage: ")


def search(segments:list[dict], query:str, mode:str="forms", lang:str="auto", limit:int=3, *, index_file:Path|None=None) -> list[dict]:
    """Return {index,score} hits, ordered by relevance, without changing source segments.

    mode: exact (whole normalized phrase), forms (conservative lexical expansions), or
    semantic (locally embedded paraphrases, with high-precision matches placed first).
    """
    mode = {"wordforms":"forms","meaning":"semantic"}.get(mode,mode)
    if mode not in {"exact","forms","semantic"}:
        raise ValueError("Unsupported ClipFind search mode")
    language = {"kaz":"kk","rus":"ru","eng":"en","kk+ru":"mixed"}.get(str(lang).lower(),str(lang).lower())
    if len(query) > 400:
        raise ValueError("Query is longer than 400 characters")
    if not (q := _tokens(query)) or not segments:
        return []
    if len(q)>50:
        raise ValueError("Query has more than 50 words")
    if not 1<=int(limit)<=50:
        raise ValueError("limit must be in 1..50")
    rows = [(i,s.get("text","")) for i,s in enumerate(segments) if isinstance(s.get("text"),str) and s["text"].strip()]
    if not rows:
        return []
    scores = [_lexical(q,_tokens(text),mode,language) for _,text in rows]
    if mode == "semantic":
        if not semantic_ready():
            raise SearchUnavailable("Local model multilingual-e5-small is missing")
        folder = _embed_dir()
        texts = tuple(text for _,text in rows)
        sims = _stored_passages(folder,texts,index_file) @ _vectors([query.strip()],folder,"query: ")[0]
        # Exact phrase is still best, but fuzzy lexical and semantic ranking are separate scales.
        floor = max(0.80, float(max(sims)) - 0.055)
        scores = [max(min(1.0,lex+0.06),float(sim)) if lex else (float(sim) if sim >= floor else 0.0)
                  for lex,sim in zip(scores,sims)]
    hits = [(rows[i][0],score) for i,score in enumerate(scores) if score]
    return [{"index":index,"score":round(float(score),6)}
            for index,score in sorted(hits,key=lambda item:(-item[1],item[0]))[:limit]]




def clear_search_cache():
    """Forget transcript text and embeddings cached by semantic search."""
    _passages.cache_clear()




def _stored_passages(folder,texts,index_file):
    if index_file is None:
        return _passages(folder,texts)
    import hashlib,json,tempfile
    import numpy as np
    h=hashlib.sha256()
    h.update(b'ClipFind-E5-v1:614241f622f53c4eeff9890bdc4f31cfecc418b3')
    for name in ('model.onnx','tokenizer.json'):
        stat=(folder/name).stat()
        h.update(f'{stat.st_size}:{stat.st_mtime_ns}'.encode())
    h.update(json.dumps(texts,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
    digest=h.hexdigest()
    try:
        if index_file.is_file() and not index_file.is_symlink() and index_file.stat().st_size <= 160000000:
            with np.load(index_file,allow_pickle=False) as data:
                vectors=data['vectors']
                if data['digest'].item()==digest and vectors.shape==(len(texts),384) and vectors.dtype==np.float32 and np.isfinite(vectors).all():
                    return vectors
    except (OSError,ValueError,KeyError,TypeError,EOFError):
        pass
    vectors=_passages(folder,texts)
    draft=None
    try:
        with tempfile.NamedTemporaryFile(prefix='index-',suffix='.tmp',dir=index_file.parent,delete=False) as stream:
            draft=Path(stream.name)
            np.savez(stream,digest=np.asarray(digest),vectors=vectors)
        os.replace(draft,index_file)
        draft=None
    except OSError:
        pass
    finally:
        if draft is not None:draft.unlink(missing_ok=True)
    return vectors
