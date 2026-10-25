# 英说点读 1.0.29 · 修复移动端偶发无声（2026-10-25）

## 问题与修复
- 排查发现旧播放器仅在微信中检测 Web Audio `AudioContext` 暂停状态；其他移动浏览器进入后台/锁屏返回后即使上下文未恢复，也会启动 buffer source，导致界面似乎在播放却无声音。
- 现在所有浏览器统一处理非 `running` 状态：尝试 `resume()`，最多等待 900ms，仍未成功则用原生 `audio` 元素播放，确保不会启动无声 Web Audio buffer。
- 原音频 `fetch` 或解码无响应会无限等待；现在 6.5 秒超时并在支持时中止网络请求，释放等待队列并改用原生媒体元素。
- 原生媒体播放路径完善了超时、`onwaiting`、`onstalled`、`onplaying` 与第一次播放失败的重试，使用播放 token 过滤过期回调；两次失败将停止整组错误队列，并显示“音频播放失败，请点击卡片重试，并检查网络和媒体音量”。
- 停止播放、连续点击空白、切换卡片时清除旧等待器和媒体事件，避免旧请求干扰下一次点击。高频词卡、情景拓展、自然拼读、高频句型、收藏、扫把、整组循环保持原功能与时间间隔。

## 测试
- `scripts/check_audio_recovery.py` 浏览器移动视口测试通过：未完成的上下文 resume Promise 能在 900ms 触发回退；恢复成功只启动一次解码音频；悬挂 fetch 在 6.5 秒超时并从 `fetching` 队列清除；媒体播放连续拒绝两次时停止队列并显示用户可理解的提示。
- `scripts/check_blank_tap_toggle.py`，`scripts/check_broom_and_pattern_controls.py`，`scripts/check_all_word_scenes.py`，`scripts/check_home_launch.py`，`scripts/check_dialogue_playback_order.cjs`，`scripts/check_inline_js.py`，`git diff --check` 回归通过。
- 浏览器遍历高频词、自然拼读与高频句型实际引用的 **4,552 个独立音频路径**，本地缺失 **0 个**。不能以此断言用户具体手机或公网网络没有任何故障。
- 安卓 Gradle `:android-app:assembleRelease :android-app:lintRelease` 成功，原签名证书沿用，包名 `com.liangziheikeji.englishpointread`，`versionCode=30`，`versionName=1.0.29`。

## 已核实发布
- Windows 先备份旧 H5/OTA `C:\PayPal\codex\english-pointread-release-backups\before-1.0.29-20261025144928` 后发布，返回 `WINDOWS_RELEASE_DONE=1.0.29` 和 `WINDOWS_OTA=30/1.0.29`。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261025-audio-recovery-129`，公网 HTML SHA-256 `cd7d9c98aabf799c2035418a1396fe59d92bb8e5eb36de94cd3cbbb66202fe59` 与本地一致。
- 安卓 APK `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.29.apk`，公网 SHA-256 `a391f69190a0fdb912bbd2407c91fd350e8f2401b59c0ab0e29a265901ffed6e` 与正式签名包一致；OTA JSON 提供相同 SHA。
- 微信独立英语小程序 AppID `wxe4d3fc54862089bc`，从 Windows 上传开发版 **1.0.22** 成功，回执 `CI_PROGRESS=upload:done` 和 `FINAL_ENGLISH_UPLOAD_DONE=1.0.22`。Windows 独立工程 `C:\PayPal\codex\english-pointread-miniprogram` 已同步，备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.129-20261025145023`。
- **微信开发版上传成功不代表提审或审核通过**。未操作银享惠支付/音响项目。
