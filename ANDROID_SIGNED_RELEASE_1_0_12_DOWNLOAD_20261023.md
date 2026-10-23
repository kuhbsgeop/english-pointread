# 英语沟通过雅思 Android 1.0.12（音频下载版）发布记录

发布日期：2026-10-23。仅独立安卓 App，H5、微信独立小程序与银享惠不变。

## 用户体验
- APK 精简为 214,478 字节，内置首页及两份核心学习词库 JS；**不再把 6,231 条音频塞进安装包**。
- 在线点读按需从原 HTTPS 网站下载音频，保存到 App 私有缓存，听过的音频下次可断网重听。
- App 顶部浮动「↓ 离线音频」入口：用户主动选择「下载全部」，一次下载完整音频 ZIP（104,876,443 字节），支持断点续传。校验 SHA-256 和音频数量、总大小后解压到 App 私有目录；下载完成后可离线使用全部音频。
- 下载过程中断/失败可重试；未下载全套时，未听过且未缓存的音频断网无法播放。升级不会清除用户 WebView localStorage 学习进度；卸载应用会删除本地缓存。
- Android OTA 依旧需要联网及系统安装确认；外部字体未随 APK 下载包，离线使用系统字体。

## 服务器下载文件
- APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.12.apk`
- 包名：`com.liangziheikeji.englishpointread`，versionName `1.0.12`，versionCode `13`
- APK SHA-256：`7a6e7821e9c7cca731aba5efb907fab73d1186b85fb897011f03daf29d3e0ec9`
- 同一正式签名证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`
- 可选音频 ZIP：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-audio-20261023.zip`
- ZIP SHA-256：`177742cecb3f53f9d8457f0ef0444c1c6456278c4fd37fd99fa98c3790a4c50b`；包含 6,231 个音频文件和校验 manifest，音频原始字节 104,069,224
- 最新 OTA：`https://www.liangziheikeji.com/english-pointread/app/latest.json`，已指向 code13 / 1.0.12；前版 OTA 备份 `latest.json.bak-1.0.11-before-download-1.0.12`
- 服务器 ZIP 整包 SHA 与 Mac 打包相同；公网 HTTP 200、Accept-Ranges，有效的 HTTP 206 分段内容与源 ZIP 相同。

## 开发和验收
- `scripts/build_downloadable_audio_pack.py` 在 Mac/CI 源音频目录生成确定性的 ZIP；修改音频后需重新计算 SHA，更新 `AudioDownloadManager.PACK_SHA256`，并发布新资源文件/版本。
- `scripts/check_android_download_apk.py` 确认 APK 只带 HTML 和两份词库脚本，避免误把 100MB 音频又塞进安装包。
- Gradle assembleRelease、apksigner v2、资源完整性检查及公网 ZIP 分段校验通过；音频包请求按 HTTPS 域名白名单、内容长度和固定 SHA-256 验证。仅允许预定相对音频路径解压。
- **尚未完成安卓实体设备的“先下载全套音频→飞行模式→顺序读/循环读”测试**。用户首次安装应在有网情况下下载音频包，若希望离线听全部。
- 旧版 1.0.11 APK 保留，可进行谨慎回滚，但低 versionCode 不能直接覆盖升级，需要重新发布递增 code 的回滚版。
