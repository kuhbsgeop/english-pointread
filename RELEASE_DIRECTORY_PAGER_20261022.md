# 英语沟通过雅思 · 目录与卡片分离（2026-10-22）

## 三端代码同步

- Windows H5：https://www.liangziheikeji.com/english-pointread/?v=20261022-directory-pager-1
- Windows IIS 英语站点：`C:\PayPal\codex\english-pointread`；变更前已保留 `index.html.bak-directory-20261022`，公网 HTML 哈希相符。
- Android 固定签名 1.0.6 / versionCode 7，包名 `com.liangziheikeji.englishpointread`，APK 地址：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.6.apk
- APK SHA-256：`1c61192bcb06136a52c63479468cc2c1450386097e583250833dc9d3bb14842a`，沿用正式发布证书 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
- OTA：https://www.liangziheikeji.com/english-pointread/app/latest.json（已公开上线 code 7）。
- 独立微信小程序 AppID `wxe4d3fc54862089bc` 已使用微信开发者工具上传 `20261022.1`，Windows 源码目录 `C:\PayPal\codex\english-pointread-miniprogram`。原 `pages/index/index`、`pages/home/index` 两个入口继续可用，均引用新版独立 H5。
- 微信真实开发预览码：https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261022-1-preview.jpg 。非审核版、非正式发布。

## 页面规则

- 顶部精简为必要的项目标题；栏目、语速和外观按钮在底部固定半透明栏，正文保留安全内边距，不会盖住卡片。沉浸阅读全屏时底栏被卡片遮住，阅读页有独立底部控制。
- 高频词首页只呈现搜索与 57 个紧凑主题入口；原单词卡片和练习面板仍留在隐藏 DOM 供全屏卡片及语音功能使用，不在目录页展示。
- 目录主题删掉无意义编号、部分冗余前缀，只保留主题核心名称；保持名称唯一。
- 点击主题立即打开全屏翻页学习，首访从该主题首张卡开始，再次进入恢复上次学习进度；点关闭返回目录，不打开过渡介绍页。
- 保留双向滑动、点击空白/空格顺序读、重点词高亮、完整问答、语法、替换表达和深色模式。

## 验证

- Chrome Playwright 在 320、390、768 像素视宽通过目录-only、直接进入、方向键翻页、返回目录、无 JS 错误与无横向溢出测试。
- 追加回归：57 个主题名称唯一、搜索、主题页码恢复、空格朗读及底部语速控件通过。
- 兼容的新用例：`python3 scripts/check_directory_pager.py` 在 320/390/768 视宽均通过。旧 `check_keyboard_resume.py` 等历史脚本的部分选择器仍基于原展开式目录，运行时需另行更新，不可视为新版回归标准。
- Android Gradle release 编译、APK 固定签名与版本号验证通过；公网 APK 下载和 OTA JSON SHA-256 验证通过。
- 微信 CLI 已返回目标 AppID 的 upload 和 preview 成功回执；真实手机及微信正式审核仍需独立核实。
- 未修改银享惠项目、签名、公众号或微信小程序。
