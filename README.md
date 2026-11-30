# 卫戍协议·规程 盟约流派指南

在线体验：**https://cresant-kua.github.io/weishu-covenant-guide/**
（仓库：https://github.com/Cresant-kua/weishu-covenant-guide）

<img src="qrcode.png" width="150" alt="扫码在手机上打开" align="right" />

《明日方舟》自走棋玩法「卫戍协议·规程」赛季的新手向**盟约（羁绊）教学工具**。
纯前端单页 H5，移动端优先，双击 `index.html` 就能打开，不需要服务器、不需要构建。

> 核心主张：**盟约计算器不是帮玩家算数字，而是帮玩家理解「第几回合前要叠到什么盟约」这条经济竞速线。**
> 它教「怎么玩」，不教「抄什么阵容」。

## 快速开始

```
双击 index.html
```

- 想换端口/手机预览：任意静态服务器指向本目录即可（例如 `python -m http.server`）。
- QQ / 微信内置浏览器、iOS Safari、Chrome 均可直接打开。
- 全站无外链图片，只有文字数据，离线可用。
- **发布到网上**：见 [docs/发布指南.md](docs/发布指南.md)（GitHub Pages / Netlify Drop / 局域网预览）。

## 信息架构（v5）

| 层级 | 内容 |
|---|---|
| 阵营流派卡 | 10 条核心盟约（炎 / 萨尔贡 / 维多利亚 / 谢拉格 / 阿戈尔 / 叙拉古 / 卡西米尔 / 乌萨斯 / 伊比利亚 / 莱塔尼亚） |
| 特质小盟约 | 16 条附加盟约（精准 / 迅捷 / 灵巧 / 坚守 / 助力 / 远见 / 奇迹 / 投资人 / 突袭 / 不屈 / 调和 / 协防干员 / 独行 / 绝技 / 聚合 / 奥术） |
| 干员检索 | 143 名参战干员，按阶级排序 + 名称/盟约筛选 |
| 装备 · 策略 | 70 件装备（按等阶分组）、61 条开局策略 |
| 全局搜索 | 顶栏放大镜：干员 / 盟约 / 装备混搜 |
| 关于 | 首页底部「关于这个工具」：四版迭代表、数据口径、已知局限 |
| 配色方案 | 默认 **暖白 · 沙盘**（`sand`）；另有 5 套主题可用 `?theme=sea\|navy\|graphite\|moss\|sky` 切换，对比页 [themes.html](themes.html)，说明见 [docs/配色方案.md](docs/配色方案.md) |

每张阵营卡包含 7 个字段：

1. **盟约效果与激活条件**（3 名在场激活 / 6 名不同干员质变，效果原文逐字保留）
2. **回合节奏表**：发育期 1~3 → 激活期 4~6 → 叠层期 7~10 → 成型期 11~13 → 决战期 14~15（BOSS）
3. **叠层核心干员**：一人一行，标注叠层方式与每回合 / 每场叠层上限
4. **摆放要点**：位置敏感干员一人一句白话站位规则
5. **搭哪些小盟约**：按成员同现次数排序
6. **开局策略**：点名本盟约的策略 + 解锁条件
7. **输出终端 + 关联装备**：Ⅴ~Ⅵ 阶成员作为后期终端，装备按属性轴关键词匹配

## 目录结构

```
index.html              页面骨架（含搜索 / 干员详情 / 关于 三个弹层）
favicon.svg             站点图标
og-image.png            社交分享图（1200×630）
src/style.css           样式（深色军事科幻风，默认 375px 视图）
src/data.js             自动生成：全部数据 + 派生字段（约 450KB）
src/main.js             交互逻辑（原生 JS，classic script，file:// 可用）
data/raw_wikitext.txt   PRTS 原始 wikitext 快照
data/parsed.json        解析后的结构化 JSON
docs/发布指南.md         三种上线方式 + 发布前检查清单
docs/作品说明.md         一页纸作品说明（简历/作品集附件）
tools/fetch_raw.py      抓取原始 wikitext
tools/build_data.py     wikitext → parsed.json
tools/build_site_data.py parsed.json → src/data.js（含派生字段）
tools/make_og.py        生成社交分享图
tools/make_qr.py        生成线上二维码（屏幕版 + 打印版，含 OpenCV 回读校验）
tools/make_theme_sheet.py 把 6 套配色截图拼成一张对比图
tools/pack_site.py      打一份只含站点文件的 zip（拖拽上传用）
tools/smoke.js          无浏览器冒烟测试（最小 DOM 桩跑渲染）
themes.html             配色方案对比页（不参与主流程，可直接访问）
screenshots/            页面截图
screenshots/themes/     6 套配色 × 首页/阵营卡 截图 + 对比大图
weishu-guide-site.zip   可直接拖进 Netlify Drop 的站点包（git 忽略）
```

