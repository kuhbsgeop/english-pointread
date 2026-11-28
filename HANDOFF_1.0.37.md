# 英语点读 1.0.37 交接说明

日期：2026-11-28（Asia/Shanghai，UTC+8）
仓库：https://github.com/kuhbsgeop/english-pointread
本机正式目录：`/Users/weibin/文档/Codex/english-pointread`

本文说明当前已上线内容、图片标准、35–59 进度，以及如何在不破坏生产资源的前提下继续制图。更细的制作步骤见 `记忆宫殿图/制作材料/MEMORY_PALACE_IMAGE_GUIDE.md` 与 `记忆宫殿图/制作材料/README.md`。最新视觉约束以本节「图片标准」为准。

## 已上线（1.0.37）

- H5：https://www.liangziheikeji.com/english-pointread/?v=20261128-palace-137
- 安卓：1.0.37 / versionCode 38
  - 安装包：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.37.apk
  - APK SHA-256：`bb99113ea9472084b0b4ca1b81b3e09e709415b0e46e9b31659a58d87bb8feac`
  - 证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`
- 主题 01–34 的记忆宫殿点读已上线（16 拆成两张）。第 35 题及之后尚未上图。
- 微信开发版 1.0.30 **尚未上传**。上传脚本在 Windows 机器：`C:\PayPal\codex\english-pointread-staging\1.0.37\run-mini.ps1`。AppID：`wxe4d3fc54862089bc`。只上传开发版，不提交审核。从 iMac 执行：`ssh -4 paypal-win`，再跑上述脚本。

## 分支与 PR（不要误并生产分支）

- 已上线网页/安卓对应代码在分支 `cursor/palace-01-34-pointread-2d44`（本交接提交会追加在该分支上）。
- 对应 [PR #16](https://github.com/kuhbsgeop/english-pointread/pull/16)，**尚未 merge**。
- 生产分支仍是 `content/ielts-v3-20261114`（当前仍为 1.0.36，`d90803c`）。未经明确要求，不要把本分支并入或强推到该生产分支。
- 签名与微信密钥只放在发布机 `~/.config/english-communication-ielts/`，不进仓库。不要提交 `signing.env`、jks、微信私钥、`local.properties` 或该配置目录中的任何内容。

## 图片标准

制作与验收时至少检查这些：

- 按词表**目录顺序**摆放，路线为顺时针、自然融景（不要摆成过分规整的正圆；以主题 04 的自然圆弧为参照）。
- 单词卡在对应物品**正上方**，引导红点在卡片下方、落在物品焦点上（红点在卡下，不画在物品中心当贴纸）。
- 中文直义为主（用具象物表达词义）；仅在直义不够记、或词本身困难时，才加中文谐音物。
- 普速、日间自然光，实景摄影质感，中央留出通道，道具沿外围单圈排开。
- **场景多元化**：避免连续多题都是同类空房间；物品要放在该场景本来就有的合理承载上（地面、床、椅、架、推车等）。25–29 第二版可作为场景多样性参考。
- 单题超过 20 个词时，最多拆成两张（已有先例：16 为 `16-1` / `16-2`）。
- 底图禁止出现文字、字母、音标、数字序号、箭头或连接线；词卡和红点由脚本后期叠加。
- 开发画布 2560×1440（16:9）。发布用 webp 在发布时再导出，不要直接改已经上线的生产文件。

## 进度

- **01–34**：已冻结，源文件在 `记忆宫殿图/01` … `34`（16 为两张）。点读已随 1.0.37 上线。生产 webp 在 `assets/scenes/`，由 PR #16 提供，不要用未验收草稿覆盖。
- **35–39**：已开始但**尚未验收**，也未写入 `记忆宫殿图/`，更未进入生产。材料在 `记忆宫殿图/制作材料/drafts-35-39/`。
  - 开始于 2026-11-22 12:46（Asia/Shanghai）。IPA 已扩充到 604 条，覆盖 01–39；11 条为人工取舍，见该目录中的 provenance 与 `ipa_manual_fixes_35-39.json`。
  - 预定场景：35 帆船甲板、36 红色谷仓、37 室内泳池、38 体育馆、39 极地科考站雪地。
  - 35：`gen/35_gen3.jpg` 被选为底图候选（单排舱顶），当时认为不需要再做 plate。
  - 36–38：已有合成底图 `out/36_bg.jpg`、`out/37_bg.jpg`、`out/38_bg.jpg`，仍待按标准验收和补坐标。
  - 39：只有 `gen/39_gen1.jpg` 与 `gen/39_plate.jpg`，没有 `out/` 底图。
  - `progress_35-39.md` 写到当天 12:56；目录里最后的文件活动是 13:01（Asia/Shanghai）的 38 底图与检查切图。此后未发现继续制作的记录。中间检查用的 `grid/` 切图未收入仓库。
- **40–59**：未开始制图。美式 IPA 尚未补：共 782 词缺失，按主题完整列表见 `记忆宫殿图/制作材料/missing_ipa_40-59.json`。词表在 `topics.json`。主题 40 为 15 词（一张即可）；41–59 均超过 20 词，需各拆成最多两张（59 为 22 词）。

## 如何继续 35–59

1. 先读本说明和 `记忆宫殿图/制作材料/README.md`，再按标准续做，不要把未验收草稿直接当定稿。
2. 续做 35–39：从 `制作材料/drafts-35-39/` 的计划、提示词、`gen/` 与 `out/` 接着改。验收通过后，按 01–34 的目录结构写入 `记忆宫殿图/35` …（若拆两张则用 `35-1` / `35-2` 这种形式），包含 `background.jpg`、`review.jpg`、`spots.json`、`mapping.md`。
3. 开始 40–59 前，先按既有宽式风格补全 `american_ipa.json`（可参考 `drafts-35-39/ipa.py` 与 35–39 的 CMU 校对流程）。部分词在 `topics.json` 里仍是英式音标，点读应以美式 IPA 文件为准。
4. 路线与叠加脚本在 `记忆宫殿图/制作材料/scripts/`，包括 `arc_layout.py`、build/compose 脚本、`layout_check.py` 和 `tools/route_preview.py`。`manifest.json` 记录了 01–34 的 `currentBest`，`nextBatchStartsAt=35`。
5. **新图先只放进 `记忆宫殿图/`。** 发布前不要覆盖 `assets/scenes/` 里已发布的 webp，也不要改生产分支上的旧图。发布流程与签名仍只在发布机进行。
6. 本机若还要同步未提交的旧草稿，备份在：
   - 目录：`/Users/weibin/文档/Codex/english-pointread-wip-backup-20261128/`
   - 本地分支（未推送）：`wip/local-before-1.0.37-sync-20261128`（`30b092d`）
   那是 1.0.36 工作区上 2026-11-15 的 `palace_scenes.js` 与 01/02/03/05 webp 本地修改，与已上线 1.0.37 不同，不要误当成当前生产文件。
