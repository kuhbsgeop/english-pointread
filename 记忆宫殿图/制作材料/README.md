# 记忆宫殿制作材料（交接用）

本目录只放接续 35–59 仍会用到的规范、数据、脚本和 35–39 未完成草稿，不含 01–34 的全部历史中间图、旧联系表或打包压缩包。

已定稿的 01–34 源文件在上一级目录（`记忆宫殿图/01` … `34`，其中 16 为 `16-1`、`16-2`）。

## 内容

- `MEMORY_PALACE_IMAGE_GUIDE.md`：制作与点读接入指南（早期完整规范）。最新视觉约束以仓库根目录 `HANDOFF_1.0.37.md` 为准。
- `american_ipa.json`：美式 IPA，2026-11-22 已扩充至 604 条，覆盖主题 01–39。40–59 尚未补全，见 `missing_ipa_40-59.json`（782 词缺失）。
- `topics.json`：主题 01–59 词表与目录顺序。
- `manifest.json`：01–34 的 currentBest，`nextBatchStartsAt=35`。
- `reports/`：各批 delivery / quality 报告，以及 `progress_35-39.md`。
- `scripts/`：路线与构图脚本（含 `arc_layout.py`、build/compose、`layout_check.py`、`tools/route_preview.py` 等）。
- `drafts-35-39/`：35–39 未完成草稿（计划、提示词、IPA 取舍、生成图 `gen/`、已合成底图 `out/`）。不含中间检查用的 `grid/` 切图。这些草稿**尚未验收**，不能当作定稿。

## 35–39 草稿现状（2026-11-22 13:01，Asia/Shanghai 后未再继续）

- 场景预定：35 帆船甲板、36 红色谷仓、37 室内泳池、38 体育馆、39 极地科考站雪地。
- 35：`gen/35_gen3.jpg` 被选为底图候选，无需 plate。
- 36–38：`out/36_bg.jpg`、`out/37_bg.jpg`、`out/38_bg.jpg` 为当时合成底图，仍待验收。
- 39：仅有 `gen/39_gen1.jpg` 与 `gen/39_plate.jpg`，没有 `out/` 底图。
- 均未写入 `记忆宫殿图/`，也未进入生产 `assets/scenes/`。
