# 英说点读 1.0.38 交接说明

网页标签图标已于 2026-11-28 换成英说点读官方图标（先前 `index.html` 使用空 favicon `data:,`）。备份：`C:\PayPal\codex\english-pointread-release-backups\before-favicon-202611282139`。此为 H5 热修，未升 Android 版本。

日期：2026-11-28（Asia/Shanghai，UTC+8）
仓库：https://github.com/kuhbsgeop/english-pointread
本机正式目录：`/Users/weibin/文档/Codex/english-pointread`
本次发布工作区（独立 worktree，避免覆盖正式目录里未提交的改动）：`/Users/weibin/文档/Codex/english-pointread-release-1.0.38`

本文说明已上线的 1.0.38、03/13 新图、词目录翻页，以及如何继续 35–59。1.0.37 的交接仍保留在 `HANDOFF_1.0.37.md`。更细的制作步骤见 `记忆宫殿图/制作材料/MEMORY_PALACE_IMAGE_GUIDE.md` 与 `记忆宫殿图/制作材料/README.md`。

## 已上线（1.0.38，2026-11-28 21:22–21:26 Asia/Shanghai）

- H5：https://www.liangziheikeji.com/english-pointread/?v=20261128-palace-138
  - `index.html` SHA-256：`b3a7e7d8b2a2a7f21175768ff5b4569bce37567039f3230f916dca5490b5f490`
  - `assets/palace_scenes.js` SHA-256：`42651454554be7605bc34ad006b72e8a015e27ce59a8ca39d37ddb835fac21b0`
- 安卓：1.0.38 / versionCode 39
  - 安装包：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.38.apk
  - 字节：29464614
  - APK SHA-256：`8ef6531f461d869184ba40c8f8906c95540904a9bb727198259e5cfcd46956a9`
  - 证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`（与以往正式证书相同）
  - 本机副本：`~/.config/english-communication-ielts/releases/EnglishCommunicationIELTS-1.0.38.apk`
  - OTA：https://www.liangziheikeji.com/english-pointread/app/latest.json（公网哈希与本地一致）
- 微信开发版 **1.0.30 已上传、未提审**。AppID：`wxe4d3fc54862089bc`。成功标志：`upload:done`、`FINAL_ENGLISH_UPLOAD_DONE=1.0.30`。web-view 指向 `?v=20261128-palace-138`。不要提交审核，不要使用银享惠的 AppID 或密钥。
- 主题 01–34 的记忆宫殿点读仍在线（16 拆成两张）。**03、13 已换成更亮的新图**，旧暗版已从生产替换。13 使用词卡位置修正后的定稿（name 在名章矮凳正上方，any 在睡莲碗正上方）；词 ID 保持线上的 `w4_*`，音频文件未改动。第 35 题及之后尚未上图（`palace_35_review.webp` 仍为 404）。
- 主题词目录页已加上「上一主题 / 下一主题」，不必先回到总目录即可切换主题。第一个主题不能再往前，最后一个不能再往后。

### 生产图哈希（与本地一致，且不同于旧暗版）

- `palace_03_review.webp`：`3e6076d5745a3222c7f7cff0bcdbece3ed8d02e3d80ad626dbad84e81fed3f31`（579464 字节）
- `palace_03_bg.webp`：`3e374b782cdd34e23da24ca3664a1a6fd1961dfcf5c48d667ff0b5f5d0604782`（562884 字节）
- `palace_13_review.webp`：`949fb6da1a74c7dcba22ecc1265b0ea91ae56a4858813138507b904339a0a45c`（469140 字节）
- `palace_13_bg.webp`：`748d1d3f845d8c2139e04bfd4a1a4d34b924704e0fcce9fc0ad09a8aa60c26c4`（455922 字节）

抽查音频未覆盖：`w_man.mp3`、`w4_name.mp3`、`w_water.mp3` 的公网 SHA-256 与发布前本地文件一致。

## 备份

- IIS 网页备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.38-202611282122`
- 上一份 `latest.json` 另存为：`C:\PayPal\codex\english-pointread\app\latest.json.bak-1.0.37-before-1.0.38`
- 微信小程序备份：`C:\PayPal\codex\english-pointread-release-backups\mini-before-20261128.138-202611282126`
- 暂存目录（Windows）：`C:\PayPal\codex\english-pointread-staging\1.0.38`

