# 英说点读 1.0.30 · 翻页后空格键朗读当前卡片（2026-10-25）

## 修复原因与方式
- 原问题：在上一张词卡已经获得键盘焦点的情况下，方向键或触摸手势翻页后视觉内容更新为新卡，但 `document.activeElement` 仍是之前的离屏卡片。旧卡片自己的 `keydown Space` 处理器抢先执行并 `preventDefault()`，导致页面全局空格处理器无法运行，听到的仍是上一张卡片内容。
- 现在 `pagerGo` 在卡片索引变更时检查焦点是否位于旧 slide，若是则将焦点移回当前学习翻页层 `pagerEl`，不会打断页外的其它按钮焦点。
- 全局空格播放不再直接调用 `card._playFull()`，统一走 `toggleBlankCardPlayback(pagerState.cards[pagerState.idx])`：第一次开始当前卡整读，第二次空格停止，第三次重新开始；保留单句独立朗读、主题循环及输入框原生空格输入行为。

## 回归验证
- `scripts/check_space_after_page_flip.py` 在真实 Chrome 浏览器移动视口中覆盖高频词、自然拼读、高频句型三个栏目：
  - 旧卡获得焦点时按 `ArrowRight` 翻页、连续方向键换卡、句子内部元素焦点后程序换卡、触摸 Pointer 滑动翻页；
  - 无论哪种翻页都无需点当前卡片，空格朗读的第一段录音 ID 与当前可见卡 `_fullIds[0]` 完全一致；
  - 再次空格停止，按第三次可重播；输入框空格仍输入文字，没有触发朗读。
- `scripts/check_inline_js.py` 语法测试通过；安卓 `:android-app:assembleRelease :android-app:lintRelease` 成功。

## 三端部署
- Windows 发布前备份 H5/OTA：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.30-20261025151135`，返回 `WINDOWS_RELEASE_DONE=1.0.30`、`WINDOWS_OTA=31/1.0.30`。
- H5：`https://www.liangziheikeji.com/english-pointread/?v=20261025-space-page-fix-130`，本地和公网 SHA256 `a8b3b455c2465462222ea4891fc9b725c410d97f96cf019672236a193e80101c`。
- 安卓：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.30.apk`，versionCode31/versionName1.0.30，原签名证书保持不变；公网和本地 APK SHA256 `da73c1c1e7a04928a1d02370993180c850f976c355706e68e01291b197fdb2cc`。
- 微信英语独立小程序 AppID `wxe4d3fc54862089bc`：Windows `miniprogram-ci` 上传开发版 **1.0.23** 成功，返回 `CI_PROGRESS=upload:done` 和 `FINAL_ENGLISH_UPLOAD_DONE=1.0.23`；Windows独立源码已同步，并备份至 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.130-20261025151236`。
- 开发版上传成功**不是**审核提交成功；尚无提审回执。不涉及银享惠、支付或音响项目。
