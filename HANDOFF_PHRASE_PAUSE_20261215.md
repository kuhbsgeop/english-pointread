# 高频短语精简与暂停交接

2026-12-15 北京时间。仓库 `kuhbsgeop/english-pointread`，分支 `cursor/memory-palace-tab-8f26`。从远端 `82ebc5ab` 新建干净工作树，保留原工作区未提交内容。网页源码 `ee14ed8381f9e3d3a18929d1dfc0f26f85a82305` 已提交、推送并核对 GitHub。交接单独提交，不改变产物。

## 已完成

- 首页和底栏改为「高频短语」，不再展示旧五组句型目录，用户旧收藏仍可打开。按批注移除卡片顶部场景、隐藏中文按钮、跟读按钮、底部提示和邻卡虚线。四张卡仍可翻页，保留淡色中文与目标短语加粗。
- 保留 15 个原始音频片段，句子单读和整卡中的对话均为 0.8 倍速，短语原速。使用浏览器原生播放时钟，点击空白开始、暂停、原位继续。等待时暂停保留剩余时间。点单句替换当前跟读，翻页或换栏目停止。保留短语两遍、整段两遍、短语一遍，默认间隔 2 秒。
- 02:55:59 网页已部署。入口 https://www.liangziheikeji.com/english-pointread/?v=phrase-pause-20261215#phrases 。独立旧版试阅页未修改。安卓 OTA 保持 1.0.59（60），本批未打包及发布。iOS 原生端未修改。微信源码未改，本批未上传、未提审，无审核通过或小程序发布。真机体验待确认。

## 验证

- 本地 JS、Python 语法、Git 差异、Gitleaks 暂存与提交扫描、干净构建通过。更新原目录相关断言，验证旧收藏仍能打开。首页、句型收藏、空白点击、对话间隔和浏览记录专项回归通过。Chrome 自动化隔离外部 Google Fonts。
- 本地与公网执行 `python3 scripts/check_phrase_cards.py <站点地址>`。覆盖 320、375、390、1280 像素宽度，15 个点读位置、两种实际播放速度、单句打断、暂停续播、间隔暂停与完整五遍。公网 1.5 秒档在等待约 0.4 秒后暂停，恢复后剩 1022 毫秒。第四张另测卡外空白在对话中途暂停与继续，实测速率 0.8。
- 部署前后 Windows IIS、进程、本机及公网首页、旧宫殿试用页、录音、OTA 清单核对通过，36 个公网地址 SHA-256 均符合预期。IIS 日志截至 02:56:54 共 186 条站点请求，含短语录音 48 条，5xx 为 0。静态网页无数据库操作或迁移。

## 产物和回滚

- 版本 `phrase-pause-20261215`。Windows 发布清单 `C:/PayPal/codex/english-pointread-staging/phrase-pause-20261215/release.json`。web.zip SHA-256 为 `92c4990c11009b0e149b6ff617635cc0ca28344f1c489733e716d2032edc3493`，index.html SHA-256 为 `32c321783996fab31cb688bb27cd69cde5ca77ef030f054595b02734e4c26bb4`。
- 备份位于 `C:/PayPal/codex/english-pointread-release-backups/before-phrase-pause-20261215`。确认无后续发布后，将备份 index.html 原子恢复到站点首页，核实原哈希 `891530ea708ea9d3f85b8c09b32ae78f58f8beef66c2bd07f211928c4a71429b`，复测首页、句型目录及原录音。无需恢复音频。
