# 英说点读 1.0.39 · 主题 60–74（2026-11-29）

代码在分支 `release/ying-shuo-1.0.39-20261129`。本环境没有签名密钥、没有 Android SDK 发布流程、没有 Windows/IIS 凭据，也没有微信上传密钥。因此没有签名 APK，没有上传 H5，没有上传微信开发版，也没有改公网 `app/latest.json`。线上仍是 1.0.38 / versionCode 39。不要把这次提交说成已上线。

## 变更

- 以已上线的 `release/ying-shuo-1.0.38-20261128`（含网页官方图标 `3391e5f`）为底，合入 `cursor/vocab60-on-release-138-2b8e`（PR #20，`91192b7`）。没有使用基于旧 main 的 PR #18。
- 主题 60–74：289 张词卡，1,156 条新音频（词、例句、对话 A 在 `assets/audio/vocab60/`，对话 B 在 `assets/audio/answers/`）。主题 1–59 的词表、`assets/palace_scenes.js` 和生产音频未改。
- 缓存 `?v=20261129-vocab-139`（`index.html` 里的 `vocab60.js`、`palace_scenes.js`、`PALACE_ASSET_REVISION`，以及小程序两个 web-view）。图标仍用 `?v=20261128-icon`，图标文件未改。
- Android `versionCode 40` / `versionName 1.0.39`。小程序源码里没有独立版本号字段；1.0.38 只改了 web-view 查询参数，这次同样只改查询参数。上一开发版是 1.0.30，若上传开发版，下一号用 1.0.31。不要提交审核。

## `app/latest.json`

仓库和本环境都没有 `app/latest.json`（与 1.0.38 相同，公网文件只在 APK 上传后由发布机写入）。不要发明 SHA-256。APK 存在并核对公网字节之后，才原子替换为：

```json
{
  "versionCode": 40,
  "versionName": "1.0.39",
  "apkUrl": "https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.39.apk",
  "sha256": "<待 Mac 正式签名 APK 生成后填写，不要用空哈希上线>",
  "releaseNotes": "主题 60–74（289 词，1156 条新音频）。主题 1–59 与记忆宫殿不变。"
}
```

`sha256` 必须是签名 APK 的 64 位十六进制。客户端会忽略不是 64 位哈希的清单。

## 发布机操作（先备份，先 APK 后元数据）

1. 在有 `~/.config/english-communication-ielts/signing.env` 的 Mac 上取出本分支。沿用原证书，证书 SHA-256 必须仍是 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
2. `gradle :android-app:assembleRelease`。安装包文件名 `EnglishCommunicationIELTS-1.0.39.apk`。记下字节数和 SHA-256。不要上传 debug 包。
3. 备份 IIS 上的 `index.html`、`assets/vocab60.js`、`assets/palace_scenes.js`、`app/latest.json`，以及将要新增的音频目录。
4. 先上传 H5 与新音频，抽查主题 1–59 的一个旧音频哈希未变，再上传 APK。公网字节和 SHA-256 与本地一致之后，才替换 `app/latest.json`。
5. 微信只上传开发版。工程是 `wechat-miniprogram/`，AppID `wxe4d3fc54862089bc`。web-view 已是 `?v=20261129-vocab-139`。不要提交审核，不要使用银享惠的 AppID 或密钥。
