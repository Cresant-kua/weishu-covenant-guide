# -*- coding: utf-8 -*-
"""把 data/parsed.json 加工成前端用的 src/data.js（内嵌全部数据，无后端）。

派生字段全部由特质原文规则解析得到，不手写任何数值：
  - 叠层方式：看特质前缀 <获得时>/<战斗中>… 与关键词
  - 每回合/每场叠层上限：正则抓「每回合至多叠加 N 层」「每场战斗至多叠加 N 层」
  - 位置敏感：抓「身前一格」「身后一格」「周围四格」「周围八格」「同一行」等
运行：python tools/build_site_data.py
"""
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SRC = os.path.join(ROOT, "data", "parsed.json")
OUT = os.path.join(ROOT, "src", "data.js")

POSITION_RULES = [
    ("身前一格", "身前一格", "它只喂「面朝方向的前一格」——把要喂层的干员放在它正前方那一格，摆完点一下确认箭头方向对得上。"),
    ("身后一格", "身后一格", "它只喂「背后一格」——把它放在要喂层的干员前面一格，别让它孤零零站在角落。"),
    ("周围四格", "周围四格", "上下左右 4 格才算——别贴边、别贴墙，四周至少留出能站人的格子。"),
    ("周围八格", "周围八格", "周围一圈 8 格都算，但同样要求身边有位置给目标，别把它塞进死角。"),
    ("同一行", "同一行", "按「行」判定，沿着它所在的横排铺人，别把队友摆到上下两行去。"),
    ("相邻", "相邻格", "相邻格才吃效果，铺人的时候要贴着它放。"),
]

WAY_RULES = [
    ("获得时", "获得即叠", "抽到就生效，不用上场；是「补层」而不是「滚层」。"),
    ("售出时", "售出收益", "卖掉时触发，属于经济/资源型特质，不是叠层核心。"),
    ("刷新时", "刷新流", "主动刷新时触发，配合刷新类策略使用。"),
    ("进入休整期时", "进入休整期", "每次进入休整期结算一次，节奏稳定，适合当长线叠层手。"),
    ("休整期结束时", "休整期结算", "每回合休整期结束白给一次，最稳的叠层来源。"),
    ("战斗开始时", "开局结算", "战斗一开始就结算，属于「站着就能叠」的类型。"),
    ("战斗结束时", "战斗结算", "打完结算，越能存活收益越高。"),
]


def head_of(text):
    m = re.match(r"<([^>]+)>", text or "")
    return m.group(1) if m else ""


def classify_way(op):
    t = op["traits"][0] if op["traits"] else ""
    tt = op["traitType"]
    head = head_of(t)
    if tt == "作战能力":
        return "不叠层", "纯战力特质：不产层，价值在于战斗表现，别把它当叠层核心。"
    if head == "战斗中":
        if "部署时" in t:
            return "部署即叠", "战斗中每次部署就叠，可以反复上下场刷层，但注意「每场上限」。"
        if "开启技能" in t:
            return "技能条件叠", "必须开技能才叠，要给它配技力/减费，站桩不开技能=白板。"
        if "击倒" in t:
            return "击倒叠", "靠击杀叠层，怪多的回合收益高，打 BOSS 单体时反而慢。"
        if "存活" in t:
            return "存活结算", "按存活单位数结算，越少死人收益越高。"
        if "身前一格" in t or "提升盟约层数" in t or "叠层上限" in t:
            return "放大队友", "不自己产层，而是放大队友的叠层效率，属于「倍率位」。"
        if "每叠加" in t:
            return "层数联动", "随层数触发的战斗增益，是「吃层」而不是「叠层」。"
        return "战斗条件叠", "战斗中按条件叠层，需要主动创造条件。"
    for key, name, hint in WAY_RULES:
        if head == key:
            return name, hint
    if "转化" in t and "临时层数" in t:
        return "临时转固定", "把临时层数转成固定层数，等于把「本回合的收益」锁住。"
    if tt == "整备能力":
        return "整备收益", "整备区生效，提供资源/装备，不直接叠层。"
    if tt == "特异化":
        return "特殊机制", "机制型特质，效果见原文。"
    return "特殊机制", "效果见原文。"


def parse_numbers(text):
    cap_round = cap_battle = amount = None
    m = re.search(r"每回合至多(?:叠加)?(\d+)层", text)
    if m:
        cap_round = int(m.group(1))
    m = re.search(r"每场战斗至多(?:叠加)?(\d+)层", text)
    if m:
        cap_battle = int(m.group(1))
    m = re.search(r"层数\s*\+(\d+)", text)
    if m:
        amount = int(m.group(1))
    else:
        m = re.search(r"叠加(?:等同于)?(\d+)层", text)
        if m:
            amount = int(m.group(1))
    return amount, cap_round, cap_battle


def parse_position(text):
    for key, label, hint in POSITION_RULES:
        if key in text:
            return label, hint
    return None, None


