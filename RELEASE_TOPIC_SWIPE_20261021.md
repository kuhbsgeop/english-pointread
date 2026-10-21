# 英语沟通过雅思：主题词联动与灵敏翻卡（2026-10-21）

- Web（Windows IIS）：https://www.liangziheikeji.com/english-pointread/?v=20261021-topic-swipe-1
- Android 独立安装包：1.0.5 / versionCode 6，包名 com.liangziheikeji.englishpointread，使用先前固定的 release 签名（证书 SHA256 ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a）。
- APK：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.5.apk
- APK SHA256：7618267ee5506beca296a467ef99b0310b0421fbdcbbbb812be77ff6b6c30dd9
- OTA：https://www.liangziheikeji.com/english-pointread/app/latest.json，版本 1.0.5 / 6。
- 微信独立小程序 AppID：wxe4d3fc54862089bc，开发版 20261021.5 已通过微信开发者工具上传，Windows 源码目录 C:\PayPal\codex\english-pointread-miniprogram，入口 pages/index/index 和 pages/home/index 均引用当前 Web UI。
- 开发预览码：https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261021-5-preview.jpg。不是微信正式体验版或审核通过码。
- 主题词联动：先使用本主题已经录音的、语法校验过的模板替换词；其余有完整录音的主题词以自身正确的 A/B 问答加入。未为不兼容词机械改句法，未生成假音频。
- 触控：保留垂直滚动及左右滑动；横滑启动距离更短，翻页阈值在手机上约为 7% 视宽，短时间快速甩动进一步放宽；取消滚动手势不触发翻页。
- 反馈：替换表达显示组数/进度、原词/场景来源，并在组切换时淡入侧滑，支持系统减少动画设置及黑暗模式。
- 验证：57 主题回归测试通过、词卡和替换表达 390px 手机视宽的 35px 左滑切换通过、空格/恢复学习位置回归通过；Windows HTML 与 Android APK 公网 SHA256 通过；小程序 AppID 上传成功。
- 尚未验证：真实 iOS/Android/微信设备上所有机型的触控响应、Android 真机 OTA 覆盖安装；微信正式审核尚未提交。
- 与银享惠所有业务系统、签名和上传账号相互隔离。
