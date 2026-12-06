# 英说点读 1.0.44 交接说明

后续点读补齐见 [HANDOFF_1.0.45.md](HANDOFF_1.0.45.md)。线上若还是 `?v=20261206-palace-tab-144`，那是 1.0.44 画廊，没有全屏顺序读。

日期：2026-12-06
产品名：**英说点读**（界面、安装包名称、本文均用这个名字）
基线：已上线的 `release/ying-shuo-1.0.43-20261129`（`7b4f3f5`）。没有从 `main` 做起（`main` 仍停在 2026-10 的 1.0.14），没有合并 PR #22，没有部署 `content/ielts-v3-20261114`。

## 这次做了什么

底部导航新增独立栏目 **记忆宫殿**（网页、安卓 WebView、微信 web-view 共用 `index.html`）。

- 一次看一张已印好词卡的记忆宫殿图（`review.webp`），`object-fit: contain`，竖屏和横屏都按当前可视区域适配，不裁切，也不锁定横屏。
- 左右滑动，或点顶部 ‹ ›，按官方主题顺序换图。多图主题连续排列（16-1 然后 16-2，41、42、44 同样）。
- 上拉底部条，展开这一张图上的官方词表（官方词序，音标用词库里的美式 IPA）。
- 点词表里的词，或点图上已印出的词卡区域，打开原来的全屏词卡和小对话。没有新做一套对话。
- 未确认、没有图的编号直接跳过，不挡相邻图：`43-1`、`43-2`、`45-1`、`45-2`、`46-2`、`47-1`。
- 主题目录里原有的看图点读还在。01–34 的点击热区按这批新图的 `spots.json` 对齐（实际坐标有变的是 `palace_03` 和 `palace_13`）。新模块不调用安卓横屏锁定。

确认图来自本次附件，不是仓库或 mac-export 里的旧图。附件清单里写明的版本：

- 03 = v6-cardfix
- 41-1 = v3-cardfix
- 42-1 = v2-cardfix
- 42-2 = v3
- 44-2 = v11

没有新画宫殿图，也没有做 48 题以后，或补 43 / 45 / 46-2 / 47-1。

## 版本

- 应用版本：**1.0.44** / `versionCode` **45**
- 页面缓存号：`20261206-palace-tab-144`
- 微信开发版号预留：**1.0.36**（1.0.35 已用于 1.0.43）。本次没有上传。

## 图片放在哪里

用户看到的图是 `assets/scenes/*_review.webp`（2560×1440）。命名沿用原来的场景文件：

| 图号 | 文件 |
| --- | --- |
| 01–15、17–40 | `assets/scenes/palace_XX_review.webp` |
| 16-1 / 16-2 | `palace_16a_review.webp` / `palace_16b_review.webp` |
| 41-1 / 41-2 | `palace_41a_review.webp` / `palace_41b_review.webp` |
| 42-1 / 42-2 | `palace_42a_review.webp` / `palace_42b_review.webp` |
| 44-1 / 44-2 | `palace_44a_review.webp` / `palace_44b_review.webp` |
| 46-1 | `palace_46a_review.webp` |
| 47-2 | `palace_47b_review.webp` |

顺序、词 id、词卡点击框在 `assets/palace_gallery.js`。由 `scripts/build_palace_gallery.py` 从确认包生成。隐藏词卡用的 `*_bg.webp` 没有换。

桌面图标仍是各密度 `mipmap/ic_launcher.png` 里的英说点读图标（书本 EN）。仓库里原来没用上的绿色矢量 `drawable/ic_launcher.xml` 已删掉，避免和正式图标混在一起。网页图标文件 `app/ying-shuo-diandu-icon.png` 与已发布图标 SHA-256 相同：`699d9c9152b05bb9e8e9ac559ea0c90dc4aaa3b5a344f5940215e6e1cb1835e8`。

## 本地先看网页

```bash
python3 -m http.server 8000
```

