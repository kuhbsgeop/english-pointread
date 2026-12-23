# 英说点读 1.0.47 交接说明

日期：2026-12-06
产品名：**英说点读**
仍在 PR #23 / `cursor/memory-palace-tab-8f26`。基线 `release/ying-shuo-1.0.43-20261129`。没有新开 PR，没有合并，没有改宫殿图。

## 查到的原因

1.0.46 点已印出的词卡时，热区按钮走 `openSoloWord` → `openPager`。`#pager` 就是高频词的翻页界面（全屏点读卡片）。即便只放进一张、计数显示 1/1、左右滑被挡住，打开的仍是那一层。主题词里的看图点读不是这样：词卡和红点调用 `playClip(词 id, 定位点)`，就地朗读，红绿闪在词卡下方的定位点上，不离开宫殿图。

全屏左右滑之前只写在非全屏的 `#palace-board` 上，`#palace-read-board` 上的横滑被丢掉，所以全屏里不能换图。

## 这一版

- 图页和全屏里，点词卡或它下面的红点，都改为和主题词看图点读相同的 `playClip`。不调用 `openPager`，`#pager` 保持关闭。当前词的定位点红绿闪。
- 上拉词表里点一个词，同样是就地直接点读，不进翻页层。
- 全屏左右滑，以及全屏两侧的 ‹ ›，在当前主题的多张图之间换图，全屏不关。图页原来的左右换图和「返回」还在。
- 其余不动：先目录再进图；点空白进全屏；手机横屏、电脑按窗口适配不裁切；双指放大；图下沿隐藏热区和左上角顺序读/循环读（词间 1.5 秒，循环会循环）；「退出全屏」回图页，「关闭」回目录。

## 版本

- 应用：**1.0.47** / `versionCode` **48**
- 页面缓存：`20261206-palace-tap-147`
- 微信开发版号预留：**1.0.39**。没有上传，没有提审。没有写 `latest.json`。

## 本环境产物

debug 包不能覆盖正式签名安装，不要写入 OTA。

- debug APK：`android-app/build/outputs/apk/debug/android-app-debug.apk`
- 副本：`/opt/cursor/artifacts/YingShuoDianDu-1.0.47-debug.apk`
- 大小：28,442,052 字节
- SHA-256：`daa39b10364ceb08e536ceeaf26b4089dea0d3fe7188be1d4c3af64c5aa57d8a`
- 应用名「英说点读」
- 微信预览包：`/opt/cursor/artifacts/yingshuo-miniprogram-1.0.47-preview.zip`

## 怎么验证点卡不再进翻页

`python3 scripts/check_palace_module.py` 为 PASS。

- 电脑：点图页词卡后 `#pager` 仍是 hidden，`pagerState` 为 null，朗读 id 是该图第一个词。
- 电脑全屏：点「下一张」后仍在 `#palace-read`，计数从 16-1 变为 16-2，`#pager` 仍关闭；再点全屏里的词卡，`#pager` 依然不出现。
- 安卓 WebView 竖屏视口：全屏 `rotate(90deg)` 且 `setPalaceViewer(true)`；双指拉开后图有 `scale()`；放大后点词卡，`#pager` 关闭且只朗读 1 个词 id；关闭后回目录并 `setPalaceViewer(false)`。
- 微信 web-view：全屏请求 `landscape`，退出全屏请求 `portrait` 并回到图页。

## 发布机

网页覆盖 `index.html`。图不用换。验收：

`https://www.liangziheikeji.com/english-pointread/?v=20261206-palace-tap-147`

安卓用原证书打 release，versionCode 48。先放 APK，再更新 `latest.json`。证书 SHA-256 仍是 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。

微信等网页已是新页面，再上传开发版 **1.0.39**，AppID `wxe4d3fc54862089bc`。不要提交审核。
