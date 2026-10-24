# 英说点读 1.0.21 / 高频句型与间隔复习（2026-10-25）

## 新增内容
- 参考用户提供的「50 个万能句型」视频的短句+替换+反复听读教学形式，**独立编写** 50 个英文句型模板，分类：礼貌请求、日常问题、想法与安排、雅思 Part 1、雅思 Part 2/3；每句 3 个实际语境，共 150 个可点击的中英句子。
- H5/Android/微信小程序 WebView：首页独立入口及第四个底部导航「高频句型」，五类切换、高亮替换语义、单句点读、本组原句连播、本组所有变体连播、停止。
- 新增 154 个 Mac 本地合成英文 AAC 音频（150 句 + 四句去重复的词卡对话），存于 `assets/audio/sentence_patterns/*.m4a`；全部在服务器落地并能直接按句播放。Android 新增 `sentence_patterns.js` 到随 APK 打包的学习数据，音频仍按已有在线按需下载与本机缓存机制获取，避免 APK 变大。
- 句型练习通过 localStorage 保存进度，后续复习间隔逐步延长（1/3/7/14/30 天），**首页冷启动仍默认首页**，不会强制跳上次课程。
- 主题词卡四种相邻对话由 friend 更改为 colleague / doctor / manager / shop owner，同时使用新的音频 ID 确保字幕与发声一致；保留 friend 主题本身的相关教学。
- 情景拓展/复习仅在每组第 1 张以及后续每隔 5 张卡片有合适不同录音时插入，挑选时避开周围重复内容与已选相同小对话；原有单词/例句/情景拓展/小对话朗读顺序保持不变。

## 测试与签名
- `check_sentence_patterns.py` 在 375px Chrome 移动视口验证：50×3 数据、五组菜单、新页面进入/切换、单句音频请求、间隔复习保存并跨重启、首屏回首页、抽样词卡录音替换正确、复习密度；通过。
- `check_home_launch.py` 通过；`check_dialogue_playback_order.cjs` 两项通过；`check_inline_js.py` 与 `git diff --check` 通过。
- `:android-app:assembleRelease :android-app:lintRelease` 成功，Android `versionCode 22 / versionName 1.0.21`，包名不变、正式签名证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`；APK SHA-256 `371bd1557ebcba51d736466e8f029e3e74788df5ad358753b5d05e062df7edb8`。
- Windows `C:\PayPal\codex\english-pointread-staging\1.0.21` 已验证六项发布文件哈希、解压并复制全部 154 音频；旧版 HTML / OTA 配置备份 `C:\PayPal\codex\english-pointread-release-backups\before-1.0.21-20261025075242`。先复制音频/JS/APK，后切换 HTML 和 OTA。
- 官网 H5 SHA-256 `f2cf0a367001d38c0b3afe59dd2882202dea824239eff76db869193a41e8d690` 与构建一致；JS SHA-256 `c74485071b04ee2489109f7a50117bb824c973ef5c60eae949c6817e9568597b` 一致；四个抽样音频字节哈希一致；官网 OTA 已改为 `22 / 1.0.21`，APK SHA 相符。

## 小程序上传状态（不能误报）
- 源码 AppID **wxe4d3fc54862089bc**，候选代码版本 **20261025.121**，ZIP SHA-256 `790bb8b829d683891d0c60c895f006c592eab5fa2380df556caef39dbeb1565a`，Windows 正式独立工程为 `C:\PayPal\codex\english-pointread-miniprogram`，该工程已同步并备份旧版。
- 直接从 Windows 发起 miniprogram-ci 上传：打包成功、上传发起，但微信返回 `41001 access_token missing`，**尚未成功上传开发版，也尚未提交审核**。必须由管理员检查独立 AppID 的上传密钥、机器人上传权限与微信公众平台代码上传配置，得到微信成功回执后才能提审。
- Windows 服务器上通过 `https://ifconfig.me/ip` 实测**公网出口为 47.106.237.107**，无 WinHTTP 代理；**45.248.109.28 是从 Mac 通过网络或代理上传时微信 `invalid ip` 回执给出的 Mac 出口 IP，不是 Windows 的 IP**。Windows 的本轮障碍属于微信上传认证，而不是 `invalid ip`。
- 本次没有重启或改动银享惠支付项目，未改动小程序正式线上版或微信公众平台官方名称/头像资料。
