# muse-douyin-learn — 抖音直达学习

把抖音分享链接变成可深读的学习包：本地提取原片（无登录、无付费API、不读Cookie），一条命令生成抽帧拼图+音频+学习包骨架，供AI助手看图读画面文字、转写音频、深读结论。

## 用法
```bash
python3 scripts/learn_douyin.py "<抖音分享链接或整段口令>"
python3 scripts/learn_douyin.py --file <本地mp4>
```
依赖：python3、curl、ffmpeg/ffprobe。抖音文章口令无链接、本地提不了，走截图兜底。

## 来源与许可（重要）
底层提取器 `scripts/download_douyin.py` 来自 GitHub `ahang008/ah-douyin-clean-downloader`，沿用其 AH Source Available Non-Commercial License 1.0（仅个人非商用，见 LICENSE/PROVENANCE.md/THIRD_PARTY_NOTICES.md，完整保留）。
本仓库新增/改动（已标注）：`scripts/learn_douyin.py` 学习流水线封装层（抽帧拼图+音频+学习包）、`SKILL.md` 技能说明、本 README。不得商用，不得用于付费课程/服务。

---
Turn a Douyin share link into a learnable package locally (no login, no paid API, no cookies): frame sheets + audio + study notes skeleton for AI deep-reading. Non-commercial license applies — see LICENSE.
