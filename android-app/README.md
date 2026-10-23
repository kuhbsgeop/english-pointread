# 英语沟通过雅思 Android App（独立项目）

本项目包名为 `com.liangziheikeji.englishpointread`，不与银享惠共用代码、应用标识、签名、权限、升级通道或发布目录。

Android **1.0.12 起恢复轻量安装包＋音频下载模式**：安装包约 214 KB，只内置完整学习页和两份词库脚本。联网播放的 MP3/M4A 会自动下载并缓存到 App 私有目录，已缓存声音可离线重听；需要全部 6,231 条音频离线使用时，点击 App 的「↓ 离线音频」并主动下载约 105 MB 的独立音频包，校验完成后无需网络播放。下载支持断点续传。未缓存的音频在断网时无法播放，外部字体断网使用系统字体，OTA 和外部链接仍需网络。本次只修改 Android App，不影响 H5 和微信小程序。

## 已发布的正式签名版

最新独立安卓正式签名 **v1.0.12（versionCode 13）** 已上线，使用音频下载及缓存模式：

- APK: https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.12.apk
- OTA: https://www.liangziheikeji.com/english-pointread/app/latest.json
- APK SHA-256：`7a6e7821e9c7cca731aba5efb907fab73d1186b85fb897011f03daf29d3e0ec9`（214,478 字节）
- 可选全套音频：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-audio-20261023.zip`，104,876,443 字节
- APK 自动检查：`python3 scripts/check_android_download_apk.py android-app/build/outputs/apk/release/android-app-release.apk`
- 发行记录：[Android 1.0.12 下载音频](../ANDROID_SIGNED_RELEASE_1_0_12_DOWNLOAD_20261023.md)
- 固定 release 签名存放于 Mac 用户家目录（仅限发布机，**不得上传 GitHub 或 Windows 网站目录**），详情见 [OTA_RELEASE.md](OTA_RELEASE.md)。

## 测试构建

GitHub Actions 的 `English Point Read Android APK` 工作流在分支 push 后构建 `assembleDebug`，只用于编译校验，**不对外发布 debug 签名 APK**，以免破坏正式 OTA 覆盖安装。

本机需 JDK 17、Android SDK 35、Gradle 8.9，执行 `gradle :android-app:assembleDebug`。

## 仍需完成的真机回归与后续升级工作

- 使用稳定 release 签名发布 v1.0.12；后续复用同一签名、提升 versionCode；音频按需下载并校验独立下载包，更新 OTA 清单。
- 真机检查声音权限、音频连续播放、左右翻卡、退出返回、学习位置、微信/普通浏览器跳转、不同屏幕尺寸、弱网与断网提示。
- Windows IIS 已在英语点读的专用发布目录启用 `.apk` MIME；不得修改银享惠支付或商户服务。
- 识别**独立英语点读微信小程序**的 AppID 与源码工程后再同步；不要把银享惠小程序当作目标。
