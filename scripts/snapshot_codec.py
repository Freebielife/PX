"""Lossless dictionary encoding for embedded JSON; network JSON is unchanged."""
import json
import re
import copy
from collections import Counter

STRINGS = re.compile(r'"(?:\\.|[^"\\])*"')
TOKENS = re.compile(r'"(?:\\.|[^"\\])*"|~([0-9]+)~')

def encode(snapshot):
    raw = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
    counts = Counter(STRINGS.findall(raw))
    dictionary = []
    mapping = {}
    for token, count in counts.most_common():
        marker = f"~{len(dictionary)}~"
        if count * (len(token) - len(marker)) > len(token) + 12:
            mapping[token] = marker
            dictionary.append(token)
    packed = STRINGS.sub(lambda m: mapping.get(m[0], m[0]), raw)
    wrapper = json.dumps({"codec":"dict-v1","dictionary":dictionary,"packed":packed}, ensure_ascii=False, separators=(",", ":"))
    return min((raw, wrapper), key=lambda s: len(s.encode("utf-8")))

def decode(payload):
    obj = json.loads(payload)
    if obj.get("codec") != "dict-v1":
        return obj
    return json.loads(TOKENS.sub(lambda m: obj["dictionary"][int(m[1])] if m[1] is not None else m[0], obj["packed"]))

def offline_seed(snapshot, row_limit):
    """Keep a bounded, explicitly partial offline history; never edit network data."""
    seed = copy.deepcopy(snapshot)
    seed["_offlineSeed"] = row_limit
    for key in ("trades", "burns", "zeroBurns"):
        section = seed.get(key)
        if not section or len(section.get("rows", [])) <= row_limit:
            continue
        rows = sorted(section["rows"], key=lambda r: (r["time"], int(r.get("lt", 0)), r["tx"]), reverse=True)
        # Keep complete seconds only; the omitted boundary may contain other trades.
        floor = rows[row_limit]["time"] + 1
        section["rows"] = [r for r in rows[:row_limit] if r["time"] >= floor]
        if "since" in section:
            section["since"] = max(section["since"], min(floor, section["asOf"]))
    if "tradeHistory" in seed:
        seed["tradeHistory"]["complete"] = False
    return seed
