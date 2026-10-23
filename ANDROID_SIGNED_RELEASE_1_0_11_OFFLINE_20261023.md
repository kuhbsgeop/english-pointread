# 英语沟通过雅思 Android 1.0.11 离线音频正式发布

发布日期：2026-10-23。独立项目包名 `com.liangziheikeji.englishpointread`；未修改银享惠。

## 离线范围
- APK 内置首页 `index.html`、词库脚本 `assets/ielts45.js` 与 `assets/topic_learning.js`、全部 **6,231** 条音频（MP3 + M4A，原始音频共 104,069,224 字节）。
- Gradle 的 `syncOfflineLearningAssets` 构建步骤自动同步网页、全部 `assets/` 到 APK；不用人工复制或依赖网站下载录音。
- Android WebView 沿用站点 HTTPS 基址（保持 localStorage 等既有学习进度）；`shouldInterceptRequest` 对 `/english-pointread/assets/` 的音频与词库脚本返回 APK 内置资源，带查询参数也能匹配，兼容媒体 byte-range 请求。资源缺失返回 404，不暗中回落联网获取。
- 断网时可打开已内置的学习页、词汇、词卡、对话、单独点读和连读循环。**外部 Google Fonts 不随包内置**，断网时使用系统字体；访问外部网站及检查下载 OTA 仍须网络。
- 开发目录本地测试：`python3 scripts/check_android_offline_apk.py android-app/build/outputs/apk/release/android-app-release.apk`，逐字节比较打包资源和源码，并校验 ZIP CRC。
- 此次未使用实体安卓设备进行飞行模式离线播放回归，建议实机验证，包括首装后直接断网打开、播放 MP3/M4A、连读/循环、复习位置保留及 OTA 覆盖安装。

## 发布信息
- 正式版本：**1.0.11** / versionCode **12**
- APK URL：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.11.apk
- APK 文件大小：**105,268,229 字节**（约 100.39 MiB）
- APK SHA-256：`83ca351ba4e65b56859ce7e973c3a05b174453a278cfc7e77f2554874f6cfa10`
- 原发行证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`，与旧版 1.0.10 相同
- 原首页 HTML SHA-256：`96568a991f0a859dcc7ae8bd7b2f77c0bf5db519f5da8700584406e6f4e99af4`
- 构建：Gradle `assembleRelease` PASS；APK `apksigner` v2 验证 PASS；本地 APK ZIP 6,234 个资源完整比对 PASS
- Windows IIS 文件 SHA-256 与 Mac 构建相同；公网 HTTP 200，`Content-Length: 105268229`，`application/vnd.android.package-archive`；HTTPS 五个分段（头、25%、50%、75%、尾）逐字节核对均通过。
- 公网 OTA `latest.json`：已发布 versionCode **12**，sha256 与 APK 一致。旧 OTA 备份为 `app/latest.json.bak-1.0.10-before-offline-1.0.11`。
- 旧版签名 APK 未删除。私钥仍仅保存 Mac 私有目录，不提交仓库，也不复制到 Windows。
- 注意：APK 体积较大，升级宜在 Wi-Fi 下完成并保留空间；Android 下载仍需用户确认安装。
