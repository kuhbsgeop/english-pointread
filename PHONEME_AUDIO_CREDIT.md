# 自然拼读音频来源与处理记录

22 张自然拼读卡使用 19 条不同录音。原有短 /ɪ/ (`ph_short_i_verified.mp3`) 保留；复用已提交的独立元音/双元音录音，不使用示例词替代音素。

完整逐文件映射、作者、源文件链接、许可证、SHA-256 与截取范围见 [`assets/audio/phonics-sources.json`](assets/audio/phonics-sources.json)。Wikimedia Commons 原始文件页面保留作者、历史版本与许可详情。卡片内 ⓘ 同时展示作者、来源、许可和是否编辑。

- Denelson83：IPA 元音录音；短 e 文件描述另署 Terfili，保留两者署名。
- Peter Isotalo：/ʃ/、/tʃ/、/ð/、/w/、/ŋ/ 辅音示范。
- Dvortygirl：/aʊ/ (`En-us-ow.ogg`)。
- DroEsperanto：字母 O 的 /oʊ/；字母 A/I 的公有领域录音依源文件历史署名。
- 除 manifest 中注明公有领域的字母录音外，上述 Commons 素材按 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 使用。五条截取后的辅音也按同一许可分发；不改变其他项目素材的许可。

## 五条独立辅音

原始辅音示范包含后续 /a/ 音节。1.0.14 从其开头提取单独辅音，依据源文件转写与频谱边界截取，首尾各 5 毫秒淡化、末尾增加 150 毫秒静音，96 kbps MP3 编码，不改音高与速度：

| 新音频 ID | 原 MP3 | 截取秒数 |
| --- | --- | --- |
| ipa_sh_isolated | ipa_sh.mp3 | 0.170–0.430 |
| ipa_ch_isolated | ipa_ch.mp3 | 0.170–0.300 |
| ipa_th_voiced_isolated | ipa_th_voiced.mp3 | 0.230–0.410 |
| ipa_wh_isolated | ipa_wh.mp3 | 0.025–0.165 |
| ipa_ng_isolated | ipa_ng.mp3 | 0.190–0.370 |

保留旧音频，新增 `_isolated` ID 避免已安装 App 的旧缓存或已下载整包覆盖新录音。完整录音及其未改版本的 SHA-256 已写入 manifest。浏览器实际解码、点击目标和文件哈希回归已验证；安卓实体设备听感仍待确认。
