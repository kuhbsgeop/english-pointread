# 英语沟通过雅思：音标独立录音与隐藏离线按钮（2026-10-23）

本次仅针对独立英语项目，未修改银享惠。

## 修复内容
- 自然拼读 22 张卡已分别标明对应 IPA 发音；点击音标/音标播放按钮只触发独立音素录音；示例词行才会朗读完整单词；点击“整卡读”仍按音素×3、例词×3、句子、对话顺序朗读。
- 新增 18 条可追溯来源的独立 IPA MP3 录音；既有短 /ɪ/ 单音录音保留。录音基于 Wikimedia Commons IPA vowel/consonant charts 等素材，卡片的 ⓘ 展示各音频文件的来源/作者/许可详情链接。音源文件置于 `assets/audio/ipa_*.mp3`。
- Android 隐藏右上角“↓ 离线音频”浮动按钮。**轻量 App、逐条联网缓存、已缓存离线点读、OTA** 不受影响；已有的完整音频包文件没有删除，但本版本暂不主动显示全量下载入口。
- H5 正式页面和安卓内嵌页面同步：`https://www.liangziheikeji.com/english-pointread/?v=20261023-ipa-audio-v113`。
- 本次没有改动微信小程序的其他功能或银享惠应用；微信独立小程序 WebView 缓存版本指向新 H5，上传开发版仍需正式审核才对所有用户生效。
- 独立微信小程序 AppID `wxe4d3fc54862089bc`，**开发版 20261023.1 已上传且预览成功**。预览二维码：`https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261023-1-preview.jpg`；**未提交微信正式审核/正式发布**。

## 发布检查
- H5 源 HTML / 公网 SHA256：`49d3109fe2858a5410d6520fa7a5e65ba7d77608e05e623b3c634d483a3fdda4`。
- 18 条 IPA MP3 公网资源逐字节校验通过。
- Android 版本 **1.0.13 / versionCode14**，原正式签名继续使用。
- 正式 APK `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.13.apk`，**215,238 字节**，SHA256 `1c7604df3a27051025b6414aba570d398faad4d1ae2511b344056a6caab0d29d`。
- 签名证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a` 与旧版本一致，APK v2 签名验证通过。
- 运行 `python3 scripts/check_phonics_click_audio.py` 浏览器回归通过：模拟点击音标调用 `ipa_ae`，点击 `cat` 示例词调用 `x_cat`，并验证学习进度恢复。
- OTA `https://www.liangziheikeji.com/english-pointread/app/latest.json` 已指向 versionCode14；旧 OTA 已备份为 `latest.json.bak-1.0.12-before-phoneme-1.0.13`。
- 原有 1.0.12 签名 APK 保留；未进行实体安卓真机音标发音听感测试，建议安装后点测短 a /æ/、短 i /ɪ/、sh /ʃ/、th /ð/ 与各自例词。
