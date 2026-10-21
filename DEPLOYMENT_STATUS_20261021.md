# 英语沟通过雅思 · 2026-10-21 发布记录

## 项目隔离
- GitHub 私有仓库：`kuhbsgeop/english-pointread`
- 项目不使用银享惠 AppID、安卓包名、更新渠道、小程序上传凭据或业务源码。

## 网页上线
- 地址：https://www.liangziheikeji.com/english-pointread/?v=20261021-brand-v102
- Windows IIS：站点 `ZF` 独立虚拟目录 `/english-pointread`，文件目录 `C:\PayPal\codex\english-pointread`
- 已备份原入口：`C:\PayPal\codex\english-pointread\index.html.bak-brand-20261021`
- 已部署入口：`index.html` SHA256=`3ef8101064bfa6562ce6df4853798cbdca14c632db1bb069c794b177b2261934`
- 外网校验：HTTPS 200，HTML 354457 字节，摘要与部署文件一致；两个 JS 词库分别 HTTP 200。
- 发布操作未更改支付、商户、MQTT 的 IIS 配置或目录。

## 安卓测试版本
- 中文名：英语沟通过雅思
- 包名：`com.liangziheikeji.englishpointread`
- 版本：1.0.2（versionCode 3）
- 预发布：https://github.com/kuhbsgeop/english-pointread/releases/tag/english-pointread-test-19
- 测试 APK：`EnglishCommunicationIELTS-v1.0.2-test.apk`
- CI 已成功构建并上传测试包；尚未配置持久的正式 release 签名和公共 Windows APK 直链，真机回归未完成；不要称为正式版。

## 微信小程序待审核工程
- 目标 AppID：`wxe4d3fc54862089bc`
- 新增独立源码：`wechat-miniprogram/`，Windows 对应位置 `C:\PayPal\codex\english-pointread-miniprogram`
- 工程里的标题和 projectname 都是“英语沟通过雅思”。
- 采用独立 `web-view` 加载官网，业务域名 `www.liangziheikeji.com` 需在微信后台先验证并加入业务域名白名单。
- 这只是供目标 AppID 导入/编译的待发布代码；**尚未使用该 AppID 的开发者资质上传代码、提交审核、正式发布或变更微信公众平台的官方小程序名称**。
- 与现有小程序工程的关系未确认时不覆盖旧工程，尤其不得接触银享惠微信小程序。
