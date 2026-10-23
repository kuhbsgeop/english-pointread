# 自然拼读点读修复与 Android 1.0.14 交接（2026-10-23）

## 范围与基线

- 唯一项目：`kuhbsgeop/english-pointread`，权威远端 `https://github.com/kuhbsgeop/english-pointread.git`，目标 `main`。
- Runner `device-709f5c471e794cc2` 已在线确认，项目 ID `agent:device-709f5c471e794cc2:english-pointread-d1f4d9f8`。
- 接手时原会话仍在改动和发布，用户确认停止原会话后，等待其最后提交 `9168d3208370ebd46c196da95e414672e36a983f` 到远端，再从最新 `origin/main` 建立干净工作树 `release/english-phonics-1.0.14-20261023`。原工作区的未提交测试改动、构建缓存与图片全部保留。
- 原会话已发布 1.0.13/code14，因此本次递增为 **1.0.14 / versionCode 15**。保持原包名和正式 keystore。
- 本次没有修改银享惠支付项目，没有修改小程序源码或执行小程序上传/审核/发布。微信 WebView 访问同一 H5 时会取得更新页面；其平台版本状态未在本次确认。

## 功能

- 保持 1.0.13 已隐藏的安卓右上角浮动「↓ 离线音频」按钮；`AudioDownloadManager`、按需下载、私有缓存、旧整包优先读取路径保持不变。
- 自然拼读音标及音标播放按钮只调用 `c.snd`；例词调用 `c.w[2]`，整卡按钮保留音素×3→例词×3→句子→对话。
- 22 张卡使用 19 条不同录音：复用 14 条现有正确元音/双元音（包括原短 /ɪ/），从五条辅音示范中提取独立 /ʃ/、/tʃ/、/ð/、/w/、/ŋ/，去掉后续 /a/ 音节。新文件使用 `_isolated` ID，避免升级后命中旧缓存或旧音频整包。未删除旧文件，未重写旧整包 ZIP。
- 修正 th 清/浊音与 u_e 的提示文字。音源、作者、许可、处理范围、哈希详见 `PHONEME_AUDIO_CREDIT.md` 与 `assets/audio/phonics-sources.json`。
- OTA 接收器在 API33+ 显式声明接收系统 DownloadManager 广播，API24–32 保留旧调用。仍核对下载 ID、状态和 APK SHA-256 后才交给系统安装器；用户安装确认流程保留。

## 本地测试与检查

| 项目 | 结果/限制 |
| --- | --- |
| JavaScript 语法、Python 语法、git diff 空白检查 | 通过 |
| 自然拼读专项 | 320/390/768 宽度，22 张卡的按钮/字形/键盘/例词/整卡调用、19 条 MP3 实际解码与 SHA-256、历史恢复通过 |
| Android 缓存专项 | 使用实际生产 Java 类，替换 Android Context/线程与 HTTPS 边界：首次下载、断网缓存命中、对象重建、旧整包保留、新 ID 回退、404、截断重试、无效路径通过；不是实体设备测试 |
| 主题旧链路 | 320/390/768 主题合集、已浏览状态、顺序音频、独立情景对话、替换问答通过 |
| 首页/授权入口 | 320/375/390/768 导航、布局及音源授权入口通过 |
| IELTS 数据/既有回答音频 | 1267 词/1868 新音频 ID 覆盖；1227 回答音频及 17 个解码信号样本通过 |
| Android 生产构建/静态检查 | `assembleRelease` 与 `lintRelease` 通过；保留 3 条既有非阻塞警告（JS、备份规则、旧隐藏按钮文字） |
| 正式包 | 轻量包检查、内嵌 HTML/JS 字节一致、v2 签名通过；包名 `com.liangziheikeji.englishpointread`，minSdk24/target34，code15 |
| 敏感信息扫描 | 仓库没有专用扫描命令，已对 66 个源码/文档文本文件执行已知密钥、私钥、口令赋值和带凭据 URL 检查，零命中；不提交构建、依赖、密钥或临时文件 |

历史脚本 `check_directory_pager.py`、`check_clean_card_header.py`、`check_keyboard_resume.py` 对旧目录直达/隐藏词卡路径的假设已过时。在原基线 `9168d32` 同样失败，未把这些失败标成通过；核心旧链路另由当前 `check_topic_collection.py`、`check_bottom_home_nav.py` 和新音标专项覆盖。修正了当前使用脚本的本机 Chrome 回退、当前卡片授权选择和新增 MP3 的计数容忍。

## 产物与发布状态

- APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.14.apk`
- APK：215,666 字节；SHA-256 `68e8fc19e7cb89b17add461a4928edfd1a350c443cfea7403e88c39b0001e96d`。
- 原签名证书 SHA-256：`ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`，与 1.0.12/1.0.13 一致。
- H5 SHA-256：`82e8aedd77400e9fb72d1dfe0fd9dec7834c3f40a03a9fab42509f0068cc0283`。
- H5：`https://www.liangziheikeji.com/english-pointread/?v=20261023-phonics-v114`
- OTA：`https://www.liangziheikeji.com/english-pointread/app/latest.json`
- Windows 唯一发布根目录：`C:\PayPal\codex\english-pointread`。数据库：本项目是静态 H5/本地学习记录，没有数据库迁移；未操作数据库。
- 本地完成：已完成；测试通过：如上；Git 提交/推送：待执行；Windows H5/APK/OTA 部署：待执行；安卓实体设备覆盖升级、系统安装流程及实际听感：待确认。
- iOS 原生版：本次无发布。小程序开发上传、提审、审核通过、正式发布：本次均未操作，不作已发布承诺。

## 发布前只读证据与回滚

已检查 Windows IIS W3SVC、工作进程和英语虚拟目录；英语根页面本机/公网 200、原 `x_cat.mp3` 200；既有 H5 SHA `49d3109fe2858a5410d6520fa7a5e65ba7d77608e05e623b3c634d483a3fdda4`，OTA 指向 1.0.13/code14。英语近期日志 265 条只有 200/206/304，没有 5xx。

部署前将备份旧 HTML 与 OTA 清单。先部署新音频/APK并校验，再原子替换 HTML 与 latest.json；提交、时间、逐文件哈希、备份路径记录在独立发布回执。失败时恢复备份 HTML 和 latest.json，保留新旧 APK 和音频；已升级 Android 不能直接降级覆盖，需用同一证书、更高 versionCode 构建回滚版。旧整包/按需缓存不删除。
