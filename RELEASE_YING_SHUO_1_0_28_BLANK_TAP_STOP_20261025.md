# 英说点读 1.0.28 · 卡片空白点击播放/停止

日期：2026-10-25

## 修复内容
- 高频词、自然拼读、高频句型卡片的非交互空白区域：第一次点击顺序播放当前完整卡片，再点击同卡空白立即停止，第三次点击从头播放。
- 支持点击卡片外的页内空白停止，同一点击不会冒泡触发两次播放器。点单句、音素/单词/例句、右上角独立循环、翻页等仍各自独立。
- 播放状态以当前卡片+音频请求 token 为准；在播放完毕、翻页、外部停止、单句启动或其他播放开始时自动清除本页空白点击状态，不误判旧队列为仍在播放。
- 保留词卡的情景拓展、小对话之间2秒、整主题循环、词卡收藏、自然拼读、高频句型第一页循环整主题和其他页单页一次播放、扫把清除记录。
- 没有修改业务支付、音响或银享惠小程序。

## 自动回归测试
- `scripts/check_blank_tap_toggle.py`：移动端 Chrome 对高频词、自然拼读、高频句型分别验证首次开始、再次停止、再点重新开始、点单句切换状态、点页内空白停止；无页面异常。
- `scripts/check_broom_and_pattern_controls.py`、`scripts/check_all_word_scenes.py`、`scripts/check_home_launch.py`、`scripts/check_dialogue_playback_order.cjs`、`scripts/check_inline_js.py` 和 `git diff --check` 回归通过。
- Android `:android-app:assembleRelease :android-app:lintRelease` 成功，versionCode 29、versionName 1.0.28，沿用原应用签名。

## 发布与版本回执
- Windows 部署前备份 `C:\PayPal\codex\english-pointread-release-backups\before-1.0.28-20261025111110`，服务器返回 `WINDOWS_RELEASE_DONE=1.0.28`，OTA `29/1.0.28`。
- H5：`https://www.liangziheikeji.com/english-pointread/?v=20261025-blank-tap-stop-128`，公网 SHA256 `3ea308d76199767d6ed943235818c5a1b4e5b6b709ed1855bd026a073a3d32f6` 与本地一致。
- Android APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.28.apk`，SHA256 `a207ef27cf3b1670a730947f085a3bcb8f1c6693db5cb70c5ed7bd2e565607f1`；公网上的 `app/latest.json` 已更新，APK hash 一致。
- 微信独立英语小程序 AppID `wxe4d3fc54862089bc` 上传开发版本 **1.0.21** 成功，`CI_PROGRESS=upload:done` 与 `FINAL_ENGLISH_UPLOAD_DONE=1.0.21`。Windows 独立工程 `C:\PayPal\codex\english-pointread-miniprogram` 已同步，备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.128-20261025111203`。
- **微信未确认提交审核**，只有开发版上传成功，不得误报审核成功。
