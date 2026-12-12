# 英说点读 1.0.54 发布交接

2026-12-13（北京时间）。基于 6630e291 / ffe5b99f 的批量宫殿对话就近排位优化，缓存版本 `20261213-palace-layout-154`，安卓 1.0.54 / 55，微信开发版 1.0.46。

- H5 正式页面及 palace-dialogue-preview.html 已部署；公网两份 HTML SHA-256 均为 `dc065ee56a569f7cba8005b1c15e1150b69416eff2451382cd16f105139048f1`。
- Android assembleRelease、lintRelease 及正式 V2 签名检查通过，证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。APK 公网完整下载 SHA-256 `10843333591bc27c1e459d2a25452bebe5ee63849e787bfcdce1634a11c3b719`，与 IIS 文件和构建包一致；OTA 已原子更新，公网 latest.json 返回 1.0.54 / 55。Mac 首次下载中断，Windows 通过公网 HTTPS 完整下载校验成功。
- 微信开发版 1.0.46 使用正式 AppID wxe4d3fc54862089bc 上传成功，CI 返回 `FINAL_ENGLISH_UPLOAD_DONE=1.0.46`。管理员远程桌面断开，未提审、未正式发布。仅使用独立 staging 工程上传，没有替换服务器上的微信项目源目录。
- H5 和微信入口 JS 语法通过。Android、微信真机操作仍待验收。
- 仅更新英语点读静态目录与 OTA，未重启 IIS 或改动银享惠业务。

回滚备份：`C:/PayPal/codex/english-pointread-release-backups/before-1.0.54-20261213`，先恢复 OTA 清单再恢复两份 HTML；已安装新 APK 的设备须用更高版本号同签名包修复。发布产物及微信 ZIP 在 Windows `C:/PayPal/codex/english-pointread-staging/1.0.54/`。
