# 高频短语网页预览交接

2026-12-15 北京时间。权威仓库为 `kuhbsgeop/english-pointread`，目标分支为 `cursor/memory-palace-tab-8f26`。原项目工作区保留不动。从远端 `a5d19de6` 新建干净工作树，网页源码提交 `7635f5f3e8e237755ca3f81af2eddfaad4e351e1` 已推送并核对。此交接另行提交，不改变产物。

## 范围与状态

- 本地已完成。100 条交叉练习中有 62 条语句、38 段双人对话。每 10 条覆盖十类，指定复习词 186 个，不重复，覆盖 74 个旧主题。按每 25 条一组，英文平均词数依次为 9.48、13.64、15.84、18.32。逐条内容仍待用户审阅。
- 按用户缩小录音范围的要求，仅第 1、34、99 条保留新合成语音，共 7 个 MP3 片段。其余临时语音已清理。其他 97 条仅作文字预览，全部复习词按需使用旧音频。播放顺序为短语两遍、整段两遍、短语一遍。间隔 1.5、2、3、4 秒，默认 2 秒，段内换人留 320 毫秒。中文可隐藏。
- 网页独立预览已于 02:17:48 部署至 https://www.liangziheikeji.com/english-pointread/phrases/index.html 。正式首页与原试用页保持原版。无数据库访问及结构变更。安卓 OTA 仍为 1.0.59（60），本批未打包、未发布。微信源码未修改，本批未上传、未提审，无审核通过或发布。iOS 原生端未改动，真机体验待确认。

## 构建与验证

- 干净工作树执行 `node scripts/build_phrases.cjs /tmp/new-site/phrases`，输出目录须未创建，预览站点根目录需已有原站 assets。执行 `python3 scripts/check_phrases.py https://www.liangziheikeji.com/english-pointread/phrases/index.html` 可重跑浏览器检查。构建校验分类、句子与复习词去重、主题、录音与短语匹配。JS、Python 语法、Git 差异、Gitleaks 暂存及源码提交扫描、独立构建和首页回归通过。
- Chrome 本地实播四档通过，响应式检查包含 320、390 与 1280 像素。公网三条均实播通过，核对五遍顺序、段内换人、翻页中止与旧词点读。部署前后 Windows IIS 与进程正常，正式及试用首页、旧录音、宫殿目录、句型、OTA 清单未变。本机 IIS 与公网 11 个预览文件哈希均与产物一致。首轮落盘 IIS 日志截至 02:18:39，共 68 条站点请求，其中 49 条预览请求，5xx 为 0。
- 旧 `check_vocab60.py` 原样运行未通过，固定的宫殿文件哈希落后于发布基线。临时按发布基线复核后又遇到旧用例未考虑音频缓存参数。未改该脚本。另按现行页面比对 74 组 1675 个词、186 个复习词及音频路径，核实这 186 份生产录音存在，抽查第 1、60、74 主题进入与词卡数量通过。生产旧音频与 Git 中部分历史文件字节不同，抽检以部署前生产哈希为准，未覆盖任何旧录音。

## 发布与回滚

- 版本 `phrases-preview-20261215`。Windows 清单位于 `C:/PayPal/codex/english-pointread-staging/phrases-preview-20261215/release.json`，同目录 web.zip 的 SHA-256 为 `e236fff2c5db01d9d41a396d8c9e39bb87cbabf5429ff90ee147a13d6b92ddf6`。预览入口 SHA-256 为 `4daff6218fdd58d49a6e2446a848e4c51f33214997c87ababaac62d27aa4a8f9`。
- 备份路径为 `C:/PayPal/codex/english-pointread-release-backups/before-phrases-preview-20261215`，含原首页、原试用页、旧 OTA 清单和新增目录原先不存在的记录。回滚时先核对清单、排除后续发布，再将本次新增的 `english-pointread/phrases` 整目录移出站点，复核原首页、试用页和 OTA 哈希。无需替换原有文件。
