# 降り始めの弱い雨の音を、乱数から作る（自作・権利の心配なし）。12/17 作者「今外で雨が降り出したのを感じる」
import numpy as np, wave, os
SR, T = 44100, 9.0
rng = np.random.default_rng(20261217)
n = int(SR * T); t = np.arange(n) / SR
# さーっという下地：白い雑音を、高い所を残して低い所を削る（簡単な1次のフィルタを2回）
x = rng.standard_normal(n)
def lp(s, a):
    y = np.empty_like(s); acc = 0.0
    for i in range(len(s)): acc += a * (s[i] - acc); y[i] = acc
    return y
hiss = x - lp(x, 0.02)                 # 低い音を削る
hiss = lp(lp(hiss, 0.18), 0.3)                # 耳に痛い高さを少し丸める
hiss *= 0.022 * np.clip(t / 1.2, 0, 1)          # 降り始め：3秒かけて少しずつ
# ぽつぽつ：短い粒をまばらに（だんだん増える）
drops = np.zeros(n)
k = 0.0
while True:
    k += rng.exponential(1.0 / (8 + 16 * min(1, k / 4)))  # 1秒に3粒→12粒
    if k >= T - 0.1: break
    i = int(k * SR); L = int(SR * rng.uniform(0.004, 0.012))
    env = np.exp(-np.arange(L) / (L / 4)); f = rng.uniform(1200, 3200)
    drops[i:i + L] += rng.uniform(0.02, 0.06) * env * lp(rng.standard_normal(L), 0.25)   # 粒は短い雑音（音の高さを持たせない＝金物に聞こえない）
y = hiss + drops
y *= 0.35 / max(1e-9, np.abs(y).max())
y[-int(SR * 0.6):] *= np.linspace(1, 0, int(SR * 0.6))
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '雨_降り始め.wav')
w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype('<i2').tobytes()); w.close()
print(p)
