# 頼み14：意味で探す＝日本語も読める小さい埋め込みの型（intfloat/multilingual-e5-small・MIT・約118M・Hugging Face）で、一言と思い出の各行の近さを出す。
# omoide.erabu_imi（元の大きいAI＋足さない判断）と同じ形の結果を返す別の探し方。今の探し方は消さない。切り替えは kakari.py の KAKARI_EMB=1（1か所）。
# 使い方: emb = omoide_emb.Emb(); R = omoide_emb.erabu_emb(emb, mura, toi, kyou, k=6)  → erabu_shin(T, R, ...) にそのまま渡せる。
import os, math, json, numpy as np
import omoide
MODEL = os.environ.get("KAKARI_EMB_MODEL", "intfloat/multilingual-e5-small")
W_COS = float(os.environ.get("KAKARI_EMB_W", "1.5"))        # 意味の順位の重み（固定試験166問の『正解が入ったか』だけで決めた値）
COS_MIN = float(os.environ.get("KAKARI_EMB_MIN", "0.0"))    # 上位3件の近さがこれに届かない時は何も足さない（0＝足さない判断なし）
W_FUDA = float(os.environ.get("KAKARI_FUDA_W", "0.3"))      # 12/18 札の索引の重み（0＝札を使わない＝前の形に戻す）
TEXT = os.environ.get("KAKARI_EMB_TEXT", "text")
W_HASH = float(os.environ.get("KAKARI_HASH_W", "0.15"))   # 12/18 連想ハッシュの押し上げの重み
H_MIN = float(os.environ.get("KAKARI_HASH_MIN", "0.5"))    # ハッシュの点がこれ以下は押し上げない（どの話にも少しずつ出る切れ端の分）
H_FULL = float(os.environ.get("KAKARI_HASH_FULL", "1.5"))  # これ以上で押し上げを満額にする             # 思い出のどこを測るか: text | text+kotae

class Emb:
    def __init__(self, cache_path=None, model=MODEL):
        import torch
        from transformers import AutoTokenizer, AutoModel
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        self.torch = torch; self.tok = AutoTokenizer.from_pretrained(model); self.m = AutoModel.from_pretrained(model).eval(); self.model = model
        self.cache_path = cache_path; self.mem = omoide._D["タイガー"]["omoide"]; self.D = None
        key = "%s|%s|%d" % (model, TEXT, len(self.mem))
        if cache_path and os.path.exists(cache_path):
            z = np.load(cache_path)
            if str(z["key"]) == key: self.D = z["D"]
        if self.D is None:
            self.D = self.vec([self._ptext(m) for m in self.mem], "passage")
            if cache_path: np.savez(cache_path, D=self.D, key=key)
    def _ptext(self, m): return m["text"] + ("　" + m.get("kotae", "") if TEXT == "text+kotae" else "")
    def vec(self, texts, kind="query", bs=32):
        out = []
        with self.torch.no_grad():
            for i in range(0, len(texts), bs):
                b = self.tok(["%s: %s" % (kind, t) for t in texts[i:i + bs]], max_length=128, padding=True, truncation=True, return_tensors="pt")
                h = self.m(**b).last_hidden_state; mk = b["attention_mask"].unsqueeze(-1).float()
                v = (h * mk).sum(1) / mk.sum(1); v = self.torch.nn.functional.normalize(v, dim=-1); out.append(v.numpy())
        return np.concatenate(out)
    def refresh(self):     # 思い出が足された時：足された分だけ測り足す（戻した時は縮める）
        self.mem = omoide._D["タイガー"]["omoide"]; n = len(self.mem)     # omoide.reload() の後は新しい並びを読む
        if n < len(self.D): self.D = self.D[:n]
        elif n > len(self.D): self.D = np.concatenate([self.D, self.vec([self._ptext(m) for m in self.mem[len(self.D):]], "passage")])
        if self.cache_path: np.savez(self.cache_path, D=self.D, key="%s|%s|%d" % (self.model, TEXT, n))
        return n
    def fd(self):          # 12/18 札の索引：思い出ごとの『話題・言い換え・使う場面』の札の近さ用。札の無い思い出は切れ端で測る。思い出が増えた分だけ測り足す
        if not hasattr(self, "_fv"):
            p = os.path.join(omoide.DATA, "思い出_札.json")
            self._fuda = json.load(open(p, encoding="utf-8"))["札"] if os.path.exists(p) else {}; self._fv = {}
        mem = omoide._D["タイガー"]["omoide"]; need = [m for m in mem if m["fid"] not in self._fv]
        if need:
            V = self.vec([self._fuda.get(m["fid"], m["text"]) for m in need], "passage")
            for m, v in zip(need, V): self._fv[m["fid"]] = v
        return np.stack([self._fv[m["fid"]] for m in mem])

