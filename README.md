# AI漫剧工坊 / AI Comic Drama Studio

[中文](#中文) | [English](#english)

---

## 中文

一套用 **Claude Code 技能（Skills）+ 火山引擎 API** 驱动的 AI 漫剧（AI 动态漫/短剧）生产工作流：从剧本、资产设定、分镜，到生图、图生视频、配音和剪辑合成，每一道关卡都有人工审核。

### 流水线总览

```
剧本（总纲 → 分集大纲 → 台词剧本）
  → 资产库（风格卡 / 世界观卡 / 角色卡 / 场景卡 / 道具卡 / 特效卡 / 音色映射）
  → 分镜（导演处理稿 → 分镜表 → 生图提示词 / 图生视频提示词）
  → 生图（Seedream）→ 图生视频（Seedance）→ 配音（豆包 TTS）
  → 剪辑合成与字幕（ffmpeg + PIL）
```

### 目录结构

| 路径 | 内容 |
|---|---|
| `skills/` | 5 个 Claude Code 技能（复制到你项目的 `.claude/skills/` 即可使用） |
| `docs/` | 文件命名与目录规范、流水线变更记录 |
| `docs/methodology/` | 分镜图写法、图生视频提示词、节奏与连续性等方法论与实测台账 |
| `docs/skill-changelog/` | 技能包 v2 → v4 各版本安装说明与变更 |
| `projects/yinguoyan/` | 完整示例项目《因果眼》：剧本、资产卡、分镜表、配音清单、脚本 |
| `projects/qiyuanzhicheng/` | 完整示例项目《起源之城》：调研对齐、规则设定、剧本、资产卡、导演处理稿、分镜与提示词、脚本 |
| `projects/liaochen/scripts/`、`projects/fantuan/scripts/` | 另外两个项目的通用生产脚本（生图 / 视频 / 批量并发提交 / 剧本校对） |

### 五个技能

| 技能 | 职责 |
|---|---|
| `duanju-script-studio` | 总纲 → 分集大纲 → 台词剧本，含去 AI 腔规则 |
| `duanju-asset-bible` | 项目资产库：全剧视觉与语音一致性的唯一真相来源 |
| `duanju-storyboard-studio` | 导演级镜头设计，并编译成生图 / 图生视频提示词 |
| `duanju-voice-sheet` | 逐句配音清单（说话人、音色、情绪指令） |
| `duanju-volcano-api` | Seedream / Seedance / 豆包 TTS 接口规格、密钥管理与避坑 |

### 快速开始

1. 安装依赖：Python 3.9+、`pip install pillow`、本地 `ffmpeg`。
2. 把 `skills/` 下的技能复制到你项目的 `.claude/skills/`。
3. 复制 `.env.example` 到项目目录（如 `projects/yinguoyan/.env`），填入你自己的火山方舟 / 豆包 TTS / OpenRouter 密钥。脚本从**所在项目根目录**的 `.env` 读取密钥。
4. 参照 `projects/yinguoyan/CLAUDE.md` 的关卡流程，在 Claude Code 中逐关推进。

> ⚠️ 仓库不包含任何生成的图片、视频、音频；脚本运行后会在本地 `02_assets/_gen/`、`05_clips/` 等目录生成，已被 `.gitignore` 排除。切勿提交 `.env`。

### 说明

- 《因果眼》《起源之城》为原创示例项目。其他项目目录仅保留通用生产脚本，不含剧本与小说文本。
- 调用火山引擎、OpenRouter 等第三方 API 会产生费用，并需遵守各平台的服务条款与内容规范。

### 许可证

[MIT](LICENSE)

---

## English

An AI comic-drama (animated short drama) production workflow driven by **Claude Code Skills + Volcengine APIs**: script, asset bible, storyboard, image generation, image-to-video, voice-over and final edit — with a human review gate at every stage.

### Pipeline

```
Script (series outline → episode outlines → dialogue script)
  → Asset bible (style / world / character / set / prop / FX cards, voice mapping)
  → Storyboard (director's treatment → shot list → image & video prompts)
  → Image (Seedream) → Image-to-video (Seedance) → Voice (Doubao TTS)
  → Edit & subtitles (ffmpeg + PIL)
```

### Repository layout

| Path | Contents |
|---|---|
| `skills/` | Five Claude Code skills (copy into your project's `.claude/skills/`) |
| `docs/` | File naming & folder conventions, pipeline changelog |
| `docs/methodology/` | Methodology for storyboard images, video prompts, pacing & continuity, plus test logs |
| `docs/skill-changelog/` | Install notes & changes for skill pack v2 → v4 |
| `projects/yinguoyan/` | Full sample project *Yin Guo Yan*: script, asset cards, shot lists, voice sheets, scripts |
| `projects/qiyuanzhicheng/` | Full sample project *Qi Yuan Zhi Cheng* (City of Origins): research, world rules, script, asset cards, director's treatments, shot lists & prompts, scripts |
| `projects/liaochen/scripts/`, `projects/fantuan/scripts/` | Generic production scripts from two other projects (image / video / concurrent batch runners / script checker) |

### The five skills

| Skill | Role |
|---|---|
| `duanju-script-studio` | Outline → episode outlines → dialogue script, with anti-"AI-voice" rules |
| `duanju-asset-bible` | Project bible — single source of truth for visual & voice consistency |
| `duanju-storyboard-studio` | Director-level shot design compiled into image / video prompts |
| `duanju-voice-sheet` | Line-by-line voice sheet (speaker, voice ID, emotion directives) |
| `duanju-volcano-api` | Seedream / Seedance / Doubao TTS API specs, key handling and pitfalls |

### Quick start

1. Requirements: Python 3.9+, `pip install pillow`, and `ffmpeg` on your PATH.
2. Copy the folders in `skills/` into your project's `.claude/skills/`.
3. Copy `.env.example` into a project folder (e.g. `projects/yinguoyan/.env`) and fill in your own Volcengine Ark / Doubao TTS / OpenRouter keys. Scripts read `.env` from **their project's root folder**.
4. Follow the stage-gate process in `projects/yinguoyan/CLAUDE.md` inside Claude Code.

> ⚠️ No generated images, videos or audio are included. Scripts write them locally to folders such as `02_assets/_gen/` and `05_clips/`, which are excluded by `.gitignore`. Never commit your `.env`.

### Notes

- *Yin Guo Yan* and *Qi Yuan Zhi Cheng* are original sample projects. Other project folders contain generic production scripts only — no screenplay or novel text.
- Calling Volcengine, OpenRouter and other third-party APIs incurs costs and is subject to each provider's terms and content policies.
- Documentation and prompts are written in Chinese.

### License

[MIT](LICENSE)
