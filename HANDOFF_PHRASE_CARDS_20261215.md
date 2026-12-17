# 高频句型页短语对话卡交接

2026-12-15 北京时间。仓库 `kuhbsgeop/english-pointread`，目标分支 `cursor/memory-palace-tab-8f26`。从最新远端 `55f5cc021157f138eabe15069b73034fc352b4e6` 建立干净工作树，原工作区的未提交改动保留。源码 `6477b704a5a104e1c904670de03b17c4ac2ceb8c` 已推送，已核对远端提交。本交接另行提交，不改变部署产物。

## 本地完成与范围

- 正式网页底部「高频句型」及首页同名入口共用一张可翻页的短语卡，位于原五组目录上方。直达 https://www.liangziheikeji.com/english-pointread/?v=phrase-cards-20261215#phrases 。普通网址仍从首页打开。上一版独立试阅页保留，未替换。
- 先试用四张卡，set up 与 plug in、make a full recovery 与 take it easy 各一组。主短语加粗，邻卡表达用虚线标出；中文可隐藏。没有侧栏或复习词列表。只配这四张卡的 15 个音频片段。点短语或某一句单读，点卡内空白处从头读短语两遍、完整对话两遍、短语一遍。可选 1.5、2、3、4 秒，默认 2 秒。切卡、切页中止原播放。
- 这四张为试用样卡。未批量扩充，后续内容待用户确认。

## 测试与部署

- JS 与 Python 语法、Git 差异、Gitleaks 暂存及源码提交扫描通过。修正原句型测试匹配音频网址时未剔除缓存参数的问题，保持原文件路径断言。首页、原 50 个句型与 150 个替换句、收藏、循环、空白点击及对话间隔专项回归通过。Chrome 自动化测试隔离外部 Google Fonts，真机体验待确认。
- 本机和公网运行 `python3 scripts/check_phrase_cards.py 'https://www.liangziheikeji.com/english-pointread/?v=phrase-cards-20261215#phrases'` 对应的用例，本地以本地静态服务替换网址。覆盖 320、375、390、1280 宽度、15 个点读位置、B 的第二句打断整卡、整卡实播、四档设置及旧句型入口。公网 1.5 秒档四次遍间停顿均为 1502 毫秒。播放探针按实际解码音频核对，排除设备解锁用的单采样静音。
- 部署前后检查 IIS、进程、首页、原宫殿试用页、旧录音、句型、原独立短语页及 OTA 清单。02:41:50 网页已部署，先放音频再原子切换首页。Windows 本机 16 个新文件通过哈希校验，公网首次抓取首页有一次传输不完整，独立重试后 36 条新旧网址全部通过 SHA-256 校验。IIS 日志截至 02:42:52 共 207 条站点请求，其中 51 条为新录音请求，5xx 为 0。静态页面，无数据库读写或迁移。
- 仅发布网页。安卓 OTA 保持 1.0.59（60），本批未发包。iOS 原生端未修改。微信小程序源码未改，无新开发版上传、提审、审核通过或小程序发布。

## 产物与回滚

- 网页版本 `phrase-cards-20261215`，从干净源码构建的 web.zip SHA-256 为 `837676479b4ad0ec367d43ba6d5d2a66a01d64f90d9b8866026c168c2e927aa5`。首页 SHA-256 为 `891530ea708ea9d3f85b8c09b32ae78f58f8beef66c2bd07f211928c4a71429b`。Windows 清单为 `C:/PayPal/codex/english-pointread-staging/phrase-cards-20261215/release.json`。
- 备份为 `C:/PayPal/codex/english-pointread-release-backups/before-phrase-cards-20261215`。回滚先确认无后续发布，再用备份 index.html 原子替换网页入口，并核对旧首页 SHA-256 `a46b486e13e7841b24f3fa0fb7ff7f83d07d141b281c5c1ba8130cc505776c74`，检查公网首页、五组句型目录、旧音频和 OTA。缓存过渡期保留新增的 assets/audio/phrase_cards 目录。
