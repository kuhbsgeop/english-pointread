# 英语沟通过雅思：底部首页导航与正文清理（2026-10-22）

## 页面改动
- 底部从左到右：**首页 / 自然拼读 / 高频词**。原复习卡功能和数据仍在「首页」中；首页图标改为房屋轮廓。
- 底部不再出现明暗模式切换；学习卡片全屏右上角原有的明暗切换继续可用。
- 自然拼读和高频词二级页取消左上角的「返回」，用固定底部导航在三栏间直接切换。
- 页面最下方移除冗长的音源署名说明及超链接，保持学习页面干净。由于短音 /ɪ/ 使用 CC BY-SA 3.0 许可音源，署名/来源/许可证仍可在对应 IPA 卡片的 ⓘ 中展开，保留必要版权信息。
- 不改变朗读、速度控制、词高亮、问答、替换表达、历史记录与原有学习进度逻辑。

## 发布与验证
- Windows IIS 网页已发布：https://www.liangziheikeji.com/english-pointread/?v=20261022-home-nav-109
- Windows 旧网页备份 `C:\PayPal\codex\english-pointread\index.html.bak-home-nav-20261022`；公网 HTML SHA256 与实际上传文件相同：`4f3aff8251e7a5af43e2abab2c87651969fc2d9dc60c46e0c79936e73240ae6f`。
- 独立微信小程序 AppID `wxe4d3fc54862089bc` 开发版本 `20261022.4` 已成功上传，双入口保留；Windows 工程 `C:\PayPal\codex\english-pointread-miniprogram` 已更新。
- 微信真实开发预览码：https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261022-4-preview.jpg；尚未提交微信正式审核。
- Chrome Playwright 320、375、390、768px 测试通过：三个栏目的顺序与文字、首页默认选中、二级页无返回、底栏无明暗按钮、卡片右上角明暗按钮存在、IPA 授权链接按需显示、首页与两栏目间切换、无横向溢出及 JS 异常。
- **Android 仍为已签名版本 1.0.8（versionCode 9）**：本次新源码编译尝试缺少原稳定发布签名，产物是 `android-app-release-unsigned.apk`，不能进入 OTA。没有发布 1.0.9，也没有更新旧版本 `latest.json`。Android 需要使用原安全签名环境重新构建、签名及真机验证后才能发布；绝不将未签名文件提供用户或覆盖现有 APK。现有安卓仍使用旧打包 UI。
- 没有修改银享惠任何业务系统、账号、包名、签名或微信小程序。
