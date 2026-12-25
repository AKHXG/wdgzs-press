# WDGZS Press · 副本码印制台

《小说写作全谱》（WDGZS／无定 著）的**副本发放与验真**工具。整站不载任何正文，只做一件事：核对一册电子副本是谁的、经谁授权、现在是否有效。

## 这里有什么

| 文件 | 作用 |
|---|---|
| `index.html` | 验真站单页（自包含，无外链资源，可直接托管） |
| `reg.enc.json` | 加密台账（入库，可公开）：AES-256-GCM 密文，密钥由书上两段编号派生 |
| `registry.json` | 明文台账（**不入库**，只留本地）：每份副本一行，含受让人、层级、上级码、用途、日期、状态 |
| `press.py` | 印制台：从母版派生新副本，打码、登记、落盘 |
| `make_sample.py` | 生成一份"未登记"样张，用于测试 NO MATCH 分支 |
| `seal.py` | 把明文台账封成密文块，供页面内联 |


## 台账为什么加密

页面不内联明文台账，只内联一段密文。密钥由书上的两段编号派生：

```
key = PBKDF2-HMAC-SHA256( norm(总编号) + "|" + norm(隐藏编号), salt, 150000 ) → 32B
blob = AES-256-GCM(key, iv, JSON(台账))
```

谁都能拿到 `index.html` 和 `reg.enc.json`，但没有那本书，派生不出密钥，解不开那张表。第二步输编号时，解密失败即判定编号不符——**加密本身承担了核验**，不靠存哈希。

所以：明文 `registry.json` 只留本地；更新台账的顺序是 `press.py issue` → `seal.py` → `build_site.py` → 推送。漏掉 `seal.py`，页面还是旧台账。

## 三个标识

| 标识 | 位置 | 认定什么 |
|---|---|---|
| 总编号 `WDGZS-20261223-0001` | 版权页「版本号」 | 版次 |
| 隐藏编号 `WUDING-37-7F3A` | PDF 隐形层（选中版权页上方空白可复制） | 这一册书本身 |
| 副本码 `C-0001-000N-XX` | 每页页脚左下极微字 + 隐形层 | 这一份文件，以及它被发给谁 |

## 发一份新副本

```bash
# 母版（只有一份，作者自留）
python3 press.py issue --to "无定书房" --scope "作者自留"

# 一级授权：母版派生
python3 press.py issue --to "编辑部" --scope "内部审读" --parent C-0001-0001-CW

# 二级授权：由一级副本持有人转发
python3 press.py issue --to "读者 A" --scope "个人阅读" --parent C-0001-0002-1A

# 看台账
python3 press.py list
```

每次 `issue` 做三件事：派生新 PDF 到 `dist/`、在页脚与隐形层写入新码、向 `registry.json` 追加一行。层级按上级自动递增（母版 0，其子 1，孙 2），新码的 `parent` 指向上级码——授权链就是这样串起来的。

## 验真流程（站上三步）

1. **总编号**：版权页版本号，认定版次。
2. **隐藏编号**：隐形层里的串，认定这一册。
3. **副本码**：查台账，返回受让人、层级、用途、登记日、上级码、状态，并画出授权链。

命中 → `PASS`，附授权链；未命中 → `NO MATCH`，提示"他人私自派生、码被改写、或属于另一版次"。台账里没有上行，就不是授权链上的副本。

## 发布

```bash
# 站内已内联台账，改完台账要重新生成页面
python3 ../build_site.py      # 或在项目根执行

# GitHub Pages
# Settings → Pages → Deploy from a branch → main / (root)
```

## 用 Termux 推送

```bash
pkg install git gh -y
git init
git add .
git commit -m "WDGZS press: 副本码台账与验真站"
gh auth login          # 走浏览器授权，不要用明文 PAT
gh repo create wdgzs-press --public --source=. --push
```

> **不要把 Personal Access Token 写进命令、脚本或提交历史。** 一旦出现在聊天、截图或仓库里，立即到 GitHub → Settings → Developer settings 吊销重建。

## 这套东西能防什么、不能防什么

**能**：让每份副本可区分、可追溯；私自派生的码对不上台账，一眼可辨；授权转发有层级与上级码，链断即失效。

**不能**：挡不住有人截图、打印、重新排版；也挡不住有人篡改 `registry.json` 后自建一个仿站——所以台账以作者发布的这一份为准，域名之外的一律不算。它是可追溯水印，不是密码学凭证。

## 版权

正文、封面、术语词条著作权归 WDGZS（无定）所有。本站页仅用于副本核验，不含正文，不得转载改编或用于商业培训。

版本 `WDGZS-20261223-0001` · 第一版 2026.12 · 无定书房
