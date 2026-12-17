# 置き場所と、教材から外す名前の一覧を1か所で決める。
# ・頭脳（鍛えたAI・LoRA）の置き場：環境変数 TOZ_MODEL_DIR。無ければ この写しの 頭脳/（README「動かし方」で作る場所）。
#   中は 頭脳/実験13/lora（Adaption から取った物）→ 合体.py 実験13 で 頭脳/実験13/鍛えたAI ができる。
# ・教材から外す名前：names_local.txt（この写しの一番上・.gitignore 対象・公開しない）。
#   1行に1つ。そのまま含まれていたら外す。「re:」で始まる行は正規表現（例 re:(?<!森)○）。無ければ空の一覧で動く。
import os, re
H = os.path.dirname(os.path.abspath(__file__)); NE = os.path.dirname(H)
ZUNOU = os.path.expanduser(os.environ.get("TOZ_MODEL_DIR") or os.path.join(NE, "頭脳"))
def zunou(*p): return os.path.join(ZUNOU, *p)
NAMES_FILE = os.path.expanduser(os.environ.get("TOZ_NAMES_FILE") or os.path.join(NE, "names_local.txt"))
def _lines():
    if not os.path.exists(NAMES_FILE): return []
    return [l.strip() for l in open(NAMES_FILE, encoding="utf-8") if l.strip() and not l.startswith("#")]
def honmyou(): return tuple(l for l in _lines() if not l.startswith("re:"))
def honmyou_re(): return tuple(l[3:] for l in _lines() if l.startswith("re:"))
def re_ari(s): return any(re.search(p, s) for p in honmyou_re())
def re_kazu(s): return sum(len(re.findall(p, s)) for p in honmyou_re())
