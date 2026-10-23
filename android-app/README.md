# 英语沟通过雅思 Android App（独立项目）

本项目包名为 `com.liangziheikeji.englishpointread`，不与银享惠共用代码、应用标识、签名、权限、升级通道或发布目录。

Android **1.0.14 保持轻量安装＋音频按需下载缓存**：APK 约 215 KB，只内置学习页和两份词库脚本。联网播放音频后会自动缓存到私有目录，已听过的声音可断网重听。暂时**隐藏右上角「离线音频」完整包下载按钮**，但此前下载完成的全量音频仍可保留使用。自然拼读改为音标只读独立音素、示例词单独读整个单词；H5、安卓同用修复后的 H5 音标录音。本次不修改小程序源码或上传小程序。

## 已发布的正式签名版

最新独立安卓正式签名 **v1.0.14（versionCode 15）** 待部署后验收，修复自然拼读音标音源、隐藏离线下载按钮：

- APK: https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.14.apk
- OTA: https://www.liangziheikeji.com/english-pointread/app/latest.json
- APK SHA-256：`68e8fc19e7cb89b17add461a4928edfd1a350c443cfea7403e88c39b0001e96d`（215,666 字节）
- 可选全套音频：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-audio-20261023.zip`，104,876,443 字节
- APK 自动检查：`python3 scripts/check_android_download_apk.py android-app/build/outputs/apk/release/android-app-release.apk`
- 发行记录：[Android 1.0.14 音标修复与离线按钮隐藏](../RELEASE_PHONICS_AUDIO_1_0_14_20261023.md)
- 固定 release 签名存放于 Mac 用户家目录（仅限发布机，**不得上传 GitHub 或 Windows 网站目录**），详情见 [OTA_RELEASE.md](OTA_RELEASE.md)。

## 测试构建

GitHub Actions 的 `English Point Read Android APK` 工作流在分支 push 后构建 `assembleDebug`，只用于编译校验，**不对外发布 debug 签名 APK**，以免破坏正式 OTA 覆盖安装。

本机需 JDK 17、Android SDK 35、Gradle 8.9，执行 `gradle :android-app:assembleDebug`。

## 仍需完成的真机回归与后续升级工作

- 使用稳定 release 签名发布 v1.0.14；后续复用同一签名、提升 versionCode；音频按需下载缓存，更新 OTA 清单。
- 真机检查声音权限、音频连续播放、左右翻卡、退出返回、学习位置、微信/普通浏览器跳转、不同屏幕尺寸、弱网与断网提示。
- Windows IIS 已在英语点读的专用发布目录启用 `.apk` MIME；不得修改银享惠支付或商户服务。
- 识别**独立英语点读微信小程序**的 AppID 与源码工程后再同步；不要把银享惠小程序当作目标。