## 分支与 PR（不要误并生产分支）

- 1.0.38 完整内容在分支 `release/ying-shuo-1.0.38-20261128`（含 PR #17 的目录翻页，以及 03 v4、13 修正后的新图和交接文件）。
- 基线是 `cursor/topic-catalog-prev-next-9f08`（PR #17），再往上是 `cursor/palace-01-34-pointread-2d44`（1.0.37 / `0d1e747`）。
- 生产分支仍是 `content/ielts-v3-20261114`。未经明确要求，不要把本分支并入或强推到该生产分支。
- 签名与微信密钥只放在发布机 `~/.config/english-communication-ielts/` 和 Windows `C:\PayPal\codex\keys\`，不进仓库。不要提交 `signing.env`、jks、微信私钥、`local.properties`、APK 或构建产物。

## 图片标准（相对 1.0.37 的补充）

制作与验收时至少检查这些（其余仍以 `HANDOFF_1.0.37.md` 的「图片标准」为准）：

- **不要做太暗的图**。03、13 旧暗版已替换：03 为初夏晴天的住宅前院，13 为阳光下的喷泉戏水广场。
- 场景不要与已有题重复。融合宜自然，可参考 25–27、31–33；少做 05、07、08 那种生硬拼接。
- 词卡必须贴在对应物品正上方，不要漂在空地上。13 曾有一版 name / any 词卡不准，已作废，源文件在 `记忆宫殿图/13/旧版-v2-词卡调整前/`。不要再用那一版上线。
- 主题 13 源文件里的词 ID 必须写成线上的 `w4_*`（例如 `w4_me`、`w4_name`），不要改成 `w_*`，否则会对不上已有音频。
- 按词表目录顺序摆放；单题超过 20 个词时最多拆成两张；底图禁止文字、字母、音标、数字序号、箭头或连接线；开发画布 2560×1440；发布用 WebP 质量 88。

## 进度

- **01–34**：点读已上线。其中 03、13 以 1.0.38 的新图为准。源文件在 `记忆宫殿图/01` … `34`（16 为两张）。生产 webp 在 `assets/scenes/`。03 旧暗版在 `记忆宫殿图/03/旧版-v3/`。
- **35–39**：已开始但尚未验收，也未写入 `记忆宫殿图/`，更未进入生产。材料在 `记忆宫殿图/制作材料/drafts-35-39/`。细节仍见 `HANDOFF_1.0.37.md`。
- **40–59**：未开始制图。美式 IPA 尚未补全，见 `记忆宫殿图/制作材料/missing_ipa_40-59.json`。
- 本次发布**没有**开始 35 及之后的新图生成。继续制图前请先读本说明和 1.0.37 交接中的「如何继续 35–59」。

## 如何继续 35–59

1. 先读本说明和 `记忆宫殿图/制作材料/README.md`，再按标准续做，不要把未验收草稿直接当定稿，也不要覆盖已上线的 01–34 生产 webp。
2. 续做 35–39：从 `制作材料/drafts-35-39/` 接着改。验收通过后，按 01–34 的目录结构写入 `记忆宫殿图/35` …，包含 `background.jpg`、`review.jpg`、`spots.json`、`mapping.md`。
3. 开始 40–59 前，先按既有宽式风格补全 `american_ipa.json`。
4. 新图先只放进 `记忆宫殿图/`。发布前不要覆盖 `assets/scenes/` 里已发布的 webp。发布与签名仍只在发布机进行（JDK 17 + Gradle 8.9，系统 Gradle 9 不兼容 AGP 8.7.3；Maven 可用阿里云镜像）。
5. 本机正式目录若仍停在 `cursor/palace-01-34-pointread-2d44` 且有未提交的 03/13 源图，不要用 `reset --hard` 覆盖。需要切到本发布分支时，请另开 worktree，或先妥善处理未提交改动。