浏览器打开 `http://127.0.0.1:8000/`，点底部「记忆宫殿」。不要用 `file://`。

检查：

```bash
python3 scripts/check_palace_module.py
python3 scripts/check_memory_palace.py
python3 scripts/check_palace_viewer.py
```

本次这三项都是 PASS。

## 网页正式部署（这台机器做不到）

公网仍是 Windows IIS：`C:\PayPal\codex\english-pointread\`，对外 `https://www.liangziheikeji.com/english-pointread/`。本环境没有那台机器的上传凭据，**没有改公网**。

在发布机上，先备份站点，再覆盖：

- `index.html`
- `assets/palace_gallery.js`
- `assets/palace_scenes.js`
- `assets/scenes/` 下全部 `palace_*_review.webp`（35 张替换，14 张新增）
- 若站点上还没有，加上 `app/ying-shuo-diandu-icon.png`（内容与现网图标相同）

不要改 `*_bg.webp`，不要改音频。部署后用这个地址验收：

`https://www.liangziheikeji.com/english-pointread/?v=20261206-palace-tab-144`

微信 web-view 必须等这个地址已经是新页面，再上传小程序。否则小程序仍打开旧的 1.0.43。

## 安卓

源码已是 1.0.44 / versionCode 45。安装包会打进 `index.html`、`palace_gallery.js`、`palace_scenes.js` 和全部场景 webp，断网也能看图。音频仍是按需下载。

本环境没有正式签名密钥，只打了 **debug** 包，不能覆盖用户手机上的正式签名版，也 **不能** 写进 `latest.json`。

- 构建产物：`android-app/build/outputs/apk/debug/android-app-debug.apk`
- 副本：`/opt/cursor/artifacts/YingShuoDianDu-1.0.44-debug.apk`
- 大小：28,694,911 字节
- SHA-256：`e3caa820035b0784d36ed92b81b59e972c4afb8ba0d3e1fff775c38274c0ff00`
- 包名 `com.liangziheikeji.englishpointread`，应用名「英说点读」
- 校验：`python3 scripts/check_android_download_apk.py android-app/build/outputs/apk/debug/android-app-debug.apk`

正式包仍在发布机用原来的 keystore 打 release（JDK 17 或 21，Gradle 8.9，`ENGLISH_RELEASE_KEYSTORE` 等变量与 `android-app/OTA_RELEASE.md` 相同）：

```bash
gradle :android-app:assembleRelease --no-daemon
```

签名核对证书 SHA-256 仍是 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。先把 `EnglishCommunicationIELTS-1.0.44.apk` 放到 IIS 的 `app/` 目录并核对公网 SHA-256，再原子更新 `app/latest.json` 为 versionCode 45 / 1.0.44。先 APK，后元数据。

## 微信小程序

AppID：`wxe4d3fc54862089bc`（只用于开发版）。两个页面的 web-view 已改为 `?v=20261206-palace-tab-144`。工程预览包：

`/opt/cursor/artifacts/yingshuo-miniprogram-1.0.44-preview.zip`

本环境没有微信上传密钥和开发者工具，**没有上传开发版，没有提交审核**。不要把这份包当成已发布。

发布机在 H5 部署完成之后：

1. 用这个小程序自己的密钥上传开发版，版本号 **1.0.36**。
2. 成功标志仍是 `upload:done`。建议记录 `FINAL_ENGLISH_UPLOAD_DONE=1.0.36`。
3. 不要在公众平台点「提交审核」，不要用银享惠的 AppID 或密钥。

## 没有做的事

- 没有把网页发布到 `www.liangziheikeji.com`。
- 没有用正式证书签名，没有更新 OTA `latest.json`。
- 没有上传微信开发版，没有提交微信审核。
- 没有合并 PR #22，没有部署 `content/ielts-v3-20261114`。
- 没有补 43、45、46-2、47-1，也没有开始 48 题以后。
