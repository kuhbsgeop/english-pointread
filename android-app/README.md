# 英语沟通过雅思 Android App（独立项目）

本项目包名为 `com.liangziheikeji.englishpointread`，不与银享惠共用代码、应用标识、签名、权限、升级通道或发布目录。

Android **1.0.11 起完全内置音频和词汇资料**：6,231 个 MP3/M4A、两份词库脚本及完整学习页随 APK 安装（约 105 MB）。断网也能打开词卡并点读、顺序读、循环读。WebView 保留原 HTTPS 源以维持已有 localStorage 进度，但音频和词库请求由 Android 本地拦截并从 APK 返回，不走互联网。外部字体断网使用系统替代；OTA 更新和浏览外部链接仍需网络。网页和微信 WebView 仍按各自网络方式运行，**此次离线打包只针对 Android App**。

## 已发布的正式签名版

最新独立安卓正式签名 **v1.0.11（versionCode 12）** 已上线，支持离线点读：

- APK: https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.11.apk
- OTA: https://www.liangziheikeji.com/english-pointread/app/latest.json
- APK SHA-256：`83ca351ba4e65b56859ce7e973c3a05b174453a278cfc7e77f2554874f6cfa10`（105,268,229 字节）
- 自动检查：`python3 scripts/check_android_offline_apk.py android-app/build/outputs/apk/release/android-app-release.apk`
- 发行记录：[Android 离线音频 1.0.11](../ANDROID_SIGNED_RELEASE_1_0_11_OFFLINE_20261023.md)
- 固定 release 签名存放于 Mac 用户家目录（仅限发布机，**不得上传 GitHub 或 Windows 网站目录**），详情见 [OTA_RELEASE.md](OTA_RELEASE.md)。

## 测试构建

GitHub Actions 的 `English Point Read Android APK` 工作流在分支 push 后构建 `assembleDebug`，只用于编译校验，**不对外发布 debug 签名 APK**，以免破坏正式 OTA 覆盖安装。

本机需 JDK 17、Android SDK 35、Gradle 8.9，执行 `gradle :android-app:assembleDebug`。

## 仍需完成的真机回归与后续升级工作

- 使用稳定 release 签名发布 v1.0.11；后续必须复用同一签名、提升 versionCode、完整打包音频并更新 OTA 清单。
- 真机检查声音权限、音频连续播放、左右翻卡、退出返回、学习位置、微信/普通浏览器跳转、不同屏幕尺寸、弱网与断网提示。
- Windows IIS 已在英语点读的专用发布目录启用 `.apk` MIME；不得修改银享惠支付或商户服务。
- 识别**独立英语点读微信小程序**的 AppID 与源码工程后再同步；不要把银享惠小程序当作目标。
