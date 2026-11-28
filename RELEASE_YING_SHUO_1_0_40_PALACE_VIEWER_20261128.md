# 英说点读 1.0.40 · 记忆宫殿全屏横屏查看（2026-11-29）

在已上线的 **1.0.39**（H5 `?v=20261129-vocab-139`，安卓 versionCode 40，微信开发版 1.0.31 已上传未提审，含主题 60–74）上只改看图行为。不覆盖 `assets/scenes` 生产 webp，不改官方图标，不改 AppID `wxe4d3fc54862089bc`，不提交微信审核。主题 60–74 词表与音频随 1.0.39 一并保留。

PR #22（`cursor/palace-viewer-landscape-zoom-65b0`，`d187ab3`）原本基于 1.0.38。因 1.0.39 已于 2026-11-29 00:54（Asia/Shanghai）上线，本发布分支将同一看图改动接到 1.0.39 上，避免回退主题 60–74。

## 版本

- H5 / 小程序缓存：`https://www.liangziheikeji.com/english-pointread/?v=20261128-viewer-140`
- 安卓：`versionName 1.0.40`，`versionCode 41`，包名不变
- 微信开发版：上传版本号 **1.0.32**（1.0.31 已用于 1.0.39 开发版），只上传，不提审
- 资源缓存：`vocab60.js`、`palace_scenes.js` 与 `PALACE_ASSET_REVISION` 仍为 `20261129-vocab-139`（这些文件与宫殿 webp 未改）

## 行为

点记忆宫殿图片的空白处后：

1. 立刻只显示全屏查看层，图片按横屏适配铺满屏幕。
2. 竖屏（手机、安卓平板、iPad）用 CSS 把画面转成横屏；视口已经是横屏时不再旋转。安卓 Activity 锁定为传感器横屏，关闭后恢复。微信小程序页面为 `pageOrientation: auto`，并设置 `resizable: true` 让 iPad 能跟着旋转；网页同时尝试 `setPageOrientation`。
3. 只有右上角 × 关闭。点空白、下滑、Esc、浏览器返回、安卓返回键和返回手势都不关闭。× 会解除方向锁定并回到原来的主题页。
4. 双指张开放大，捏合回到刚打开时的适配大小，不能再缩小。放大后可以拖动查看其余部分。没有缩放按钮。

## 已知限制

- 微信 `web-view` 从客户端 6.7.2 起忽略 `navigationStyle: custom`，小程序标题栏和胶囊按钮仍会留在网页区域外面。
- 微信不允许网页实时调用小程序接口。`setPageOrientation` 走页面桥，若客户端拒绝，就靠 `pageOrientation: auto`、iPad 的 `resizable` 和 CSS 横屏。iPad 不能按页面单独锁方向，打开查看器时整个小程序都会允许旋转。
- 安卓 12 及以上的大屏会忽略 `setRequestedOrientation`。这时仍用 CSS 把竖屏画面转成横屏；手机上的 Activity 锁定不受影响。
- 真机旋转、微信 iPad 横屏和安卓全面屏手势需要在设备上再确认。本环境用无头 Chrome 跑了 `scripts/check_palace_viewer.py`（竖屏手机、旋转后的横屏、iPad 竖屏与横屏、双指缩放、返回键不关闭）。
