#!/usr/bin/env python3
"""《没钱修什么宗门？先收租》成稿自动核查。

用法: python3 账目核查.py 第01章.md 第02章.md [...]
只做机器能判定的事:字数、租金算术、债务口径前后是否一致、
关键人物修为提及。味道与情节仍由编辑人工判断。
未拍板项(茶水费保留与否、姜小满修为)只报警,不替作者锁定。
"""
import re, sys
from pathlib import Path

# 已确认/已出现的账目基准(改口径时只改这里)
RENTS = {"上等": 120, "中等": 80, "下等": 50}   # 每档3间
ROOMS_PER_TIER = 3
TREASURY = 7          # 库房灵石
DEBT_BASE = 3000      # 原债
TEA_FEE = 50          # 第1章钱通加的宽限茶水费(是否保留待拍板)

CN = {"三千零五十": 3050, "三千": 3000, "两千八百五十七": 2857,
      "两千八百五": 2850, "一百四十三": 143, "七百五": 750}

def find_all(text, pat):
    return [(m.start(), m.group(0)) for m in re.finditer(pat, text)]

def line_of(text, pos):
    return text.count("\n", 0, pos) + 1

def check(paths):
    monthly = sum(RENTS.values()) * ROOMS_PER_TIER
    first_period = monthly * 4  # 押一付三
    out = [f"租金算术: (120+80+50)x3 = {monthly}/月,押一付三首期 = {first_period}"]
    assert monthly == 750 and first_period == 3000
    seen_3050 = False
    for p in paths:
        t = Path(p).read_text(encoding="utf-8")
        chars = len(re.sub(r"\s", "", t))
        out.append(f"\n{p}: {chars} 字" + ("  ⚠ 超4000,考虑拆章或强约束提示词" if chars > 4000 else ""))
        hits = sorted((pos, phrase, val) for phrase, val in CN.items()
                      for pos, _ in find_all(t, phrase)
                      if not (phrase == "三千" and t[pos+2:pos+5] == "零五十")
                      and not (phrase == "两千八百五" and t[pos+5:pos+7] == "十七"))
        for pos, phrase, val in hits:
            out.append(f"  L{line_of(t,pos)} 出现「{phrase}」={val}")
            if val == DEBT_BASE + TEA_FEE:
                seen_3050 = True
            elif val == DEBT_BASE and seen_3050 and "收" in t[max(0,pos-30):pos+30]:
                out.append(f"  ⚠ L{line_of(t,pos)}:前文已立3050(含茶水费),此处收债又按3000算——口径冲突,待拍板")
        for pos, m in find_all(t, r"-143|一百四十三")[:1]:
            gap_3000 = DEBT_BASE - 2857
            gap_3050 = DEBT_BASE + TEA_FEE - 2857
            out.append(f"  L{line_of(t,pos)} 缺口143:仅当债务=3000成立(3000-2857={gap_3000});"
                       f"若保留茶水费应为{gap_3050}")
        for pos, m in find_all(t, r"姜小满[^。\n]{0,40}(练气大圆满|筑基初期)|(练气大圆满|筑基初期)[^。\n]{0,40}姜小满"):
            out.append(f"  ⚠ L{line_of(t,pos)} 姜小满修为提及「{m}」——与已确认人设(筑基初期)核对,待拍板")
        # 她卡在练气大圆满的剑意瓶颈一类间接表述
        for pos, m in find_all(t, r"卡在练气大圆满"):
            out.append(f"  ⚠ L{line_of(t,pos)} 「卡在练气大圆满」——姜小满修为与已确认筑基初期冲突,待拍板")
    return "\n".join(out)

if __name__ == "__main__":
    print(check(sys.argv[1:]))
