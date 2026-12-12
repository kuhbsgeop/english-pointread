# 英说点读 1.0.45 交接说明

1.0.46 的目录、全屏横屏和单独读见 [HANDOFF_1.0.46.md](HANDOFF_1.0.46.md)。

日期：2026-12-06
产品名：**英说点读**
基线仍是 `release/ying-shuo-1.0.43-20261129`。在 1.0.44 的底部「记忆宫殿」上补点读。没有改图片，没有补 43 / 45 / 46-2 / 47-1，没有做 48 题以后。没有合并 PR #22，没有部署 `content/ielts-v3-20261114`。

1.0.44 的图片位置、三端打包方式和未做事项仍以 [HANDOFF_1.0.44.md](HANDOFF_1.0.44.md) 为准。下面只写 1.0.45 的变化。

## 变化

底部「记忆宫殿」补上和主题目录「看图点读」同一套点读，不新做对话。

- 点宫殿图的空白处，进入全屏点读。图片 `object-fit: contain`，竖屏、横屏都按当前屏幕适配，不裁切，不调用安卓横屏锁定（不走原来全屏看图的 `setPalaceViewer`）。
- 全屏里点已印出的词卡，打开原来的全屏词卡和小对话（`openTopicPager`）。
- 全屏里点画面中间空白，或左上角「▶ 顺序连读」，按这张图的官方词序自动朗读。实现就是主题目录同一条 `playChain`：词间 1.5 秒（`PALACE_WORD_GAP_MS`），从上次没读完的词继续，读到最后一个再从头，读的时候红绿点闪。再点一次变成「■ 停止」。
- 左右滑仍换图，上拉词表仍在，缺图编号仍跳过。全屏里左右滑也换图。右上角 × 或 Esc 退出全屏。

## 版本

- 应用：**1.0.45** / `versionCode` **46**
- 页面缓存：`20261206-palace-read-145`
- 微信开发版号预留：**1.0.37**（1.0.36 预留给 1.0.44）。本次没有上传，没有提交审核。

## 本环境产物

没有正式签名，没有 IIS 凭据，没有微信上传密钥。公网和 OTA 需要发布机来做。debug 包不能覆盖正式签名安装，不要写入 `latest.json`。

- debug APK：`android-app/build/outputs/apk/debug/android-app-debug.apk`
- 副本：`/opt/cursor/artifacts/YingShuoDianDu-1.0.45-debug.apk`
- 大小：28,432,564 字节
- SHA-256：`f8254e88c82d8b9d42f11edf2c3c6d8f06f96713adf54b83d5e4a0dcc0048bd3`
- 应用名「英说点读」，versionCode 46 / 1.0.45
- 校验：`python3 scripts/check_android_download_apk.py android-app/build/outputs/apk/debug/android-app-debug.apk`
- 微信预览包：`/opt/cursor/artifacts/yingshuo-miniprogram-1.0.45-preview.zip`
- 网页：`python3 -m http.server 8000`，点「记忆宫殿」，再点图进全屏。

检查 `python3 scripts/check_palace_module.py` 为 PASS：49 张图、竖屏全屏 390×219 落在 390×844 里、横屏全屏 693×390 落在 844×390 里、点词卡出现「小对话」、中间空白按官方词序读完当前图（例如第 2 张 20 个词），并且没有请求横屏锁定。

## 发布机

网页先覆盖 `index.html`（脚本缓存号已改），场景 webp 与 1.0.44 相同，不必再换图。验收地址：

`https://www.liangziheikeji.com/english-pointread/?v=20261206-palace-read-145`

安卓用原证书打 release，versionCode 46。先放 APK，再更新 `latest.json`。证书 SHA-256 仍是 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。

微信等上面的网页已经是新页面，再上传开发版 **1.0.37**，AppID `wxe4d3fc54862089bc`。不要提交审核。
