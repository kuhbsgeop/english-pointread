# 安卓独立正式版 1.0.9 签名与 OTA 发布记录

- 日期：2026-10-22。项目独立于银享惠，包名 `com.liangziheikeji.englishpointread`。
- 在此前独立安卓正式版 **1.0.8（versionCode 9）** 上升级到 **1.0.9（versionCode 10）**，沿用原 keystore、alias、release 签名证书。证书 SHA-256 为 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`；实际打包前以 keytool 对比旧版 APK 指纹，Gradle `assembleRelease` 执行成功。
- 新版安装包：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.9.apk
- APK SHA-256：`a550782d4e5db51157f9d9dc87840b5c83ba8a99e6315bbc1018cbb5370ebe22`，已通过 Windows 暂存、原子移动、HTTPS 公网下载校验，服务器返回 200 与 Android APK MIME。
- 使用 `aapt dump badging` 验证 `versionCode=10 / versionName=1.0.9`；`apksigner verify` 验证 v2 APK 签名，新旧正式证书指纹完全相同。
- APK 内 `assets/index.html` SHA-256 为 `4f3aff8251e7a5af43e2abab2c87651969fc2d9dc60c46e0c79936e73240ae6f`，与当前 `index.html` 和 Windows 已部署网页版一致。功能包括底部「首页/自然拼读/高频词」，删二级页左上角返回和底部外观按钮，保留卡片右上角外观。
- OTA 元数据：https://www.liangziheikeji.com/english-pointread/app/latest.json。先验证新 APK 公网可用及完整哈希，备份原 `latest.json` 至 `C:\PayPal\codex\english-pointread\app\latest.json.bak-1.0.8-20261022`，再更新成 `versionCode=10, versionName=1.0.9`，重新读取公网 JSON 验证 URL 和 SHA256。
- 服务器路径：`C:\PayPal\codex\english-pointread\app\EnglishCommunicationIELTS-1.0.9.apk`，本地签名二进制备份在 `~/.config/english-communication-ielts/releases/EnglishCommunicationIELTS-1.0.9.apk`（私有权限）；未向代码库提交签名密钥或凭据。
- Android OTA 下载时验证 SHA-256，安装需用户确认和可能的 Android 安装权限；已测试签名/可下载/OTA 配置，尚未在真机完成覆盖安装。
- 独立微信小程序保持 AppID `wxe4d3fc54862089bc`，版本 `20261022.4`；未执行微信审核/更新。银享惠所有业务系统未改动。
