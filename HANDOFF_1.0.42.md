# 英说点读 1.0.42 交接说明

日期：2026-11-29（Asia/Shanghai，UTC+8）
工作区：`/Users/weibin/文档/Codex/english-pointread-release-1.0.41`
基于已上线的 1.0.41。

## 已上线（1.0.42）

- 变更：记忆宫殿点读红圈（`.palace-dot::after`）随 `--pw` 缩放、扩散减弱并略向下偏，避免安卓 / H5 / 小程序挡住单词信息。PC 相对观感不变。
- H5：https://www.liangziheikeji.com/english-pointread/?v=20261129-ping-142
  - `index.html` SHA-256：`5c5304cab1444b0e09d5e2a8f66c0490e4681f1421146d267d1890713738b8a1`（499822 字节）
- 安卓：1.0.42 / versionCode **43**
  - 安装包：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.42.apk
  - 字节：29514572
  - APK SHA-256：`9cc6ddf5c2f541f2ba89a6ff0cb93ef27645335522683dd3fc60d762f5bb465f`（公网下载一致）
  - 证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`
  - OTA：https://www.liangziheikeji.com/english-pointread/app/latest.json
- 微信开发版 **1.0.34 已上传**。AppID：`wxe4d3fc54862089bc`。成功标志：`upload:done`、`FINAL_ENGLISH_UPLOAD_DONE=1.0.34`。web-view 指向 `?v=20261129-ping-142`。
  - **正式提审**：`miniprogram-ci` 无自动提审接口；需管理员在 [微信公众平台](https://mp.weixin.qq.com) → 版本管理 → 开发版本 `1.0.34` → **提交审核**。

## 备份

- IIS：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.42-202611291316`
- `latest.json.bak-1.0.41-before-1.0.42`
- 微信：`C:\PayPal\codex\english-pointread-release-backups\mini-before-20261129.142-202611291319`
- 暂存：`C:\PayPal\codex\english-pointread-staging\1.0.42`
- 本机 APK：`~/.config/english-communication-ielts/releases/EnglishCommunicationIELTS-1.0.42.apk`

## 未改动

- 音频、`assets/scenes`、银享惠项目、签名密钥均未改。
