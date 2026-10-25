# 英说点读 1.0.22 · 高频句型目录与全屏翻页 · 2026-10-25

## 学习体验
- 进入「高频句型」先显示简洁的 5 类主题目录：礼貌请求、日常问题、想法和安排、雅思口语 Part 1、雅思口语 Part 2/3；不自动展开卡片、说明、进度。
- 主动点击主题后调用已有全屏左右翻页组件，每个主题 10 张卡，每卡 1 个句型 + 3 个录制的日常/雅思常用替换例句，替换成分高亮，单句点击播放。
- 每张句型卡右上角独立收藏星标（沿用原收藏页和 localStorage），以及「整个主题循环读」图标（沿用原翻页控制），循环包含全部 10 张、共 30 条录音。
- 单卡 3 句按 2 秒间隔朗读；整组 30 句或整个主题循环，每个句子和卡片边界均间隔约 2 秒（加上音频自身播放时长）。
- 删除旧句型界面的「今天练过了」按钮、显式复习次数统计及顶部冗余说明。学习记录仍以 1/3/7/14/30 天的到期时间逐级间隔保存，不因同一天反复播放快速升级；到期句型会在用户主动进入主题后优先出现。冷启动仍进入首页。
- 复用 1.0.21 已发布的 50 个原创核心句型、150 个高频/雅思替换读法和 154 段已验证音频；已校验 150 个替换短语中不存在相距少于 6 张句型卡的完全相同替换项。保留原词卡去重修复。
- 本次不修改银享惠／播报音响小程序，也不修改英语小程序 AppID。

## 自动验证与 Android
- `scripts/check_inline_js.py` JavaScript 语法通过。
- `scripts/check_sentence_patterns.py` Chrome 手机视口通过：目录起始页、5 个主题、10 张横向翻页、3 个替换读法/卡、点击真实音频请求、收藏持久化、全组循环录音 30 条、2 秒间隔、连续听读进度记录、学习到期复现、重新打开仍首页、相邻重复检测。
- `scripts/check_home_launch.py` 与 `scripts/check_dialogue_playback_order.cjs` 通过；`git diff --check` 通过。
- Android `:android-app:assembleRelease :android-app:lintRelease` 通过；versionCode=23、versionName=1.0.22，包名 `com.liangziheikeji.englishpointread`，原证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
- 正式 APK SHA-256 `6157ddefde44e4b22ec28d1638dde07feee68f8fe2a7369e9afe19c6692d4a85`；内含新 HTML 与原 `sentence_patterns.js`，已由 Android aapt/apksigner/zip 核实。

## Windows H5/OTA 发布
- 备份旧版 H5 和 OTA：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.22-20261025082929`。
- 新 APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.22.apk`，公网 SHA 等于上面的 APK SHA。
- H5：`https://www.liangziheikeji.com/english-pointread/?v=20261025-pattern-directory-122`，SHA-256 `5dd8bd262d1e892093cd0014df16b7756cab11777f2d7d4b462fe7b5f147aec3`，公网和工作目录一致。
- `/english-pointread/app/latest.json` 已发布 versionCode=23/versionName=1.0.22，带完整 SHA-256。音频 `/english-pointread/assets/audio/sentence_patterns/sp49_2.m4a` 返回 HTTP 200，其他音频沿用先前完整上线资源。

## 微信小程序：构建及上传状态
- 独立英语小程序 AppID `wxe4d3fc54862089bc`。待上传的微信开发版本名按后台现有 1.0.18 顺延为 `1.0.19`，对应源码 ZIP `english-mini-20261025.122.zip`，SHA-256 `87c557f9c3444707633dbfd3866a7b01d5ae308f1b0c8c46b620916a194d4311`。
- 最新源码已经校验并同步到 Windows 原有独立工程：`C:\PayPal\codex\english-pointread-miniprogram`。更新前的微信工程备份：`C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.122-20261025083320`。
- 服务器出口 IP 为 `47.106.237.107`；微信 CI 编译成功，上传请求含 `appid=wxe4d3fc54862089bc&version=1.0.19`，但返回 `41001 access_token missing`，没有成功上传回执，因此**开发版未成功上传、未提交审核、无审核单**。
- 不要混淆另一个银享惠小程序 `wxc6fec25281bbebcf`。仅借用通用 node_modules 依赖并未改变上传目标 AppID、源码路径或密钥文件路径。
- 需要英语小程序管理员确认代码上传密钥有效性、账号权限及开发版审核流程；若要继续使用 Windows 自动上传，建议重新生成并安全部署英语小程序专属代码上传密钥。不要把私钥发送到聊天。
- 诊断时曾测试用于透传微信 HTTPS 的 SSH 隧道，但 Windows 临时代理服务退出，未通过备用通道上传。未开放公网代理端口。当前生产 H5/Android 服务正常，没有重启支付/音响业务。
