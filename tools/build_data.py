# -*- coding: utf-8 -*-
"""把 PRTS 的 wikitext 解析成结构化数据 data/parsed.json。

只依赖标准库。运行：python tools/build_data.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
RAW = os.path.join(ROOT, "data", "raw_wikitext.txt")
OUT = os.path.join(ROOT, "data", "parsed.json")

ROMAN = {"Ⅰ": 1, "Ⅱ": 2, "Ⅲ": 3, "Ⅳ": 4, "Ⅴ": 5, "Ⅵ": 6}

# URL 用 ASCII slug（中文 id 在部分内置浏览器里 hash 编码不一致）
SLUG = {
    "炎": "yan",
    "萨尔贡": "sargon",
    "维多利亚": "victoria",
    "谢拉格": "kjerag",
    "阿戈尔": "aegir",
    "叙拉古": "siracusa",
    "卡西米尔": "kazimierz",
    "乌萨斯": "ursus",
    "伊比利亚": "iberia",
    "莱塔尼亚": "leithanien",
    "精准": "accuracy",
    "迅捷": "swift",
    "灵巧": "dexterity",
    "坚守": "guard",
    "助力": "assist",
    "远见": "foresight",
    "奇迹": "miracle",
    "投资人": "investor",
    "突袭": "raid",
    "不屈": "unyielding",
    "调和": "harmony",
    "协防干员": "codefense",
    "独行": "solo",
    "绝技": "elite",
    "聚合": "cohesion",
    "奥术": "arcane",
}


# ---------------------------------------------------------------- wikitext 工具
def extract_template(text, start):
    """从 text[start]（指向 '{{'）开始，返回 (body, end_index)。"""
    assert text.startswith("{{", start)
    depth = 0
    i = start
    while i < len(text):
        if text.startswith("{{", i):
            depth += 1
            i += 2
            continue
        if text.startswith("}}", i):
            depth -= 1
            i += 2
            if depth == 0:
                return text[start + 2 : i - 2], i
            continue
        i += 1
    raise ValueError("unbalanced template at %d" % start)


def split_params(body):
    """按顶层 '|' 拆分模板参数，返回 dict。"""
    parts = []
    buf = []
    i = 0
    tdepth = 0  # {{ }}
    ldepth = 0  # [[ ]]
    while i < len(body):
        if body.startswith("{{", i):
            tdepth += 1
            buf.append("{{")
            i += 2
            continue
        if body.startswith("}}", i):
            tdepth -= 1
            buf.append("}}")
            i += 2
            continue
        c2 = body[i : i + 2]
        if c2 == "[[":
            ldepth += 1
            buf.append(c2)
            i += 2
            continue
        if c2 == "]]":
            ldepth -= 1
            buf.append(c2)
            i += 2
            continue
        ch = body[i]
        if ch == "|" and tdepth == 0 and ldepth == 0:
            parts.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    parts.append("".join(buf))

    head = parts[0].strip()
    out = {"_name": head}
    for p in parts[1:]:
        if "=" in p:
            k, v = p.split("=", 1)
            out[k.strip()] = v.strip()
        else:
            out.setdefault("_pos", []).append(p.strip())
    return out


def find_templates(text, name):
    """返回 [(params_dict, start_index)]，只匹配该模板名。"""
    res = []
    pat = "{{" + name
    i = 0
    while True:
        j = text.find(pat, i)
        if j < 0:
            break
        # 模板名必须完整（后面紧跟 | 或 }}）
        k = j + len(pat)
        if k < len(text) and text[k] not in "|}\n":
            i = j + 1
            continue
        body, end = extract_template(text, j)
        res.append((split_params(body), j))
        i = end
    return res


# ------------------------------------------------------------------ 文本清洗
_TEMPLATE_TEXT_RULES = [
    ("color", 2),      # {{color|#hex|文本}}
    ("发光", 2),        # {{发光|#hex|文本|...}}
    ("术语", 2),        # {{术语|key|文本}}
    ("特殊机制", 1),     # {{特殊机制|文本}}
    ("修正lite", 1),     # {{修正lite|文本|原文=..|原因=..}}
    ("变动数值", 1),
    ("popup", 1),
]


def strip_templates(text):
    """反复消解已知模板，保留可见文本。"""
    for name, idx in _TEMPLATE_TEXT_RULES:
        while True:
            j = text.find("{{" + name + "|")
            if j < 0:
                break
            body, end = extract_template(text, j)
            p = split_params(body)
            pos = p.get("_pos", [])
            repl = pos[idx - 1] if len(pos) >= idx else ""
            text = text[:j] + repl + text[end:]
    # 剩余未知模板：整段删除（在 clean_text 之后统一处理）
    return text


def clean_text(s):
    if not s:
        return ""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = strip_templates(s)
    # 干员/敌人头像模板：保留名字（调用方通常已单独解析）
    s = re.sub(r"<hr\s*/?>", "\n", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    # 只清理真正的 HTML 标签；游戏文本里的 <在场6名不同【炎】干员> 这类尖括号要保留
    s = re.sub(
        r"</?(?:div|span|p|b|i|u|s|em|strong|small|big|font|sub|sup|nowiki|ref|center|code|table|tr|td|th|tbody|ul|li|ol)\b[^>]*>",
        "",
        s,
        flags=re.I,
    )
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+\s+([^\]]+)\]", r"\1", s)
    s = s.replace("'''", "").replace("''", "")
    # 清掉残留模板
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


# ------------------------------------------------------------------ 各段解析
def parse_covenants(text):
    """核心盟约 / 附加盟约。"""
    core_start = text.find("=== 核心盟约 ===")
    extra_start = text.find("=== 附加盟约 ===")
    strat_start = text.find("S.W.E.E.P.策略报告")
    core_end = extra_start if extra_start > 0 else strat_start
    out = []
    for kind, a, b in (
        ("core", core_start, core_end),
        ("extra", extra_start, strat_start),
    ):
        if a < 0:
            continue
        seg = text[a:b]
        for p, _ in find_templates(seg, "卫戍协议/盟约"):
            name = p.get("盟约", "").strip()
            ops = []
            for m in re.finditer(r"\{\{干员头像\|([^|}]+)", p.get("干员", "")):
                ops.append(m.group(1).strip())
            # 阶级藏在 extext 里，单独取一遍
            tiers = {}
            for m in re.finditer(
                r"\{\{干员头像\|([^|}]+)\|[^}]*?extext=([^}]*)\}\}", p.get("干员", "")
            ):
                t = re.sub(r"\{\{[^{}]*\}\}", lambda mm: mm.group(0), m.group(2))
                hit = re.findall(r"[ⅠⅡⅢⅣⅤⅥ]", t)
                if hit:
                    tiers[m.group(1).strip()] = ROMAN[hit[-1]]
            out.append(
                {
                    "id": "%s_%s" % (kind, SLUG.get(name, name)),
                    "name": name,
                    "kind": kind,
                    "activate": int(re.sub(r"\D", "", p.get("人数", "0")) or 0),
                    "effect": clean_text(p.get("效果", "")),
                    "operators": ops,
                    "tiers": tiers,
                }
            )
    return out


def parse_operators(text):
    """干员数据库：143 名参战干员的盟约与特质。"""
    start = text.find("干员数据库")
    end = text.find("机变阶段", start)
    seg = text[start:end if end > 0 else len(text)]
    # 阶级分组标题：Ⅰ阶干员 ... Ⅵ阶干员
    tier_marks = [
        (m.start(), ROMAN[m.group(1)])
        for m in re.finditer(r"([ⅠⅡⅢⅣⅤⅥ])(?:\}\})?阶干员", seg)
    ]
    out = []
    for p, pos in find_templates(seg, "卫戍协议/参战干员"):
        tier = None
        for off, val in tier_marks:
            if off < pos:
                tier = val
        covs = [p.get("盟约1", "").strip(), p.get("盟约2", "").strip()]
        covs = [c for c in covs if c]
        out.append(
            {
                "name": p.get("干员", "").strip(),
                "covenants": covs,
                "traitType": p.get("特质类型", "").strip(),
                "traits": [clean_text(p.get("特质1", "")), clean_text(p.get("特质2", ""))],
                "tier": tier,
            }
        )
    return out


def parse_strategies(text):
    start = text.find("S.W.E.E.P.策略报告")
    end = text.find("敌方资料", start)
    seg = text[start : end if end > 0 else len(text)]
    out = []
    for p, _ in find_templates(seg, ":卫戍协议/策略"):
        out.append(
            {
                "who": p.get("发起人", "").strip(),
                "name": p.get("策略", "").strip(),
                "hp": int(re.sub(r"\D", "", p.get("血量", "0")) or 0),
                "effect": clean_text(p.get("效果", "")),
                "unlock": clean_text(p.get("解锁条件", "")),
                "note": clean_text(p.get("备注", "")),
            }
        )
    return out


def parse_equipment(text):
    start = text.find("装备数据库")
    end = text.find("战地广播", start)
    seg = text[start:end if end > 0 else len(text)]
    out = []
    for p, _ in find_templates(seg, ":卫戍协议/道具"):
        if p.get("类型", "装备") != "装备":
            continue
        out.append(
            {
                "name": p.get("名称", "").strip(),
                "tier": int(re.sub(r"\D", "", p.get("等阶", "0")) or 0),
                "price": int(re.sub(r"\D", "", p.get("售价", "0")) or 0),
                "effect": clean_text(p.get("效果", "")),
                "desc": clean_text(p.get("描述", "")),
            }
        )
    return out


def main():
    with open(RAW, encoding="utf-8") as f:
        text = f.read()

    covs = parse_covenants(text)
    ops = parse_operators(text)
    strats = parse_strategies(text)
    eq = parse_equipment(text)

    data = {
        "meta": {
            "source": "PRTS.wiki · 卫戍协议·规程/PRTS盟约记录",
            "sourceUrl": "https://prts.wiki/w/%E5%8D%AB%E6%88%8D%E5%8D%8F%E8%AE%AE%C2%B7%E8%A7%84%E7%A8%8B/PRTS%E7%9B%9F%E7%BA%A6%E8%AE%B0%E5%BD%95",
            "counts": {
                "covenants": len(covs),
                "core": len([c for c in covs if c["kind"] == "core"]),
                "extra": len([c for c in covs if c["kind"] == "extra"]),
                "operators": len(ops),
                "strategies": len(strats),
                "equipment": len(eq),
            },
        },
        "covenants": covs,
        "operators": ops,
        "strategies": strats,
        "equipment": eq,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    print(json.dumps(data["meta"]["counts"], ensure_ascii=False))
    print("core:", [c["name"] for c in covs if c["kind"] == "core"])
    print("extra:", [c["name"] for c in covs if c["kind"] == "extra"])
    print("ops w/o covenant:", [o["name"] for o in ops if not o["covenants"]])
    print("tier distribution:", {t: sum(1 for o in ops if o["tier"] == t) for t in range(1, 7)})
    missing_tier = [o["name"] for o in ops if o["tier"] is None]
    if missing_tier:
        print("ops w/o tier:", missing_tier)
    print("strategies sample:", [(s["who"], s["name"]) for s in strats[:3]])
    print("equipment sample:", [(e["name"], e["tier"]) for e in eq[:3]])


if __name__ == "__main__":
    sys.exit(main())
