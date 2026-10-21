# 英语沟通过雅思 Android App（独立项目）

本项目包名为 `com.liangziheikeji.englishpointread`，不与银享惠共用代码、应用标识、签名、权限、升级通道或发布目录。

Android 1.0.3 起，APK 内置与源码分支对应的最新卡片 HTML（构建时复制 index.html），并以站点的 HTTPS 地址为资源基址加载现有词汇脚本和音频。这样在 Windows 站点尚未部署新版 HTML 时，也能先体验新的全屏界面；仍需联网加载音频和外部数据。\n\nAndroid WebView 的回退地址为 `https://www.liangziheikeji.com/english-pointread/` 作为学习主页。当前网页已有主题学习、点读、翻页、词句音频和浏览器本机复习进度；App 的 WebView 数据独立于浏览器和其他 App。网页更新后内容在线生效；需要离线音频时须另做缓存/资源打包与功能测试。

## 已发布的正式签名版

当前独立安卓 v1.0.3 已上线：

- APK: https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.3.apk
- OTA: https://www.liangziheikeji.com/english-pointread/app/latest.json
- 固定 release 签名存放于 Mac 用户家目录（仅限发布机，**不得上传 GitHub 或 Windows 网站目录**），详情见 [OTA_RELEASE.md](OTA_RELEASE.md)。

## 测试构建

GitHub Actions 的 `English Point Read Android APK` 工作流在分支 push 后构建 `assembleDebug`，只用于编译校验，**不对外发布 debug 签名 APK**，以免破坏正式 OTA 覆盖安装。

本机需 JDK 17、Android SDK 35、Gradle 8.9，执行 `gradle :android-app:assembleDebug`。

## 仍需完成的真机回归与后续升级工作

- 已生成独立稳定 release 签名，并发布 v1.0.3；后续必须复用同一签名、提升 versionCode 并更新 OTA 清单。
- 真机检查声音权限、音频连续播放、左右翻卡、退出返回、学习位置、微信/普通浏览器跳转、不同屏幕尺寸、弱网与断网提示。
- Windows IIS 已在英语点读的专用发布目录启用 `.apk` MIME；不得修改银享惠支付或商户服务。
- 识别**独立英语点读微信小程序**的 AppID 与源码工程后再同步；不要把银享惠小程序当作目标。
