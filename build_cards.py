"""cards/*.txt を cards.json に変換し、index.txt(動画から読み取った索引)の用語がすべて入っているか照合する。
「# 分野名」の下に、1行1枚で  id|用語|別名;別名|ひとことの説明|解説|出題されやすい点／…|関連語;関連語(|補足)  と書く。
idは学習記録とひも付くので、同じ用語では変えない。「補足」は索引にない用語に付ける。"""
import json, pathlib, sys
from collections import Counter
here = pathlib.Path(__file__).parent
cards, err = [], []
for f in sorted((here / "cards").glob("*.txt")):
    field = None
    for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        if line.startswith("#"):
            field = line[1:].strip()
            continue
        p = line.split("|")
        if len(p) not in (7, 8) or not all(p[i].strip() for i in (0, 1, 3, 4, 5)):
            err.append(f"{f.name}:{n} 項目数 {len(p)}: {line[:40]}")
            continue
        sp = lambda s, c: [x.strip() for x in s.split(c) if x.strip()]
        cards.append({"id": p[0], "field": field, "term": p[1], "alias": sp(p[2], ";"), "short": p[3], "body": p[4],
                      "exam": sp(p[5], "／"), "rel": sp(p[6], ";"), **({"extra": 1} if len(p) == 8 else {})})
names = Counter(x for c in cards for x in [c["term"], *c["alias"]])
err += [f"id重複 {k}" for k, v in Counter(c["id"] for c in cards).items() if v > 1]
err += [f"用語重複 {k}" for k, v in names.items() if v > 1]
index = [x for x in (here / "index.txt").read_text(encoding="utf-8").replace("\n", ";").split(";") if x]
err += [f"索引にあるがカードにない {x}" for x in index if x not in names]
idx = set(index)
err += [f"補足の印がない {c['term']}" for c in cards if not c.get("extra") and not idx & {c["term"], *c["alias"]}]
err += [f"補足だが索引にある {c['term']}" for c in cards if c.get("extra") and idx & {c["term"], *c["alias"]}]
err += [f"関連語が見つからない {c['term']} -> {r}" for c in cards for r in c["rel"] if r not in names]
if err:
    sys.exit("\n".join(err))
(here / "cards.json").write_text("[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in cards) + "\n]\n", encoding="utf-8")
print(len(index), "語 /", len(cards), "枚（補足", sum(1 for c in cards if c.get("extra")), "枚）")
for k, v in Counter(c["field"] for c in cards).items():
    print(v, k)