## 发布

三种方式、各自代价和步骤写在 **[docs/发布指南.md](docs/发布指南.md)**，简单说：

- **GitHub Pages**（推荐）：仓库已 `git init` 并完成首次 commit，只差一个远程仓库 + `git push` + 在 Settings → Pages 选 `main / root`；
- **Netlify Drop**：把 `weishu-guide-site.zip` 拖进 <https://app.netlify.com/drop>；
- **局域网预览**：`python -m http.server 8080`。

站点全部使用相对路径，部署在子目录（`用户名.github.io/仓库名/`）不需要改任何代码。

## 数据来源与处理

- 原始数据：**PRTS.wiki**〔卫戍协议·规程 / PRTS盟约记录〕页面（客户端公开数据整理），
  抓取的是 wikitext 源码而不是渲染后的 HTML，避免手抄。
- 解析：`tools/build_data.py` 用大括号配平的模板解析器拆出 26 条盟约、143 名参战干员的
  盟约与特质、61 条策略、70 件装备，并清洗 `{{color}}`/`<br>`/`{{术语}}` 等 wiki 标记。
- 派生字段（`tools/build_site_data.py`，全部来自特质原文的规则解析，不写死数值）：
  - **叠层方式**：按特质前缀 `<获得时>` / `<战斗中>` / `<休整期结束时>` / `<进入休整期时>` 等与关键词分类；
  - **叠层上限**：正则提取「每回合至多叠加 N 层」「每场战斗至多叠加 N 层」；
  - **位置敏感**：提取「身前一格」「身后一格」「周围四格」「周围八格」「同一行」「相邻」；
  - **搭配小盟约**：统计成员身上同现的附加盟约次数；
  - **输出终端**：本盟约 Ⅴ~Ⅵ 阶成员；
  - **关联装备**：按盟约效果涉及的属性轴（攻击力 / 攻速 / 防御 / 生命 / 技力）做关键词匹配。
- **诚实标注**：节奏表的阶段目标是教学向估算（按激活门槛、层数阈值与 14~15 回合对局长度推导），
  页面与关于页都标明「估算」，不伪装成逐回合模拟。

## 重建 / 更新流程

```powershell
python tools/fetch_raw.py        # 1. 重新抓 PRTS 原文
python tools/build_data.py       # 2. wikitext -> data/parsed.json
python tools/build_site_data.py  # 3. parsed.json -> src/data.js
```

赛季更替后重跑这三步即可；若 PRTS 页面模板改名（`卫戍协议/盟约` 等），只需改 `build_data.py` 里的模板名。

## 自检

```powershell
$env:ELECTRON_RUN_AS_NODE=1
& "E:\DeepSeek Harness\DeepSeek Harness.exe" tools/smoke.js
```

冒烟测试用最小 DOM 桩加载 `data.js` + `main.js`，逐项检查：

- 数据完整性（26 张卡必备字段、节奏表 5 段、每名核心干员有叠层方式）
- 首页 / 列表页 / 26 张卡逐卡渲染，且渲染结果无 `undefined` / `[object Object]` / `NaN`
- 干员列表 143 行、装备库 70 件
- 渲染出的 HTML 标签配平

## 与旧交接文档的差异

| 项 | 旧文档 | 本版实际 |
|---|---|---|
| 开局策略 | 44 条 | **61 条**（以 PRTS 当前页面为准，页面显示真实数量） |
| 数据资产 | 旧环境的 `/mnt/agents/output/…zip` | 本机不存在，故从原始数据重新生成（可复现，见上「重建流程」） |
| 技术形态 | index.html + src/data.js + src/main.js | 一致，另加 `src/style.css`、`tools/`、`screenshots/` |

## 已知局限

- 节奏表未做逐回合战力模拟，达标线需要真实对局数据校准；
- 装备只做流派关联推荐，未做「装备 × 干员」最优匹配；
- 数据为固定快照，赛季更替后需重跑解析脚本。

