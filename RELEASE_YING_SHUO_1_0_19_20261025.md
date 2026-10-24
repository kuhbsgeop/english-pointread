# 英说点读 1.0.19 / 微信 20261024.119 — 2026-10-25

## 发布内容
- Android 桌面应用名称与升级提醒改为「英说点读」；保留原包名 `com.liangziheikeji.englishpointread`，以保持 OTA 覆盖升级与本地学习进度。替换 Android 多密度启动图标。
- 微信独立小程序 AppID **wxe4d3fc54862089bc** 的工程、导航栏、分享标题改为「英说点读」，工程包含 512px PNG 图标素材。**微信公众平台的小程序官方名称和头像不可通过代码上传自动修改，需管理员单独申请或确认。**
- 纠正词卡自动朗读：词 → 例句 → 「情景拓展」（界面编号 4）→ 「小对话」（界面编号 3），拓展与小对话之间仍停顿 2 秒；整主题连读与整卡队列一致。
- H5 在线页面与 Android 内置 HTML 同步同一最新页面版本，不修改银享惠支付服务。

## 已验证并发布
- Android 正式版：versionCode **20**、versionName **1.0.19**，正式签名证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a` 与原版本一致。Gradle assembleRelease 与 lintRelease 通过；APK SHA-256 `d8e2838048b4b715e99c7ed49be3fc6b31054d3cfaca0396127b097eed46c690`，公网原始字节复核相符。
- 公网下载：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.19.apk`。OTA `https://www.liangziheikeji.com/english-pointread/app/latest.json` 指向 20 / 1.0.19，且保留签名检查与 SHA-256 校验；用户仍需在系统界面确认安装。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261024-reading-order-119` 公网 SHA-256 `73745e5ab3fab27944e9d86698aa52a9567f3132f90b1edf470e719218fac450` 与 Mac/Windows 一致。
- PNG 图标公网 `https://www.liangziheikeji.com/english-pointread/app/ying-shuo-diandu-icon.png`，SHA-256 `699d9c9152b05bb9e8e9ac559ea0c90dc4aaa3b5a344f5940215e6e1cb1835e8`。
- Windows 发布前已经保留旧版 H5 和 OTA 备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.19-20261025001645`。
- HTML JavaScript 语法检查通过；朗读顺序与段落间隔 2 项新增专项 Node 回归通过。旧版 Playwright 脚本 `check_pager_modes.py` 引用了已删除的 `#entry-words` 入口，本次没有把它当作通过的浏览器回归。真实安卓和微信端尚需现场试听核验。

## 微信小程序审核状态
- Windows 代码 ZIP `C:\PayPal\codex\english-pointread-staging\1.0.19\english-mini-20261024.119.zip`，SHA-256 `512ace6b6b61ac9b47ab91d413904c939aa9fa959673f821552e75441018d006`，已校验并解压。
- 独立小程序源码已同步到 Windows `C:\PayPal\codex\english-pointread-miniprogram`，原工程备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261024.119-20261025002231`。
- **没有微信开发版上传成功回执，也没有提交审核单号；不能说“已送审”**。Windows `miniprogram-ci` 使用独立正式 AppID 与独立上传密钥尝试版本 `20261024.119`，但微信服务返回 `41001 access_token missing`；Mac 微信开发者工具命令行本地初始化失败。既有线上小程序未被替换。
- 接下来需要管理员通过已登录的微信开发者工具打开上述 Windows 独立项目并上传 `20261024.119`，然后登录 <https://mp.weixin.qq.com/> → 版本管理 → 提交审核，另外在账号资料按规则更名并更换头像。审核和发布为两个独立动作；均需真实回执才可标记完成。

## 部署限制
未重启 IIS、Java 服务、SQL 或修改支付项目。保留 Windows 旧版 APK 和网页备份；如需要回退网页与 OTA，须先核对并恢复对应备份，再验证公网 SHA。旧 APK 不能直接以低 versionCode 覆盖高版本。
