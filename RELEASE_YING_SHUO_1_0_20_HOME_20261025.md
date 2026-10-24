# 英说点读 1.0.20：打开回首页（2026-10-25）

## 需求与实现
- 每次重新进入英语点读 H5、Android WebView 或独立微信小程序 WebView 时，**先显示首页**，而不是自动跳入上次词卡、历史页面、自然拼读或练习页。
- 移除启动时执行的 `resumeLearningPlace()`；明确 `showView("home")`，在 BFCache 的 `pageshow.persisted` 场景也恢复首页；将 `history.scrollRestoration` 设为 `manual`，防止自动恢复历史滚动位置。
- **不清除** localStorage 的学习记录、收藏、最近卡片记录或主题完成进度；用户仍可主动进入主题和历史记录继续学习。保留此前「情景拓展→小对话」朗读顺序与 2 秒停顿。
- 版本：Android `1.0.20`（`versionCode=21`），微信源码缓存参数 `20261025-home-launch-120`。不改原包名、不改独立小程序 AppID，不影响银享惠。

## 测试
- `python3 scripts/check_home_launch.py` 实际 Chrome 移动视口验证：分别存储旧 pagerMode、phonics、flashcard 历史后刷新，均从首页开始；不弹历史、不进入翻页层，localStorage 记录保留；用户点击高频词主题仍可正常进入。
- `python3 scripts/check_inline_js.py` 语法检查通过；两项情景拓展/小对话顺序及停顿 Node 测试通过；`git diff --check` 通过。
- Gradle `:android-app:assembleRelease :android-app:lintRelease` 成功。APK 包名 `com.liangziheikeji.englishpointread`、名称「英说点读」、`versionCode=21`、`versionName=1.0.20`，APK 含新版 `assets/index.html`，已核实不含自动 resume 调用；正式 APK v2 签名证书指纹继续为 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。

## Windows 与公网发布结果
- Windows 先备份旧版 H5/OTA：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.20-20261025071934`；部署的候选原文件存于 `C:\PayPal\codex\english-pointread-staging\1.0.20`。
- 正式 APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.20.apk`，SHA-256 `58c88708fbb9852f7a34bdc2ffc226e6fdab9760c7fad50eb210b31d2fd1c815`，Windows 与公网 SHA 一致。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261025-home-launch-120`，SHA-256 `d33d031a6def7048d629ed9fe56c1907cdcf586adff5c208541f354585c222b9`，Windows 与公网 SHA 一致。
- OTA `https://www.liangziheikeji.com/english-pointread/app/latest.json` 已发布 `versionCode=21` / `versionName=1.0.20`，原安卓客户端需用户同意系统安装提示；没有重启业务/支付服务。

## 微信小程序仍需管理员授权
- 独立 AppID `wxe4d3fc54862089bc`，待上传版本 **`20261025.120`**。对应 ZIP：`C:\PayPal\codex\english-pointread-staging\1.0.20\english-mini-20261025.120.zip`，SHA `dfd5c185d68ed62b3d1eaf7aa424d0834f080e9c6ff31d1e230e78eab8a70c4e`。
- 已核验 ZIP、解压并同步到 Windows 独立工程 `C:\PayPal\codex\english-pointread-miniprogram`；原工程备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.120-20261025072117`。
- Windows `miniprogram-ci` 上传实际返回 `41001 access_token missing`，**未上传成功、未提审、无审核单**。须通过已登录微信开发者工具上传上述独立工程 `20261025.120`，然后登录公众平台版本管理手动提交审核并保存审核回执。开发版上传也不代表正式审核通过。
- 另需真机确认：安卓冷启动/回到前台、微信 WebView 退出重进后首屏，以及之前的学习进度与收藏均正常显示。
