# 英语沟通过雅思：主题词合集与单卡替换（H5/Android 已发布，微信开发版已上传）

## 开发范围
- 高频词首页为主题目录；进入主题先显示该主题**全部词汇列表**，包含重点语法与实际词汇 IPA 发音提示、顺序读与循环读按钮。
- 每个词汇列表项可打开已有的全屏翻页词卡；第一次打开自动记为“已浏览”，该词显示小点/勾选标记，目录显示已浏览数。此标记只说明浏览过，不等于“已掌握”，数据存在当前设备的 localStorage。
- 综合日常情景对话位于词汇列表下方；筛选已有且 A/B 配对完整的**原录音**对话，尽可能避开本主题单词卡中已出现的短对话。主题顺序读和循环读在完成单词及词卡短对话后，继续朗读下方独立情景对话。
- 发音提示从项目现有单词的 IPA 中提取：常见 44 个英式音素的识别、易混音、重音、弱读 /ə/ 等，只展示与当前主题有关的知识点。**没有新增假音素录音**，也没有另建独立的大型学习单元；实际读音使用现有词汇和对话的音频。
- 替换表达：相同句型的已录音替换词集中在**同一张卡**，直接点击词条切换完整的问句、回答和各自录音。左右翻页只切换其他确实不同的、有匹配 A/B 录音的句型；不再提供冗余的“上一组/下一组”和最下方操作提示。
- 词卡里的“盲听 / 再练 / 记住”控件移除，原首页复习功能和历史数据不被删除。

## 验证
- 代码库内新增 `scripts/check_inline_js.py` 以检查 HTML 内嵌 JavaScript 语法。
- 新增 `scripts/check_topic_collection.py`，使用 Playwright 校验 57 个主题的内容完整性、44 种 IPA 提示、主题进度、综合对话、顺序播放中的综合对话音频、同卡替换/问答同步和触控屏宽。
- 新增 `.github/workflows/english-topic-ui.yml` 在 PR 和 main 更新时自动运行浏览器测试；现有安卓 Debug CI 只用于编译验证，**不作为正式签名版发布**。
- 浏览器自动化与编译状态以 GitHub Actions 中最近一次同 commit 的成功结果为准；仍需真机测试 iOS/安卓与微信小程序。

## 发布状态（2026-10-22，三端同步）
- **H5 已部署并验证**：`https://www.liangziheikeji.com/english-pointread/?v=20261022-topic-110`；HTML SHA-256 `96568a991f0a859dcc7ae8bd7b2f77c0bf5db519f5da8700584406e6f4e99af4`，公网与本地完全相符。旧版备份为 `index.html.bak-topic-20261022`。
- **Android 正式签名 1.0.10/versionCode 11 已发布并开启 OTA**：APK `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.10.apk`，SHA-256 `0b4937a4c4d6b19b96a2609b34ff1c6447bcecf8fedff9c9a5901714cfbfe605`。发布证书指纹与 1.0.9 完全一致；APK 内嵌 HTML 与线上 H5 相同；公网下载完整性、HTTP 200、MIME 正确；`latest.json` 已原子更新为 versionCode 11；旧 OTA 已备份为 `latest.json.bak-1.0.9-before-1.0.10`，旧 APK 保留。
- **独立微信小程序开发版 20261022.5 上传成功**：AppID `wxe4d3fc54862089bc`，两个 WebView 入口使用 `?v=20261022-topic-110`，开发者工具 `✔ upload` 和 `✔ preview`。公网预览二维码：`https://www.liangziheikeji.com/english-pointread/app/WechatIELTS-20261022-5-preview.jpg`，图片 SHA-256 `de99fd216cf10eccd30d2e037b0ec2bf08f857445cdbdc4fc75952fad5c1b227`。
- **仍需微信公众平台手动提交正式审核、审核通过再发布**；开发版上传不代表正式小程序用户已经更新。Android 真机覆盖升级、微信真机测试也尚未执行。银享惠系统未改动。
