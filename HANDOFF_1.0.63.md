# 英说点读 1.0.63 三端交接

2026-12-17，北京时间。基于发布分支 `cursor/memory-palace-tab-8f26` 的 `b1fdb9de` 独立工作树，未覆盖原工作区的未提交修改。

## 本版变更
- 记忆宫殿与高频词中的宫殿使用同一套全屏、缩放、翻页和对话控制。
- 「对话」锁位于左上角工具栏；锁定收拢对话、停止拖动，解锁展开并可移动/调整对话框。词卡拖动时红点与其同步，位置保存在设备本地。
- 全屏工具栏默认折叠，仅保留菜单入口；去除全屏前后翻页按钮，以滑动切换图片。标题沿用目录带编号主题名称，移除图片编号/页次。
- 手机全屏尽可能占满 WebView 可用区域，保留完整图片；微信容器的原生导航/系统安全区由微信决定。

## 验证与发布结果

| 端 | 状态 |
| --- | --- |
| H5 | 正式首页及试用页均已发布；由 Windows 本机 HTTP 和公网下载验证 HTML SHA-256 一致。 |
| Android | 1.0.63，versionCode 64；JDK 17、Gradle 8.9 的正式签名 assembleRelease 与 lintRelease 通过。APK 内置 HTML 与源码一致，含全部 92 幅底图，签名与上一版一致；正式公网完整下载哈希通过后已原子切换 OTA，并确认公网清单为 1.0.63。 |
| 微信小程序 | 1.0.55 开发版已成功上传，回执 `FINAL_ENGLISH_UPLOAD_DONE=1.0.55`。两个入口缓存标识 `palace-controls-163-20261217`。公众平台 Chrome 仍返回 ERR_CONNECTION_CLOSED，未提交审核、未正式发布。已有正式小程序 WebView 使用的 H5 已更新。 |

新回归 `scripts/check_palace_shared_controls.py` 通过：目录带编号标题、对话锁状态、词卡/红点同步拖动、全屏默认收缩、隐藏翻页按钮、宫殿模块及高频词全屏滑动、390×844 触屏模拟横向展示切换。Android/微信真机全屏尺寸及实际安装升级尚待确认；未修改图片/录音内容和数据库。小程序工程非打包 README 与仓库不同，保持原文件不动；其它现有工程文件和两个入口的旧、新哈希均已核对。

## 产物与回滚

本地工作树构建目录 `build/release-163/`（Git 忽略），正式服务器暂存 `C:/PayPal/codex/english-pointread-staging/1.0.63/`，含发布包、清单和发布脚本。

| 产物 | SHA-256 |
| --- | --- |
| H5 HTML | `17235da6b7ea33fb77f04a993df020fae68c545a57fe23f2c1f05d1430dc7fe7` |
| APK | `20a9842a85e7287ea5d99d3ee20f053935fea3d34bc9da75944669182610de16` |
| OTA 清单 | `ad0ef746b67dd68f2051134f43dbe25fca738d32d9df7aa2ef77deaa6bf6a79b` |
| 微信工程 ZIP | `a0534f67560a14f4a3f92a150c14a912983d68891d0534166cfd1eeca287170b` |

备份根目录 `C:/PayPal/codex/english-pointread-release-backups/`。在无后续发布并持有生产锁的前提下，从 `before-1.0.63-20261217` 原子恢复旧 `app/latest.json`、`index.html`、`palace-dialogue-preview.html`；核对备份与公网 SHA-256。已安装 versionCode 64 的 Android 设备需要同证书、版本码更高的修复发布。微信源工程备份为 `mini-before-1.0.55-20261217`，恢复源工程不等同撤回公众平台开发版，需在公众平台单独处理。
