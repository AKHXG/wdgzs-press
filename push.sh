#!/usr/bin/env bash
# 在 Termux / Linux 上执行：bash push.sh [仓库名]
set -e
REPO="${1:-wdgzs-press}"
git init -q
git add .
git commit -m "WDGZS press: 副本码台账与验真站" || true
command -v gh >/dev/null || { echo "先装 gh：pkg install gh -y"; exit 1; }
gh auth status >/dev/null 2>&1 || gh auth login
gh repo create "$REPO" --public --source=. --push
echo "仓库已建。到 Settings → Pages → main /(root) 开启站点。"
