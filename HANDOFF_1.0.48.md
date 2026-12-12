# 英说点读 1.0.48 交接

日期为 2026-12-12（北京时间）。基线为 PR #23 的 1.0.47 源码，生产升级前版本为 1.0.46。

## 功能与验证

- 从底部「记忆宫殿」的主题目录进入，先看到适配窗口的主题图片。点击图片空白处进入全屏。图上词卡、定位点和词表直接播放单词。
- 两种视图都可以左右滑动切换主题内图片、双指缩放，并从图片上滑打开同一个完整主题词表。退出全屏后保留当前图。
- 图卡、音频点读和全屏复用高频词的宫殿组件。主题 01–34 直接读取高频词已有图卡数据。其余已确认的主题图沿用已有图片及坐标，进入同一组件。
- 通过 `check_palace_module.py`、`check_palace_viewer.py`、`check_memory_palace.py`、`check_topic_collection.py`、内联 JS 语法和微信入口语法检查。安卓 `assembleRelease`、`lintRelease`、签名和轻量 APK 检查通过。
- 两个历史脚本的选择器落后于 1.0.47 基线。`check_bottom_home_nav.py` 仍只接受三项底部导航，`check_pager_modes.py` 仍寻找基线已有调整的 `#entry-words`。这两项未通过。专项测试覆盖新版记忆宫殿入口，高频词旧宫殿和主题目录由独立回归覆盖。
- 安卓和微信的 WebView 手势用 Chromium 触控和桥接模拟验收，真机实测待确认。

## 三端发布

部署源码为 `0187be09b717bfe1dde7e661aa29d36a2870d22d`，已推送至 `cursor/memory-palace-tab-8f26`（PR #23）。已对暂存差异执行 Gitleaks 扫描，结果为零泄露。

| 端 | 已验证的状态 |
| --- | --- |
| 网页 | 已部署。缓存版本为 `20261212-palace-shared-148`。Windows 本机和公网均返回 200，公网文件等于提交中的页面，专项交互复测通过。 |
| 安卓 | 1.0.48（versionCode 49）正式包已发布到 OTA。公网整包与签名产物逐字节一致，Windows 本机和公网更新清单均返回 1.0.48 / 49 和同一 SHA-256。 |
| 微信 | 1.0.40 开发版已于 2026-12-12 约 19:07（北京时间）从 Windows 生产机上传，CI 返回成功。AppID 为 `wxe4d3fc54862089bc`，两个 WebView 入口均指向同一新版网页。当前环境访问微信公众平台时连接被关闭，开发版尚未提审，未取得审核单号或提审时间。审核通过及小程序发布待确认。 |

发布前后 Windows IIS 服务运行。站点本机和公网核对宫殿图、图册数据及既有音频，公网专项验证覆盖全屏和普通图页。发布后抽查 IIS 近 12 分钟的点读站点记录，199 条请求中 5xx 为 0。本次目标页面和 OTA 清单均为静态文件，无数据库变更或数据库依赖。

| 产物 | SHA-256 |
| --- | --- |
| `index.html` | `e53f9e2fcd9ee4b4abe57ef4b11d41626e1dee628f1c429c10e476ad59e3ad79` |
| `EnglishCommunicationIELTS-1.0.48.apk` | `02d3c08d26b7e3a032cbc0895e0de58cd1d8cf3f1ec48ed46f7080fb7002ff3d` |
| 微信工程 ZIP | `21da486b1bad5a570841ec7012686fb8aa9c1da413f0d44dd71b9e93ac34b0cc` |

安卓正式证书 SHA-256 为 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。发布包位于原工作区的 `发布包/1.0.48/`。

## 回滚

Windows 发布前备份目录为 `C:/PayPal/codex/english-pointread-release-backups/before-1.0.48-20261212`，其中有生产网页、安卓 OTA 清单和产物清单。回滚时先恢复原 `app/latest.json` 停止推送，再恢复原 `index.html`，核对公网网页和原 1.0.46 APK 的 SHA-256。已经安装 1.0.48 的安卓设备只能通过更高 versionCode 的正式签名修复包执行 OTA。微信正式项目备份为 `C:/PayPal/codex/english-pointread-release-backups/mini-before-1.0.40-20261212`。涉及微信平台版本时，在公众平台按实际的审核和发布状态处理。
