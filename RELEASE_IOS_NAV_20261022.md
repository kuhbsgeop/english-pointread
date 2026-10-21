# 英语沟通过雅思 · 苹果风格底部图标导航（2026-10-22）

- Web 最新版（Windows IIS）：https://www.liangziheikeji.com/english-pointread/?v=20261022-ios-nav-1
- Android 独立签名 APK 1.0.7，versionCode 8：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.7.apk
- Android OTA：https://www.liangziheikeji.com/english-pointread/app/latest.json
- APK SHA256：`eabc7681b90d829d74657bcd87c0effd8ebad2bb20186560c83c3ad055acc821`，证书 SHA256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。复用旧正式签名，不复用银享惠签名。
- 微信独立小程序 AppID `wxe4d3fc54862089bc`：开发版 `20261022.2` 已上传，两个入口 `pages/index/index`、`pages/home/index` 同步最新 H5；Windows 独立工程 `C:\PayPal\codex\english-pointread-miniprogram`。
- 真正的微信开发预览二维码：https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261022-2-preview.jpg
- 主导航：3 个栏目，图标上、文字下；语速按钮、主题页功能按钮、练习上一组/下一组/换词/问答/停止和翻卡入口均使用线性矢量图标、圆角胶囊及轻按压反馈。没有从 CDN 获取图标字体，也没有增加外部请求。
- 支持系统深色模式、显式浅色/深色主题、减少动态效果；内容与底部栏保持安全间距。H5、Android WebView 和微信 web-view 使用统一 HTML 样式。
- 五种屏宽 320、375、390、430、768 Chrome 回归：导航/功能图标可渲染、页面无横向溢出、卡片问答可见、五个练习按钮保留、浅深主题状态正常、没有脚本报错。
- 通过 Windows IIS 网站 HTML、公网 Android APK 与 OTA JSON SHA256 校验。小程序 CLI 明确回报 `upload`、`preview` 成功，开发预览码远端图片 SHA256 一致。
- 未提交微信正式审核；尚未在所有手机上验证 WebView 手感和 Android 真机覆盖 OTA。
