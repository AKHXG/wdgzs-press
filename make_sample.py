#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成一份「未登记」样张：码打入页脚与隐形层，但不写台账。
用途：测试验真站的 NO MATCH 分支，以及说明「私自派生的副本长什么样」。
"""
import os, hashlib
import pymupdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MASTER = os.path.join(ROOT, "out", "小说写作全谱.pdf")
DIST = os.path.join(ROOT, "dist")
B36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CODE_PREFIX = "C-0001-9001"


def b36(n, w=2):
    s = ""
    while n:
        s = B36[n % 36] + s
        n //= 36
    return s.rjust(w, "0")


h = int(hashlib.sha1(CODE_PREFIX.encode()).hexdigest(), 16)
code = CODE_PREFIX + "-" + b36(h % 1296)

doc = pymupdf.open(MASTER)
for page in doc:
    r = page.rect
    page.insert_text((r.x0 + 30, r.y1 - 34), code, fontsize=5,
                     fontname="helv", color=(0.82, 0.80, 0.76), overlay=True)
d = doc[2]
d.insert_text((40, 94), "COPYCODE %s LICENSED-TO 未知持有人 LEVEL 1" % code,
              fontsize=6, fontname="china-s", color=(1, 1, 1), render_mode=3, overlay=True)

os.makedirs(DIST, exist_ok=True)
out = os.path.join(DIST, "小说写作全谱-%s.pdf" % code)
doc.save(out, garbage=3, deflate=True)
doc.close()
print("unregistered sample:", code, "->", out, "(%.2f MB)" % (os.path.getsize(out) / 1048576))
print("已确认不在 registry.json 中：", code not in open(os.path.join(ROOT, "press", "registry.json"),
                                                      encoding="utf-8").read())
