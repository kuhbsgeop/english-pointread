# 英说点读 1.0.24 · 替换表达单卡内左右换词（2026-10-25）

## 用户要求
1. “替换表达”不能只有一个共享练习。主题内每个词都有自己的录制问答。
2. 整个替换表达页面保持一张固定卡片；左右横滑仅更换主题词和当前 A/B 对话，不是将卡片本体推出屏幕。
3. 点击卡片任意非交互空白处，要从头读完当前词相关的所有问答，句间 2 秒。点击单句只读单句。
4. 取消卡片底部多余的“换词”和“问答”按钮/旧的单一共享练习板；不破坏收藏、词卡模式、主题循环、启动首页和旧学习记录。

## 实现
- `makeTopicDeck` 现在对每个主题的全部词生成独立词级练习记录，每条直接使用原有 `WORD_DIALOGUES` 的完整录音；如果主题句型音频跟当前词匹配，再追加另一组录音，不合成不存在的句子。
- 浏览器实测 57 个主题共计 1267 个词，**1267 个词都有自己的对应问答**，排列顺序与原主题词目录一致。
- 练习模式使用单个 `.practice-fixed-host`，每次在宿主内部替换当前词的实际 DOM，`pagerTrack` 始终保持 `translateX(0%)`；手指左右滑动或者键盘左右键都会切换词，但不会把整个卡片滑出去。
- 当前卡片空白处顺序读完这一个词的所有 A/B 录音，句间 `2000ms`；主题连续朗读从第一个词到最后一个词的所有对应完整录音，2 秒间隔，屏幕上的词跟声音同步更新。
- 切换回原词卡模式后，保留当前的词位置；学习历史继续保存当前主题与选词索引。收藏对应唯一词 ID，并沿用旧收藏状态。
- 保留英说点读独立的 AppID，不碰银享惠项目。

## 测试和构建
- `scripts/check_per_word_practice.py` 移动 Chromium 测试通过：1267 词覆盖、单一卡片、模拟真实 Pointer 横向滑动更换词、DOM/页码/音频一致、点击卡片空白触发2秒整卡播放、点击单句独立播放、词卡模式往返不丢索引、全主题问答播放队列。
- `scripts/check_inline_js.py`、`scripts/check_sentence_patterns.py`、`scripts/check_home_launch.py`、`scripts/check_dialogue_playback_order.cjs`、`git diff --check` 均通过。
- Android `:android-app:assembleRelease :android-app:lintRelease` 成功，应用 `英说点读`，包名 `com.liangziheikeji.englishpointread`，正式签名指纹 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a` 延续原版。
- Android 最新 `versionCode=25` / `versionName=1.0.24`，APK SHA-256 `dac1dc87a6b8094091e66a7a7640d41a050ac5d0c76ddb61b768d95eb8555cfb`，APK 内明确包含新版 `practice-fixed-host`。

## Windows 和公网
- Windows 服务器 `47.106.237.107` 已先校验全部 staging 文件哈希、备份上一版网页/OTA 后正式更新。
- 备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.24-20261025092124`。
- 公网 H5：`https://www.liangziheikeji.com/english-pointread/?v=20261025-practice-inline-124`。SHA-256 `7a7a3674c0077361ffa18cd0d599634ced1cbb30899dfa223b9d7a3b4465f2c8`，与本地一致。
- 公网 APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.24.apk`，SHA-256 与本地一致。
- OTA `https://www.liangziheikeji.com/english-pointread/app/latest.json` 已切换至 `versionCode=25/versionName=1.0.24`，包含 APK hash；未触碰音响或支付服务。

## 微信小程序（准备完成，但尚未上传）
- AppID `wxe4d3fc54862089bc`，待上传的微信开发版版本号 `1.0.19`，最新代码 ZIP：`english-mini-20261025.124.zip` SHA-256 `910c32425d8b1862cc8290a18520c99f6b710f3ffe8a172bb00b559c36588ccd`。
- 最新工程已校验并同步到 Windows 独立目录 `C:\PayPal\codex\english-pointread-miniprogram`，更新前备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.124-20261025092321`。
- Windows `miniprogram-ci` 编译通过，真实微信请求明确含 `appid=wxe4d3fc54862089bc&version=1.0.19`，但微信返回 **`41001 access_token missing`**。因此开发版未上传成功、未提审、无审核回执。不要把 Windows 源码同步当作微信审核通过。
- 用户此前提供的新版上传密钥路径 `/Users/weibin/Downloads/private.wxe4d3fc54862089bc (2).key` 曾在安全传输环节被阻止，未成功替换 Windows 上保存的英语上传密钥。密钥不应出现在 git、聊天或公开日志。后续需在用户授权路径下安全部署密钥并确认代码上传权限后再重试。
