# 英说点读 1.0.40 交接说明

日期：2026-11-29（Asia/Shanghai，UTC+8）
仓库：https://github.com/kuhbsgeop/english-pointread
本机正式目录：`/Users/weibin/文档/Codex/english-pointread`（仍停在 `cursor/palace-01-34-pointread-2d44`，含未提交的宫殿源图，本次未改动该目录）
本次发布工作区（独立 worktree）：`/Users/weibin/文档/Codex/english-pointread-release-1.0.40`

本文说明已上线的 1.0.40（记忆宫殿全屏横屏查看与双指缩放），以及如何回退到 1.0.39。1.0.38 / 1.0.39 的说明仍保留在 `HANDOFF_1.0.38.md` 与 `RELEASE_YING_SHUO_1_0_39_VOCAB_20261129.md`。

## 基线说明（勿按已过时的「线上仍是 1.0.38」操作）

开始发布时，公网已是 **1.0.39**（H5 `?v=20261129-vocab-139`，`index.html` SHA-256 `425995f563aebd685c1137095e5a3c03db3367cd2d969bbdb286446e26ce8689`，安卓 versionCode 40，微信开发版 1.0.31 已上传未提审），不是 1.0.38。PR #22（`cursor/palace-viewer-landscape-zoom-65b0`，`d187ab38e8c2bc73838d55a7b3b72374f1afd799`）原本基于 1.0.38。若直接发布该 PR，会回退主题 60–74。

因此本工作区从已上线的 `release/ying-shuo-1.0.39-20261129`（`c7e792c`）另开分支 `release/ying-shuo-1.0.40-20261129`，再接入同一看图改动。部署提交：`da39e5408b8dbbcb1c9cc9f5e10029cb2628f895`。微信开发版号因此使用 **1.0.32**（1.0.31 已用于 1.0.39）。

## 已上线（1.0.40，2026-11-29 07:13–07:17 Asia/Shanghai）

- H5：https://www.liangziheikeji.com/english-pointread/?v=20261128-viewer-140
  - `index.html` SHA-256：`4922de569c8374cfa0ab60727ff805b896d8112de2305a77dfd99784dd6456fd`（498586 字节）
  - `vocab60.js`、`palace_scenes.js` 与 `PALACE_ASSET_REVISION` 仍为 `?v=20261129-vocab-139`（这些文件与宫殿 webp 未改）
  - `assets/palace_scenes.js` SHA-256：`42651454554be7605bc34ad006b72e8a015e27ce59a8ca39d37ddb835fac21b0`
  - `assets/vocab60.js` SHA-256：`ab643f69722ecf92e5ab00caaa22d267b6f3dec47efec3ab67393308af9a6061`
