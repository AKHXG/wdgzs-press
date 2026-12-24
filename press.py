#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WDGZS 印制台：给每一份电子副本发放唯一副本码，并登记流转台账。

用法：
  python3 press.py issue --to "编辑部" --scope "审读"
  python3 press.py issue --to "读者 A" --scope "个人阅读" --parent C-0001-0002-XX
  python3 press.py list
"""
import os, sys, json, hashlib, argparse, datetime
import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(ROOT, "out", "小说写作全谱.pdf")
PRESS = os.path.join(ROOT, "press")
DIST = os.path.join(ROOT, "dist")
REG = os.path.join(PRESS, "registry.json")
VERSION = "WDGZS-20261223-0001"
HIDDEN = "WUDING-37-7F3A"
B36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LEVEL_NAME = {0: "母版 · 作者自留", 1: "一级授权", 2: "二级授权", 3: "三级授权"}


def load():
    if os.path.exists(REG):
        return json.load(open(REG, encoding="utf-8"))
    return {"version": VERSION, "hidden": HIDDEN, "copies": []}


def save(reg):
    os.makedirs(PRESS, exist_ok=True)
    json.dump(reg, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def b36(n, w=2):
    s = ""
    while n:
        s = B36[n % 36] + s
        n //= 36
    return s.rjust(w, "0")


def check(prefix):
    h = int(hashlib.sha1(prefix.encode("utf-8")).hexdigest(), 16)
    return b36(h % 1296)


def issue(to, scope, parent=None, note=""):
    if not os.path.exists(MASTER):
        sys.exit("母版不存在：" + MASTER)
    os.makedirs(DIST, exist_ok=True)
    reg = load()
    seq = max([c["seq"] for c in reg["copies"]], default=0) + 1
    prefix = "C-0001-%04d" % seq
    code = prefix + "-" + check(prefix)

    if seq == 1:
        level = 0
    elif parent:
        reg_now = load()
        up = [c for c in reg_now["copies"] if c["code"] == parent]
        level = (up[0]["level"] + 1) if up else 1
    else:
        level = 1
    doc = pymupdf.open(MASTER)
    for page in doc:
        r = page.rect
        # 页脚左下的极微副本码：肉眼几乎不可见，放大或检索可见
        page.insert_text((r.x0 + 30, r.y1 - 34), code, fontsize=5,
                         fontname="helv", color=(0.82, 0.80, 0.76), overlay=True)
    # 版权页隐形层：登记身份与授权层级
    d = doc[2]
    d.insert_text((40, 94), "COPYCODE %s LICENSED-TO %s LEVEL %d %s" % (code, to, level, VERSION),
                  fontsize=6, fontname="china-s", color=(1, 1, 1), render_mode=3, overlay=True)

    out = os.path.join(DIST, "小说写作全谱-%s.pdf" % code)
    doc.save(out, garbage=3, deflate=True)
    doc.close()

    rec = {
        "code": code, "seq": seq, "licensee": to, "level": level,
        "level_name": LEVEL_NAME.get(level, "授权副本"),
        "parent": parent, "date": datetime.date.today().isoformat(),
        "scope": scope, "note": note,
        "status": "master" if level == 0 else "valid",
        "file": os.path.basename(out),
        "bytes": os.path.getsize(out),
    }
    reg["copies"].append(rec)
    save(reg)
    print("issued", code, "->", out, "(%.2f MB)" % (rec["bytes"] / 1048576))
    return rec


def listing():
    reg = load()
    print("版本", reg["version"], "· 隐藏编号", reg["hidden"])
    print("%-18s %-4s %-16s %-6s %s" % ("副本码", "号", "受让人", "层级", "范围/日期"))
    for c in reg["copies"]:
        print("%-18s %-4d %-16s %-6d %s %s" % (
            c["code"], c["seq"], c["licensee"], c["level"], c["scope"], c["date"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("issue")
    p.add_argument("--to", required=True)
    p.add_argument("--scope", default="个人阅读")
    p.add_argument("--parent", default=None)
    p.add_argument("--note", default="")
    sub.add_parser("list")
    a = ap.parse_args()
    if a.cmd == "issue":
        issue(a.to, a.scope, a.parent, a.note)
    elif a.cmd == "list":
        listing()
    else:
        ap.print_help()
