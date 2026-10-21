# 英语点读 Android App（独立项目）

本项目包名为 `com.liangziheikeji.englishpointread`，不与银享惠共用代码、应用标识、签名、权限、升级通道或发布目录。

Android WebView 只在 App 内加载 `https://www.liangziheikeji.com/english-pointread/` 作为学习主页。当前网页已有主题学习、点读、翻页、词句音频和浏览器本机复习进度；App 的 WebView 数据独立于浏览器和其他 App。网页更新后内容在线生效；需要离线音频时须另做缓存/资源打包与功能测试。

## 测试构建

GitHub Actions 的 `English Point Read Android APK` 工作流在分支 push 后构建 `assembleDebug`，产物在工作流 Artifacts 里（14 天）。测试 APK 使用 CI 的**临时 debug 签名**，不能作为正式分发安装包，后续编译可能无法覆盖安装。

本机需 JDK 17、Android SDK 35、Gradle 8.9，执行 `gradle :android-app:assembleDebug`。

## 正式发布前必须完成

- 单独生成并妥善保管英语点读 App 的 release keystore，配置签名后构建 release APK；不要复用银享惠 keystore。
- 真机检查声音权限、音频连续播放、左右翻卡、退出返回、学习位置、微信/普通浏览器跳转、不同屏幕尺寸、弱网与断网提示。
- Windows IIS 使用英语点读的专用发布目录和下载 URL；不修改银享惠支付或商户服务。
- 识别**独立英语点读微信小程序**的 AppID 与源码工程后再同步；不要把银享惠小程序当作目标。
