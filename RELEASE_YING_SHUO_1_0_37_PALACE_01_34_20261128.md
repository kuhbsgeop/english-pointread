# 英说点读 1.0.37 · 记忆宫殿 01–34（2026-11-28）

代码在分支上。本环境没有 `~/.config/english-communication-ielts/`、没有 `ENGLISH_RELEASE_*`、没有 Windows/IIS 凭据、没有英说点读上传密钥，也没有 Android SDK。因此没有签名 APK，没有上传 H5，没有上传微信开发版。线上仍是 1.0.36 / versionCode 37。不要把这次提交说成已上线。

## 变更

- 主题 01–34，35 张 2560×1440 图（主题 16 为 `palace_16a` 零到 sixteen、`palace_16b` seventeen 到 week）。35–59 没有定稿图，不接入。
- 正常画面用 `assets/scenes/palace_*_review.webp`（WebP 质量 88，词卡和红点已绘在图上）。隐藏词卡换成同名 `*_bg.webp`，只显示 HTML 红点。
- 热区是透明层：`card` 为 `boxPx`，`labelDot` 为 44px 点击区，空白处的物品热区以 `objectAnchor` 为圆心且小于到下一物品距离的一半。不另画文字卡片。
- 顺序连读按词目录顺序，主题 16 从 16a 接到 16b，词间 `PALACE_WORD_GAP_MS = 1500`。全屏里读到另一张图会切过去。
- 音标用 `american_ipa.json`，与 spots 的 ipa 一致（0 处不同）。没有改、也没有新增任何 mp3。
- 缓存 `?v=20261128-palace-137`。Android `versionCode 38` / `versionName 1.0.37`。小程序 web-view 只改了这个查询参数。

## 发布机操作（沿用 1.0.36 的签名和 IIS，先备份）

1. 在有 `~/.config/english-communication-ielts/signing.env` 的 Mac 上取出本分支。确认 `ENGLISH_RELEASE_KEYSTORE`、`ENGLISH_RELEASE_STORE_PASSWORD`、`ENGLISH_RELEASE_KEY_ALIAS`、`ENGLISH_RELEASE_KEY_PASSWORD` 来自该 `signing.env`，不要换证书。
2. `gradle :android-app:assembleRelease`。证书 SHA-256 必须仍是 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。记下 APK 的 SHA-256 和字节数。不要上传 debug 包。
3. 备份 IIS `C:\PayPal\codex\english-pointread` 里的 `index.html`、`assets/palace_scenes.js`、`assets/scenes\`、`app\latest.json`。
4. 先上传 `index.html`、`assets/palace_scenes.js`、`assets/scenes\palace_*_{review,bg}.webp`。确认公网 `palace_34_review.webp` 为 200 image/webp，`palace_35_review.webp` 仍是 404。抽查一个 01–34 的 `assets/audio/{wordId}.mp3` 仍是原来的文件。
5. 再上传 `app\EnglishCommunicationIELTS-1.0.37.apk`。核对公网字节和 SHA-256 与本地一致之后，才原子替换 `app\latest.json`：

```json
{
  "versionCode": 38,
  "versionName": "1.0.37",
  "apkUrl": "https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.37.apk",
  "sha256": "<APK SHA-256>",
  "releaseNotes": "记忆宫殿 01–34（35 张，16 为两张）按词目录顺序连读，词间 1.5 秒；点词卡、红点或物品发音。"
}
```

6. 微信只上传开发版。工程是 `wechat-miniprogram/`，AppID `wxe4d3fc54862089bc`（英说点读）。web-view 已是 `?v=20261128-palace-137`。上一开发版是 1.0.29，下一开发版用 1.0.30。使用该小程序自己的上传密钥。不要提交审核，不要打开发版以外的包，不要使用银享惠的 AppID 或密钥。

## 验证

- `python3 scripts/build_palace_01_34.py <解压后的素材目录>` 可重做 70 张 WebP 和 `assets/palace_scenes.js`。
- `python3 scripts/check_memory_palace.py`、`python3 scripts/check_palace_viewer.py`、`python3 scripts/check_audio_self_heal.py`。
