# 風景当て：ユイの一言 → 風景の id か「替えない」。鍛えた小さいAI（線B4）で当て、だめな時は今の言葉の一致（控え）。
# どちらで答えたかを 風景当ての記録.jsonl に残す（KAKARI_DATA の下）。
import os, json, time, datetime
D = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(D, "../画面/道具/風景の表.json"), encoding="utf-8"))["件"]
NAME = {t["id"]: t["keywords"][0] for t in T}; ID = {v: k for k, v in NAME.items()}
P = "ユイの一言に合う村の風景を1つ答える。\n一言："
def log_path(): return os.path.join(os.environ.get("KAKARI_DATA") or D, "風景当ての記録.jsonl")
def icchi(s):
    for t in T:
        if any(w in s for w in t["keywords"] + t["iikae"]): return t["id"]
    return None
def ateru(hitokoto, gen=None, lock=None, matsu=1.0):
    """gen(プロンプト)→答えの字。lock は返事の頭脳と同じ鍵（1つのGPUを取り合わない）。matsu 秒で空かなければ控えへ。"""
    t0 = time.time(); r = None; why = ""
    if gen:
        got = lock.acquire(timeout=matsu) if lock else True
        if not got: why = "係が話していて空かなかった"
        else:
            try:
                a = (gen(P + hitokoto) or "").strip().split("\n")[0]
                if a == "替えない": r = dict(id=None, kotae="替えない", dore="AI")
                elif a in ID: r = dict(id=ID[a], kotae=a, dore="AI")
                else: why = "答えの形でない：" + a[:20]
            except Exception as e: why = "落ちた：" + str(e)[:40]
            finally:
                if lock: lock.release()
    else: why = "AIが無い"
    if r is None:
        i = icchi(hitokoto); r = dict(id=i, kotae=NAME[i] if i else "替えない", dore="言葉の一致", wake=why)
    r["byou"] = round(time.time() - t0, 2)
    try:
        with open(log_path(), "a", encoding="utf-8") as f: f.write(json.dumps(dict(ts=datetime.datetime.now().isoformat(timespec="seconds"), hitokoto=hitokoto, **r), ensure_ascii=False) + "\n")
    except OSError: pass
    return r
