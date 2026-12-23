# 英说点读 1.0.64 三端交接

2026-12-17（北京时间），基于发布分支 `cursor/memory-palace-tab-8f26` 上的 `0090bdfb` 独立工作树。

## 变更和验证
- 对话框每次新载入页面默认锁定，仍保留设备本地的位置、尺寸与字号。锁定收起，解锁展开并可拖动/拉伸。
- 中文使用深色及较粗字重，英文相对基准字号增加 30%；横、纵拉伸时字体按面积变化同比缩放，保存归一化字号。旧版已保存尺寸继续可用。
- 对话框不透明、层级高于图片红点、对话缩点和词卡；选中、拖动及缩放的对话框继续位于其它对话框上方。宫殿模块与高频词使用共用组件；图片框隔离堆叠，外部工具栏仍可操作。
- `scripts/check_palace_dialogue_fonts.py` 通过：桌面默认锁定与刷新、英文 130%、中文颜色及字重、宽高独立拉伸、保存恢复、展开面板实测覆盖红点和缩点；手机模拟字号与锁定通过。 `scripts/check_palace_shared_controls.py` 通过：两模块全屏、翻页、字号调整前已有控制、词卡红点同步和旋转触屏滑动。手机真机安装与微信 WebView 视觉待确认。

## 发布结果

| 端 | 状态 |
| --- | --- |
| H5 | 正式首页和试用页已原子更新；本机 HTTP 及公网完整下载哈希一致。 |
| 安卓 | 1.0.64 / versionCode 65，JDK 17、Gradle 8.9 正式签名 assembleRelease 与 lintRelease 通过。签名与上一版相同，内置 HTML 与源码一致，含 92 幅底图。公网完整 APK 校验后已原子切换 OTA；公网清单与本次构建一致。 |
| 微信小程序 | 1.0.56 开发版成功上传，回执 `FINAL_ENGLISH_UPLOAD_DONE=1.0.56`。两个入口 URL 缓存标识 `palace-dialogue-164-20261217`，保持正式 AppID 及业务域名。公众平台 Chrome 依然 ERR_CONNECTION_CLOSED，未提审、未正式发布；现有正式小程序加载的 H5 已更新。 |

未变更数据库、图片或音频内容；未重启 IIS，未涉及其他业务。

## 产物及回滚

构建目录 `build/release-164/`（Git 忽略），Windows 暂存 `C:/PayPal/codex/english-pointread-staging/1.0.64/`。
| 产物 | SHA-256 |
| --- | --- |
| HTML | `bd9c1ed1fa73380a8c16bc9294020618b6b3b60b3059f8ca0ff4bedc7216ee48` |
| APK | `2887edbdb88e3caf703170b12300da334d8740eaec5abda0362ca713602a3c4a` |
| OTA 清单 | `870b3487f5cc927a44ab69b8d1f83c758249ad5e002efc46b436ec8783645b42` |
| 微信工程 ZIP | `621ebf3b2afa4c6afd8f5a3302ef3c7902900e065b56fa39701a65670ea6bc39` |

备份根目录 `C:/PayPal/codex/english-pointread-release-backups/`，在无后续发布并持有生产锁的前提下，从 `before-1.0.64-20261217` 恢复前版首页、试用页和 OTA 清单，验证本机及公网响应。已安装 versionCode 65 的设备需要同证书、更高版本码的修复包。微信工程备份 `mini-before-1.0.56-20261217`，恢复工程不等于撤回已上传开发版；微信公众平台另行处理。