- 安卓：1.0.40 / versionCode 41，应用名「英说点读」，包名 `com.liangziheikeji.englishpointread`
  - 安装包：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.40.apk
  - 字节：29514292
  - APK SHA-256：`26a903332cd387ed19b49699e63d29d86cf221f0201179fb21828c70e67fff6d`
  - 证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`（与以往正式证书相同）
  - 本机副本：`~/.config/english-communication-ielts/releases/EnglishCommunicationIELTS-1.0.40.apk`
  - OTA：https://www.liangziheikeji.com/english-pointread/app/latest.json（公网哈希与本地一致，versionCode 41，可从 1.0.38 / 1.0.39 升级）
- 微信开发版 **1.0.32 已上传、未提审**。AppID：`wxe4d3fc54862089bc`。成功标志：`upload:done`、`FINAL_ENGLISH_UPLOAD_DONE=1.0.32`。web-view 指向 `?v=20261128-viewer-140`。不要提交审核，不要使用银享惠的 AppID 或密钥。
- 主题 01–34 的记忆宫殿点读仍在线（16 拆成两张），03/13 图哈希与 1.0.38 相同。主题 60–74 词表与音频随 1.0.39 保留。本次**没有**替换 `assets/scenes` 生产 webp。

### 生产图哈希（发布后抽查，与 1.0.38 / 1.0.39 一致）

- `palace_03_review.webp`：`3e6076d5745a3222c7f7cff0bcdbece3ed8d02e3d80ad626dbad84e81fed3f31`（579464 字节）
- `palace_03_bg.webp`：`3e374b782cdd34e23da24ca3664a1a6fd1961dfcf5c48d667ff0b5f5d0604782`（562884 字节）
- `palace_13_review.webp`：`949fb6da1a74c7dcba22ecc1265b0ea91ae56a4858813138507b904339a0a45c`（469140 字节）
- `palace_13_bg.webp`：`748d1d3f845d8c2139e04bfd4a1a4d34b924704e0fcce9fc0ad09a8aa60c26c4`（455922 字节）

## 行为

点记忆宫殿图片的空白处后：立刻只显示全屏查看层，图片按横屏适配铺满屏幕；只有右上角 × 关闭（点空白、下滑、Esc、浏览器返回、安卓返回键和返回手势都不关闭）；双指张开放大，捏合回到刚打开时的适配大小，不能再缩小。发布前在本机用无头 Chrome 跑过 `scripts/check_palace_viewer.py`，结果为 PASS。

## 已知限制（不是发布失败）

- 微信 `web-view` 从客户端 6.7.2 起忽略 `navigationStyle: custom`，小程序标题栏和胶囊按钮仍会留在网页区域外面。
- 微信 `setPageOrientation` 从 web-view 调用只是尽力而为；若客户端拒绝，就靠 `pageOrientation: auto`、iPad 的 `resizable: true` 和 CSS 横屏。`resizable: true` 会让整个小程序（不只是查看器）在 iPad 上可以旋转。
- 安卓 12 及以上的大屏可能忽略 `setRequestedOrientation`。这时仍用 CSS 把竖屏画面转成横屏。
- 真机旋转、微信 iPad 横屏和安卓全面屏手势需要在设备上再确认。

## 备份

- IIS 网页备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.40-202611290715`（含当时的 `index.html`、`app/latest.json`、`assets/palace_scenes.js`、`assets/vocab60.js`）
- 上一份 `latest.json` 另存为：`C:\PayPal\codex\english-pointread\app\latest.json.bak-1.0.39-before-1.0.40`
- 微信小程序备份：`C:\PayPal\codex\english-pointread-release-backups\mini-before-20261129.140-202611290717`
- 暂存目录（Windows）：`C:\PayPal\codex\english-pointread-staging\1.0.40`

## 如何回退到 1.0.39

1. 先不要改 `assets/scenes`。把备份里的 `index.html` 与 `app/latest.json` 拷回 `C:\PayPal\codex\english-pointread\`（或使用 `app\latest.json.bak-1.0.39-before-1.0.40`）。1.0.39 的 APK 仍在 `app\EnglishCommunicationIELTS-1.0.39.apk`。
2. 核对公网 `index.html` SHA-256 恢复为 `425995f563aebd685c1137095e5a3c03db3367cd2d969bbdb286446e26ce8689`，`app/latest.json` 恢复为 versionCode 40 / 1.0.39 / APK SHA-256 `13c19ac97edf5169d4093f2a8281db21d71fc50ff2615d0d979ea874661ca20b`。
3. 微信开发版如需回到 1.0.39 的 web-view（`?v=20261129-vocab-139`），从 `mini-before-20261129.140-202611290717` 恢复工程后重新上传一个新的开发版号（不要提审）。已上传的 1.0.32 不会自动消失。

## 分支与 PR（不要误并生产分支）

- 1.0.40 完整内容在分支 `release/ying-shuo-1.0.40-20261129`（1.0.39 + 看图改动，含本交接文件）。
- 不要把本分支或 PR #22 并入 `content/ielts-v3-20261114`。未经用户明确要求，不要合并 PR #22。
- 签名与微信密钥只放在发布机 `~/.config/english-communication-ielts/` 和 Windows `C:\PayPal\codex\keys\`，不进仓库。不要提交 `signing.env`、jks、微信私钥、`local.properties`、APK 或构建产物。

## 构建备忘

- JDK 17 + Gradle 8.9（`/Users/weibin/.gradle/english-gradle/gradle-8.9`）。系统 Gradle 9 不兼容 AGP 8.7.3。构建需 `--init-script /Users/weibin/.gradle/aliyun-init.gradle`。
