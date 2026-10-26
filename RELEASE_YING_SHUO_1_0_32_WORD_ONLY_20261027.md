# 英说点读 1.0.32 · 高频词目录只读单词（2026-10-27）

## 变更范围
- 高频词主题目录页顶部「顺序读 / 循环读」仅按原主题排序播放 `topic.group.words[][3]` 对应英文单词音频；不读音标、释义、例句、词卡内 A/B 小对话或目录底部情景对话。
- 顺序读完成后停止；循环读重头再播；再次点击按钮停止。页面切换复用原有 `stopPlayback` 中止旧播放。
- 具体单词学习卡片的空白整卡朗读、点读 A/B 对话和主题卡片循环仍保持原有完整序列。

## 验证
- `scripts/check_topic_word_only.py`：Chromium/Chrome 真实页面校验所有 57 个主题的词音频 ID 序列、对应高亮词条、顺序/循环/停止、卡片内对话未删除，PASS。
- `scripts/check_inline_js.py`：语法检查通过。
- Android `:android-app:assembleRelease :android-app:lintRelease`：BUILD SUCCESSFUL。
- APK `versionCode=33`, `versionName=1.0.32`；原签名 SHA256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
- 页面本地、Windows IIS 和公网 SHA256 均为 `d097e7a3fb575de6e05ca06c6b87c7d3ff187027cadbd59e6bc3e89b900da2f2`。
- APK 本地和公网 SHA256 均为 `838931ae3e4e66ac2e2a7876672c70a0639842aeddc88eacb47f5684ac547850`。

## 发布
- H5: https://www.liangziheikeji.com/english-pointread/?v=20261027-words-only-132
- Windows H5 备份: `C:\PayPal\codex\english-pointread-release-backups\before-1.0.32-20261027-words-only`
- 安卓 OTA `33/1.0.32` 已更新，APK：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.32.apk
- 微信独立小程序 AppID `wxe4d3fc54862089bc`，`miniprogram-ci` 开发版 `1.0.25` 上传返回 `upload:done` 和 `FINAL_ENGLISH_UPLOAD_DONE=1.0.25`，Windows 独立工程已同步。备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261027.132-202610270025`。
- **开发版上传成功不代表已提交微信审核或审核通过**；当前无审核提交回执。未修改银享惠支付、音响或其他项目。