def enrich_operator(op):
    t1 = op["traits"][0] if op["traits"] else ""
    t2 = op["traits"][1] if len(op["traits"]) > 1 else ""
    way, hint = classify_way(op)
    amount, cap_round, cap_battle = parse_numbers(t1)
    pos, pos_hint = parse_position(t1)
    return {
        "name": op["name"],
        "tier": op["tier"],
        "covenants": op["covenants"],
        "traitType": op["traitType"],
        "trait": t1,
        "traitElite": t2,
        "way": way,
        "wayHint": hint,
        "amount": amount,
        "capRound": cap_round,
        "capBattle": cap_battle,
        "position": pos,
        "positionHint": pos_hint,
    }


def effect_thresholds(effect):
    """从盟约效果里抓「每叠加 N 层 / 达到 N 层 / 在场 N 名」这类阈值。"""
    layers = [int(x) for x in re.findall(r"(?:每叠加|达到|每)(\d+)层", effect)]
    evolve = [int(x) for x in re.findall(r"在场(\d+)名不同", effect)]
    return sorted(set(layers)), (max(evolve) if evolve else 6)


PHASES = [
    ("发育期", "1~3", "攒钱"),
    ("激活期", "4~6", "凑齐 3 名"),
    ("叠层期", "7~10", "把层数推过阈值"),
    ("成型期", "11~13", "凑 6 名质变"),
    ("决战期", "14~15", "BOSS 战"),
]


def make_rhythm(cov, members, cores, terminals, layer_thresholds):
    name = cov["name"]
    low = [m["name"] for m in members if m["tier"] and m["tier"] <= 2][:5]
    cores3 = [c["name"] for c in cores[:3]]
    six = [m["name"] for m in members if m["tier"] and m["tier"] >= 5][:2]
    first_layer = layer_thresholds[0] if layer_thresholds else None
    cap_sum = sum(c["capRound"] or 0 for c in cores)
    rows = []
    rows.append(
        {
            "phase": "发育期",
            "range": "1~3",
            "goal": "别急着锁阵容",
            "points": [
                "这三回合只要盯一件事：手上留 2 名以上【%s】" % name,
                "低阶便宜货优先：" + ("、".join(low) if low else "本盟约 1~2 阶成员"),
                "装备先别买，钱要留着凑人数——3 名在场才是激活的前提",
            ],
        }
    )
    rows.append(
        {
            "phase": "激活期",
            "range": "4~6",
            "goal": "第 6 回合前激活",
            "points": [
                "【%s】需要 %d 名同时在场才激活，这是本局第一条生死线" % (name, cov["activate"]),
                "激活之后层数从 0 开始爬，越早激活，后面每一回合都在吃复利",
                "如果第 6 回合还凑不齐，先买人、别升级、别刷装备",
            ],
        }
    )
    p3 = ["把叠层核心摆上去：" + ("、".join(cores3) if cores3 else "见上方叠层核心表")]
    if cap_sum:
        p3.append("这批人特质写的每回合上限加起来是 %d 层/回合（理论值，实战执行率远低于此）" % cap_sum)
    if first_layer:
        p3.append("第 10 回合前后，把【%s】层数顶过 %d 层——这是它效果里的下一个阈值" % (name, first_layer))
    else:
        p3.append("这个盟约没有写死的层数阈值，层数就是纯线性收益，能叠就叠")
    rows.append({"phase": "叠层期", "range": "7~10", "goal": "冲层", "points": p3})
    rows.append(
        {
            "phase": "成型期",
            "range": "11~13",
            "goal": "触发质变",
            "points": [
                "在场 %d 名「不同」【%s】干员会质变，注意是不同干员，重复上阵不算"
                % (cov.get("evolveCount") or 6, name),
                "补第 5、6 名的时候优先补高阶级（%s），既能凑数又能打输出"
                % ("、".join(six) if six else "Ⅴ~Ⅵ 阶成员"),
                "这一阶段换人成本最高，尽量用整备区/刷新类特质去凑，别拆已成型的主力",
            ],
        }
    )
    rows.append(
        {
            "phase": "决战期",
            "range": "14~15",
            "goal": "BOSS 战",
            "points": [
                "第 14 回合起是 BOSS 战，届时不看层数速度，只看成型度",
                "输出终端：" + ("、".join(terminals) if terminals else "本盟约高阶级成员"),
                "打不过通常不是站位问题，而是 11~13 回合没把层数推起来",
            ],
        }
    )
    return rows


EQ_AXES = [
    ("攻击力", ["攻击力"]),
    ("攻击速度", ["攻击速度", "攻速"]),
    ("防御力", ["防御力"]),
    ("生命值", ["生命值", "生命上限"]),
    ("技力", ["技力", "技能"]),
]


