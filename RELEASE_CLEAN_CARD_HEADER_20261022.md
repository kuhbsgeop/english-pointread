# 英语沟通过雅思 · 极简卡片头部与小对话（2026-10-22）

- Windows IIS H5：https://www.liangziheikeji.com/english-pointread/?v=20261022-clean-108
- Android 独立稳定签名：1.0.8 (versionCode 9)，包名 `com.liangziheikeji.englishpointread`；APK：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.8.apk
- APK SHA256：`3dc54db724d335c36487cc16a23f7100aa3ffb65f34259522285bc0cd9fcbabd`，证书 SHA256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`，OTA 最新：https://www.liangziheikeji.com/english-pointread/app/latest.json
- 微信独立小程序 AppID `wxe4d3fc54862089bc` 开发版本 `20261022.3`，Windows 独立工程 `C:\PayPal\codex\english-pointread-miniprogram`，保留体验二维码兼容双入口 `pages/index/index`、`pages/home/index`。真实开发预览码：https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261022-3-preview.jpg
- 去除全站及自然拼读/高频词子页面的重复主标题、计数和冗长翻页提示；仅保留返回与核心栏目。
- 底部只保留三栏带线性图标的主导航及外观切换，不在底部放语速。
- 翻页学习卡片的固定顶部右侧展示「正常 / 慢速」及「历史」入口；历史菜单存储最近 10 个学习卡片位置，点记录可返回该学习页；历史仅本机 localStorage，不上传个人数据。自然拼读、主题词与替换卡共用。
- 单词卡内已有 A/B 小对话的，不再附加重复的折叠延伸对话；只有第一张卡没有小对话且主题有延伸对话时，完整展示一段情景问答，无 `<details>`。
- 测试：Chrome 320/390/768 像素模拟通过无多余标题、速度切换、历史列表与返回、无重复折叠区、无 JS 异常或横向溢出；重复性脚本 `scripts/check_clean_card_header.py`。
- Windows 网页、Android APK 和 OTA、微信上传与预览码均已验证。微信正式审核未提交；Android 手机实际覆盖安装及 iOS/微信触屏效果仍待终端验证。
- 银享惠业务、AppID、证书和支付服务均未修改。
