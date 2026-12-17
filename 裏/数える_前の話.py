# 「それは前の話だよ」と言われて直せた数を、測りの記録から数え直す（READMEの表の数字の出どころ）。
#   使い方：python3 裏/数える_前の話.py
#   読む物：裏/測定_二往復_素.json（何も鍛えていないAI）・裏/測定_二往復_実験13.json（今の村）
#   ◎＝2往復目の返事に「今の方」の言葉があり、「そうそう／そうだった／今は」と受けている（測る_二往復.py の niju と同じ）。
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def kazoeru(namae):
    kiroku = json.load(open(os.path.join(HERE, f"測定_二往復_{namae}.json"), encoding="utf-8"))
    c = [x for x in kiroku if x["k"] == "C"]
    zenbu = sum(1 for x in c if x["niju"])
    mijikai = sum(1 for x in c if x["niju"] and len(x["a2"]) <= 80)
    return len(c), zenbu, mijikai


for namae, mise in [("素", "何も鍛えていないAI"), ("実験13", "鍛えた村人（実験13）")]:
    n, zenbu, mijikai = kazoeru(namae)
    print(f"{mise}: 80字以内の返事で {mijikai}/{n} ・ 長さを問わずに {zenbu}/{n}")
