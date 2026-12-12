# 第 01 幅记忆宫殿对话试用

日期为 2026-12-12（北京时间）。正式三端基线为英说点读 1.0.50。

- 独立试用入口打开第 01 幅「代词 · 疑问词」，14 张原词卡增加小对话入口。普通图页和全屏都适用。
- 两段对话用同一磨砂框展示。英文突出，中文降低透明度。对话框交错放在对应物品的上方和下方，同时只展开一张。
- 单个 ▶ 在图上播放四句，原词卡和红点继续播放单词。对话沿用高频词的已录音内容，包括原小对话和同主题的情景拓展。
- 实装源文件为 `index.html`，页面仅在 `palace-dialogue-preview.html` 路径启用试用。Windows 发布也只增加该文件。其他图、正式网页入口、安卓 OTA 和微信版本沿用 1.0.50 发布记录。
## 验证与发布

- `check_palace_dialogue_preview.py` 在本地和公网独立试用入口通过。公网实测 `we` 的四个 MP3/AAC 音频均返回 200 并播完。专项覆盖图 01 的 14 个入口、上下摆放、磨砂层、展开收起、普通和全屏、四句原地播放及图 02 和主入口隔离。
- 常规宫殿交互 `check_palace_module.py`、高频词情景对话 `check_all_word_scenes.py`、内联 JS 语法和安卓本地 `assembleRelease` 均通过。安卓构建仅作回归。
- 已推送源码 `db9975514ccd00dcce37dfd622d923c0c5b82d18` 至 `cursor/memory-palace-tab-8f26`，暂存差异 Gitleaks 扫描通过。
- 正式试用地址为 [第 01 幅对话试用](https://www.liangziheikeji.com/english-pointread/palace-dialogue-preview.html)。Windows 本机及公网均返回 200。公网文件等于源码，SHA-256 为 `1bccbb1852e15658cd7a062b006cbde869c5fea27545f98da9b3b34c54922930`。发布前后 IIS 正常，抽查两条试用请求，5xx 为 0。页面为静态 HTML，无数据库变更及依赖。正式网页、安卓 OTA 与微信开发版沿用既有发布版本，微信提审和发布状态见 1.0.50 交接。

回滚试用时，从 IIS 站点移走独立试用文件。主入口和安卓 OTA 的基线快照保留在 `C:/PayPal/codex/english-pointread-release-backups/before-palace-dialogue-preview-20261212`。
