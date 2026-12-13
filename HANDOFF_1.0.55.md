# 英说点读 1.0.55 发布交接

2026-12-13（北京时间）。

## 功能
- 记忆宫殿每个场景的「全部收起」后增加锁图标，默认锁定。
- 解锁后可在图片区域直接拖动小对话卡片；锁定后禁止拖动。
- 卡片位置按主题 + 场景 + 卡片 ID 保存到本机 `localStorage`，使用相对坐标适配窗口变化；刷新、重启后恢复。
- 锁定状态也保存在本机。数据不上传、不在不同设备之间同步；每台设备/浏览器容器独立保存。
- 旋转全屏查看器中拖动使用屏幕坐标到画布坐标的转换，兼容 CSS 横屏。
- H5、安卓 WebView、微信 WebView 共用同一页面逻辑；微信开发版入口缓存版本为 `20261213-palace-layout-155`。

## 验证
- `scripts/check_inline_js.py` 与两个微信入口 JS 的 Node 语法检查通过。
- `scripts/check_palace_dialogue_drag.py`：桌面鼠标拖动、锁定阻止移动、触屏拖动、重载恢复、窗口尺寸变化后归一化位置恢复均通过。
- `scripts/check_palace_dialogue_preview.py`：49 场景 / 795 热点、批量展开/收起、对话播放与触摸滚动通过。
- `scripts/check_palace_viewer.py`：全屏查看器、CSS 横屏、移动端适配及原有交互通过。
- Android `assembleRelease` 与 `lintRelease` 通过；正式签名证书 SHA-256 与之前版本一致：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。

## 版本
- H5 缓存修订：`20261213-palace-layout-155`
- Android：`1.0.55` / versionCode `56`
- 微信开发版：`1.0.47`（仅开发版上传，不代表已提交审核或正式发布）

## 发布边界
只更新英说点读独立站点、Android APK/OTA 和独立微信小程序开发版；不改银享惠，不重启共享 IIS 服务。

## 已发布与回滚
- H5 正式页与独立对话预览页已上线，公网 SHA-256 均为 `8143fef01299b8ea624845a322713ead6c67ed0a2defa8e28214b3dccb53145c`。
- Android APK `EnglishCommunicationIELTS-1.0.55.apk` 已上线；公网完整下载校验 SHA-256：`2e8fa86089d9908ed672f44cba3564d4ff5cc8d5df09637669f35fa6774e66e6`；OTA 清单已更新至 versionCode 56。
- 微信开发版 1.0.47 上传成功（CI 返回 `FINAL_ENGLISH_UPLOAD_DONE=1.0.47`），尚未提审。
- 发布前备份：`C:/PayPal/codex/english-pointread-release-backups/before-1.0.55-20261213`。
- 功能代码已推送 GitHub 分支 `cursor/memory-palace-tab-8f26`，代码提交 `45292e9b`。
