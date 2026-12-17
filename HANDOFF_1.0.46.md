# 英说点读 1.0.46 交接说明

1.0.47 起，点词卡不再打开翻页层，全屏内也可以左右换图。见 [HANDOFF_1.0.47.md](HANDOFF_1.0.47.md)。

日期：2026-12-06
产品名：**英说点读**
仍在 PR #23 / `cursor/memory-palace-tab-8f26`，基线 `release/ying-shuo-1.0.43-20261129`。没有新开 PR，没有合并，没有改宫殿图，没有动 PR #22 和 `content/ielts-v3-20261114`。

图片位置和 49 张确认图仍以 [HANDOFF_1.0.44.md](HANDOFF_1.0.44.md) 为准。

## 这一版的交互

底部「记忆宫殿」先是主题目录。点一个主题才进入该主题的宫殿图。

- 图页左上角有「返回」（回目录）和左右翻图。翻图只换这一主题里的图，按现有图序，不进入翻页点读。
- 点图的空白处进入全屏。手机（安卓 WebView、微信 web-view）全屏是横屏：安卓调用原来的 `setPalaceViewer(true)`，微信调用 `setPageOrientation('landscape')`；竖屏画面先用和主题词看图一样的 90° 适配，系统转成横屏后按横屏重排。电脑不锁横屏，16:9 图按窗口 `object-fit: contain`，不裁切。
- 全屏可以双指放大，最大 4 倍，不能小于刚打开时的适配大小。放大的是整张图和词卡热区，放大后点词卡仍然对准。
- 点已印出的词卡或它下面的红点：单独打开这一词原来的全屏词卡和小对话（只有这一张，左右滑不会翻到别的词）。
- 点图下沿中间那块隐藏热区（和主题词全屏看图的 `.palace-seq-hit` 同一位置：左 30%、上 84%、宽 34%、高 15%）：按该图官方词序顺序读，词与词停 1.5 秒。当前词的红绿闪在词卡下方的定位点上，和主题词看图点读用的是同一套 `.palace-dot`。再点一次停止。
- 全屏左上角还有「顺序读」和「循环读」。循环读按官方词序一直循环。
- 全屏右上角「退出全屏」回到这一主题的图页；「关闭」回到主题目录。

上拉词表还在。点词表里的词也是单独读，不进入整主题翻页。缺图编号仍跳过。

## 版本

- 应用：**1.0.46** / `versionCode` **47**
- 页面缓存：`20261206-palace-nav-146`
- 微信开发版号预留：**1.0.38**。没有上传，没有提审。没有写 `latest.json`。

## 本环境产物

没有正式签名钥匙。debug 包不能覆盖正式签名安装，不要发布到 OTA。

- debug APK：`android-app/build/outputs/apk/debug/android-app-debug.apk`
- 副本：`/opt/cursor/artifacts/YingShuoDianDu-1.0.46-debug.apk`
- 大小：28,441,784 字节
- SHA-256：`5c339da815a276b442b61dd34418114c2b7a68b6d42905829132177c07e6dc93`
- 应用名「英说点读」
- 微信预览包：`/opt/cursor/artifacts/yingshuo-miniprogram-1.0.46-preview.zip`

检查 `python3 scripts/check_palace_module.py` 为 PASS，覆盖了：

- 电脑 1280×800：目录 → 主题 16 的 16-1/16-2 → 返回目录；全屏图 1280×720，不旋转。
- 顺序读 14 个词与第 1 张图的官方词序一致；播放中的红点距词卡底边中心不到 36 像素。
- 点词卡只打开 1 张词卡，带小对话。
- 安卓 WebView 竖屏视口：全屏舞台 `rotate(90deg)`，并调用 `setPalaceViewer(true)`；双指拉开后图有 `scale()`；再点词卡仍是单独一张小对话；关闭后目录出现，并 `setPalaceViewer(false)`。
- 微信 web-view：进入全屏请求 `setPageOrientation('landscape')`，退出全屏请求 `portrait`，回到图页而不是目录。

## 发布机

网页覆盖 `index.html`、`assets/palace_gallery.js`（补了定位点坐标，图本身没换）。验收：

`https://www.liangziheikeji.com/english-pointread/?v=20261206-palace-nav-146`

安卓用原证书打 release，versionCode 47。先放 APK，再更新 `latest.json`。证书 SHA-256 仍是 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。

微信等网页已是新页面，再上传开发版 **1.0.38**，AppID `wxe4d3fc54862089bc`。不要提交审核。