def related_equipment(cov_effect, equipment, limit=6):
    axes = [label for label, keys in EQ_AXES if any(k in cov_effect for k in keys)]
    if not axes:
        return [], axes
    hits = []
    for e in equipment:
        score = sum(1 for label, keys in EQ_AXES if label in axes and any(k in e["effect"] for k in keys))
        if score:
            hits.append((score, e["tier"], e))
    hits.sort(key=lambda x: (-x[0], -x[1]))
    return [h[2] for h in hits[:limit]], axes


def main():
    parsed = json.load(open(SRC, encoding="utf-8"))
    ops = [enrich_operator(o) for o in parsed["operators"]]
    by_name = {o["name"]: o for o in ops}
    equipment = parsed["equipment"]
    strategies = parsed["strategies"]
    covenants = parsed["covenants"]

    for cov in covenants:
        members = [by_name[n] for n in cov["operators"] if n in by_name]
        # 阶级优先用盟约卡片里的标注，其次用干员库分组
        for m in members:
            t = cov["tiers"].get(m["name"])
            if t:
                m["tier"] = t
        members.sort(key=lambda m: (m["tier"] or 9, m["name"]))
        cores = [m for m in members if m["way"] not in ("不叠层", "整备收益", "售出收益")]
        cores.sort(
            key=lambda m: (
                -(m["capRound"] or 0),
                -(m["amount"] or 0),
                m["tier"] or 9,
            )
        )
        thresholds, evolve = effect_thresholds(cov["effect"])
        cov["evolveCount"] = evolve
        cov["layerThresholds"] = thresholds

        terminals = [m["name"] for m in members if (m["tier"] or 0) >= 5]
        terminals.sort(key=lambda n: (-(by_name[n]["tier"] or 0), -(by_name[n]["amount"] or 0), n))

        positions = [m for m in members if m["position"]]
        eq, axes = related_equipment(cov["effect"], equipment)

        # 搭配小盟约：成员身上同现的「附加盟约」按出现次数排序
        pair_counter = Counter()
        extra_names = {c["name"] for c in covenants if c["kind"] == "extra"}
        for m in members:
            for c in m["covenants"]:
                if c in extra_names and c != cov["name"]:
                    pair_counter[c] += 1
        pairs = [{"name": k, "count": v} for k, v in pair_counter.most_common(6)]

        # 反向：这个「附加盟约」的人主要挂在哪些「核心盟约」上（只对附加盟约有意义）
        core_names = {c["name"] for c in covenants if c["kind"] == "core"}
        home_counter = Counter()
        for m in members:
            for c in m["covenants"]:
                if c in core_names and c != cov["name"]:
                    home_counter[c] += 1
        cov["homeCores"] = [
            {"name": k, "count": v} for k, v in home_counter.most_common(4)
        ]

        strat = [
            s
            for s in strategies
            if ("【%s】" % cov["name"]) in s["effect"] or ("【%s】" % cov["name"]) in s.get("unlock", "")
        ]

        cov["members"] = members
        cov["cores"] = cores
        cov["terminals"] = terminals
        cov["positionTips"] = [
            {
                "name": m["name"],
                "tier": m["tier"],
                "position": m["position"],
                "hint": m["positionHint"],
                "trait": m["trait"],
            }
            for m in positions
        ]
        cov["pairs"] = pairs
        cov["strategies"] = strat
        cov["equipment"] = eq
        cov["equipmentAxes"] = axes
        cov["noMembers"] = len(members) == 0
        cov["rhythm"] = [] if cov["noMembers"] else make_rhythm(cov, members, cores, terminals, thresholds)

    counts = parsed["meta"]["counts"]
    data = {
        "meta": {
            "title": "卫戍协议·规程 盟约流派指南",
            "subtitle": "别背阵容，先搞懂第几回合该叠到什么程度",
            "source": parsed["meta"]["source"],
            "sourceUrl": parsed["meta"]["sourceUrl"],
            "counts": {
                "operators": counts["operators"],
                "covenants": counts["covenants"],
                "core": counts["core"],
                "extra": counts["extra"],
                "equipment": counts["equipment"],
                "strategies": counts["strategies"],
            },
            "rounds": {"total": 15, "bossFrom": 14},
            "disclaimer": "节奏表是教学向估算（按激活门槛、层数阈值与 14~15 回合对局长度推导），不是逐回合战力模拟。",
        },
        "covenants": covenants,
        "operators": ops,
        "equipment": equipment,
        "strategies": strategies,
    }

    js = (
        "/* 自动生成，请勿手改。源：tools/build_data.py + tools/build_site_data.py */\n"
        "window.SP_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(js)

    print("wrote", OUT, os.path.getsize(OUT), "bytes")
    print("counts", data["meta"]["counts"])
    for c in covenants[:3] + covenants[10:12]:
        print(
            " %s(%s) 成员%d 叠层核心%d 位置%d 策略%d 装备%d"
            % (
                c["name"],
                c["kind"],
                len(c["members"]),
                len(c["cores"]),
                len(c["positionTips"]),
                len(c["strategies"]),
                len(c["equipment"]),
            )
        )


if __name__ == "__main__":
    main()