def erabu_emb(emb, mura, toi, kyou, k=3, hi_de_shiboru=True, w=None, cos_min=None, gate=None):
    """erabu_imi と同じ形（fid・date・text・score…の並び）。意味の近さの順位と、今のキーワード風の2文字の組の点の順位を合わせる（erabu_imi の合わせ方と同じ・重みだけ w）。"""
    w = W_COS if w is None else w; cos_min = COS_MIN if cos_min is None else cos_min
    if not omoide._bg(toi) and not __import__("re").search(r"\\w", toi): return []
    M, A, B, dfa, dfb, N = omoide._prep(mura); q = omoide._bg(toi)
    ok = [i for i, m in enumerate(M) if not (hi_de_shiboru and m["date"] > kyou)]
    if not ok: return []
    bs = np.array([sum(math.log(N / dfa[g]) for g in q & A[i] if dfa[g] <= omoide.MAX_DF) + 0.35 * sum(math.log(N / dfb[g]) for g in (q & B[i]) - A[i] if dfb[g] <= omoide.MAX_DF * 3) for i in ok])
    cs = emb.D[ok] @ emb.vec([toi], "query")[0]
    r1 = np.argsort(np.argsort(-cs)); r2 = np.argsort(np.argsort(-bs))
    fus = w / (10 + r1) + 1 / (10 + r2) + (bs > 0) * 0.02
    if W_FUDA > 0:         # 12/18 札の索引を順位で混ぜる（今の混ぜ順の順位＋W_FUDA×札の近さの順位）。0.3＝固定試験と人の問いで全項目が同じか上だった値
        qv = emb.vec([toi], "query")[0]; fc = emb.fd()[ok] @ qv
        fus = 1 / (10 + np.argsort(np.argsort(-fus))) + W_FUDA / (10 + np.argsort(np.argsort(-fc)))
    if W_HASH > 0:         # 12/18 適応型連想ハッシュ（話すほど育つ記憶）：一言の切れ端が指す日の思い出を押し上げる。KAKARI_HASH=0 か KAKARI_HASH_W=0 で前の形
        import rensou; h = rensou.ten(toi)
        if h:
            fus = fus + W_HASH * np.array([min(1.0, max(0.0, h.get(M[i]["date"], 0.0) - H_MIN) / (H_FULL - H_MIN)) for i in ok])      # 弱い指し方は弱いまま（最大で割らない）
    o = np.argsort(-fus)
    if cos_min and max(cs[o[:3]]) < cos_min: return []
    R = [dict(fid=M[ok[j]]["fid"], date=M[ok[j]]["date"], text=M[ok[j]]["text"], score=round(float(fus[j]), 4), cos=round(float(cs[j]), 3), bs=round(float(bs[j]), 2)) for j in o[:k]]
    if gate is not None and R:     # 足さない判断：上位3件にだけ、元のAI(gate＝omoide.Imi)の『一言に関係する思い出らしさ』を測り、PMI_MIN に届かなければ何も足さない（e5のcosは0.8〜0.9に偏って足さない判断に使えないため）
        idx = {m["fid"]: i for i, m in enumerate(omoide._D["タイガー"]["omoide"])}
        if max(gate.lp(omoide.PRE % toi, r["text"]) - gate.base[idx[r["fid"]]] for r in R[:3]) < omoide.PMI_MIN: return []
    return R
