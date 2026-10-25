# 英说点读 1.0.26 — 所有主题词卡均显示情景拓展对话（2026-10-25）

## 问题原因和修复
- 1.0.25 源码故意限制情景拓展仅在 index=0 和 index%5=0 的词卡尝试展示，且若周围重复判定不通过则直接略过，因此大量卡片没有情景拓展。
- 1.0.26 从该预加载且稀疏生成逻辑切换到 `ensureWordScene(card)` 按需创建。每次打开高频词主题时，给该主题的所有卡片插入一段来自**同主题另一词卡**的真实已有 A/B 录音对话。
- 按同一主题约半组间距选择候选，要求与当前卡距离至少 **6** 张，源音频 ID 不等于当前自己的小对话，优先规避之前 6 张卡片刚用过的场景和全主题已有分配；重复英文主题词有同名共享录音时自动改选另一候选。
- 对于 57 个主题总计 1,267 张词卡，**全部场景生成成功，0 漏项**。同主题候选一张卡只插入一次，避免重复渲染；主题首次打开时按需生成、首页不额外预加载上千条场景。
- 词卡原本的单词、例句、自己的小对话保留，新增「情景拓展 · 同主题新场景」，语音顺序为 **单词 → 例句 → 拓展 A/B → 原小对话 A/B**。先拓展后原小对话，双对话边界停顿 **2 秒**。
- 修复“整卡读/循环×2”按钮曾只播放旧内容、漏掉新增拓展，现与点击整卡空白一样播放完整 6+ 段音频并支持双遍循环；整个主题连续播放同样包含拓展且采用相同停顿规则。
- 首张词卡的整组循环按钮与「整卡读」按钮曾存在局部点击覆盖；移动普通控制区避免重叠。其他原有学习历史、收藏、隔卡回忆、高频句型与安卓语音缓存保持兼容。
- 无需生成额外音频，使用已经在服务器上的录音，不改变银享惠/音响业务。

## 测试
- `scripts/check_all_word_scenes.py` 实际 Chrome 移动端测试通过：57 主题、1267 词卡 100% 拓展覆盖、同主题来源、音频原 ID 不同于本卡、与源卡至少隔 6 张、相邻 6 张拓展不重复、按需加载，词卡点击空白、整卡读、循环×2 和整个主题连读均实际进入完整录音队列，语音段间隔 2 秒。
- `scripts/check_integrated_recall.py` 通过 107 个隔卡回忆位置、收藏迁移；`scripts/check_sentence_patterns.py` 验证 50×3 高频句型及整组循环；`scripts/check_home_launch.py` 检验首页启动；`scripts/check_dialogue_playback_order.cjs` 2/2 通过。JavaScript 语法、`git diff --check` 通过。
- Android `:android-app:assembleRelease :android-app:lintRelease` 正式编译通过，版本 `versionCode=27`、`versionName=1.0.26`；原包名 `com.liangziheikeji.englishpointread`；原签名证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
- 安卓 APK SHA-256 `e49a112aa96e2ce185ba5a761f066e7d435dad4f85eb1c31336b250963bf5296`。
- HTML SHA-256 `92cd930965b9498f37e9439af4869524e8d584013fe6b1029f87668a0a73ced1`。

## Windows 部署及公网
- 在 `47.106.237.107` 上先逐一验证 staging SHA、备份旧 H5 与 OTA 后正式切换 1.0.26。备份路径 `C:\PayPal\codex\english-pointread-release-backups\before-1.0.26-20261025101127`。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261025-all-scenes-126`，公网 SHA 和本地一致。
- APK `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.26.apk`，公网 SHA 一致；OTA `/english-pointread/app/latest.json` 返回 `27 / 1.0.26` 和 APK SHA。
- 已有主题录音 `/english-pointread/assets/audio/topic_learning/tpl_00_0_q.m4a` HTTP 200。

## 微信小程序
- 独立英说点读 AppID **`wxe4d3fc54862089bc`**，绝非银享惠。待上传微信开发版标识 `1.0.19`，描述 `YingShuoDianDuAllScenes126`。
- ZIP `english-mini-20261025.126.zip` SHA `cac17b237b8eb73a0602727b0672c842fe36b66418bb05e4da0163a371e55d01`。Windows 独立源码 `C:\PayPal\codex\english-pointread-miniprogram` 已同步，备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.126-20261025101449`。
- Windows CI 编译、资源打包通过，上传请求目标 AppID 正确，但返回 **`41001 access_token missing`**，未成功上传微信开发版，**没有任何提审回执**。英语小程序新上传密钥仍需安全同步到 Windows 或通过已登录微信开发者工具上传。不要将私钥内容公开或加入仓库。
