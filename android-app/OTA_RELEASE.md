# 英语沟通过雅思 Android 独立发布 / OTA

## 对外链接（已在 Windows IIS 独立英语目录发布）
- Android 1.0.3 正式签名 APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.3.apk`
- Android OTA JSON：`https://www.liangziheikeji.com/english-pointread/app/latest.json`
- Windows 原始目录：`C:\PayPal\codex\english-pointread\app`
- IIS 仅在此目录的 `web.config` 新增 `.apk` MIME 映射；`.json` 由站点已有 MIME 映射提供。不触碰银享惠业务。

## v1.0.3 发布验证
- package ID：`com.liangziheikeji.englishpointread`
- versionCode：`4`，versionName：`1.0.3`
- APK SHA-256：`778f84a0415b6a57ec636b28de612f24870c3f9f34547ed27fe4348976b02d66`
- 独立发布签名证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`
- 本地 Android Gradle release 编译：`BUILD SUCCESSFUL`；APK apksigner v2 验证通过。
- 远程 Windows 文件与本地 SHA-256 相同；公网 HTTPS 下载 HTTP 200、Content-Type 正确；OTA JSON 可拉取。
- Android 真机安装及后续真实覆盖升级仍需终端测试，不能把静态测试描述为真机通过。

## OTA 规则
1. 启动时向 `/english-pointread/app/latest.json` 请求版本。
2. 仅当 versionCode 大于本机时提示用户；必须是官网 HTTPS 的 app 目录下的 APK URL，并具有 64 字符 SHA256。
3. 用户确认后通过 Android DownloadManager 下载，校验下载 APK 的 SHA256，再转 Android 系统安装器；用户必须允许安装升级。
4. Android 不支持未获设备管理权限的静默安装。保留原包名和固定的 release 签名密钥是未来覆盖安装的必要条件。
5. 发布更新：以相同证书打包 `versionCode > 4` 的 APK → 复制到独立 Windows IIS 目录 → 确认网络下载与 SHA256 → 最后原子更新 latest.json。先 APK 后元数据。
6. 禁止使用原来 CI debug APK（签名不一致）来覆盖当前发行版。可能需要卸载之前手动安装的 1.0.2 测试包。

## 签名托管
持久发布密钥保存在发布机用户家目录 `~/.config/english-communication-ielts/`（含 `signing.env`、`english-communication-ielts-release.jks`），不在 Git 仓库或 IIS Web 根目录；权限为当前用户只读。后续必须保存同一密钥，另行进行安全离线备份。不应向网页、GitHub CI 日志或小程序泄露密钥/密码。
