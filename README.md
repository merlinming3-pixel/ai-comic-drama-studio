# AI漫剧工坊 / AI Comic Drama Studio

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Claude Code Skills](https://img.shields.io/badge/Claude%20Code-Skills-8A63D2)
![Seedream · Seedance · Doubao TTS](https://img.shields.io/badge/Volcengine-Seedream%20%C2%B7%20Seedance%20%C2%B7%20TTS-1F6FEB)
![Docs: 中文](https://img.shields.io/badge/docs-%E4%B8%AD%E6%96%87-red)

[中文](#中文) | [English](#english)

---

## 中文

**一套从剧本到成片、每一关都有人审的 AI 漫剧生产工作流。**

用 **Claude Code 技能（Skills）** 负责"想"：写剧本、建资产库、做导演处理和分镜设计、编译提示词。用 **火山引擎 API** 负责"做"：Seedream 生图、Seedance 图生视频、豆包 TTS 配音。最后用 ffmpeg 剪辑合成。

AI 负责产出，人负责拍板。所有中间产物都要经人审确认后才能进入下一关。

### 这套工作流解决什么问题

| 常见翻车 | 本工作流的对策 |
|---|---|
| 同一个角色每镜长得不一样 | **资产先行**：未建卡的人物、场景、道具一律不许出图；描述词逐字复用、禁止同义改写；挂定妆图和设定表锁脸 |
| 人物位置乱跳、空间穿帮 | **空间体系**：站位地图、画面坐标系、机位决策三步（视锥自查）、定位全景（见下文） |
| 视频像"会动的图片"，对口型像雕塑 | **活人感四原则**：生命在场、同时性、空间在场、动机驱动 |
| 镜头之间接不上 | **逐层承接对账**：每一层都要引用上一层原文，相邻镜写清"承接←/交给→" |
| AI 一路跑偏、返工成本高 | **关卡制人审**：G0–G8 共九道关，审过才进下一关；规则一旦升级，旧验收自动失效、全量重审 |

### 流水线总览

```mermaid
flowchart LR
    subgraph T["Claude Code 技能（想）"]
        A["剧本<br/>总纲 → 分集大纲 → 台词"] --> B["资产库<br/>六类卡片 + 音色映射"]
        B --> C["导演处理稿<br/>节奏谱 + 空间地图"]
        C --> D["分镜表<br/>镜头设计 + 提示词编译"]
        A --> V["语音制作单<br/>逐句说戏指令"]
    end
    subgraph M["火山引擎 API（做）"]
        E["生图<br/>Seedream"]
        F["配音<br/>豆包 TTS"]
        G["图生视频<br/>Seedance"]
    end
    D --> E
    V --> F
    E --> G
    F -->|"对话镜：音频先行<br/>口型同步"| G
    G --> H["剪辑成片<br/>ffmpeg + 字幕"]
```

### 九道人审关卡（G0–G8）

每道关卡的产出都**必须由人明确确认**才能进入下一关。禁止跳关，也禁止 AI 代替人确认。

```mermaid
flowchart LR
    G0["G0<br/>剧本定稿"] --> G1["G1<br/>实体普查"] --> G2["G2<br/>卡片建档"] --> G3["G3<br/>定妆图"] --> G4["G4<br/>分镜表"]
    G4 --> G5["G5<br/>分镜图"] --> G6["G6<br/>配音"] --> G7["G7<br/>视频片段"] --> G8["G8<br/>剪辑成片"]
```

| 关卡 | AI 产出 | 人审什么 | 对应技能 / 工具 |
|---|---|---|---|
| **G0 剧本定稿** | 总纲、分集大纲、台词剧本 | 剧情钩子、人设、付费点、去"AI 腔" | `duanju-script-studio` |
| **G1 实体普查** | 全剧人物/场景/道具/特效清单与代号 | 分级是否合理、代号是否认可 | `duanju-asset-bible` |
| **G2 卡片建档** | 风格卡、世界观卡、角色卡、场景卡（含"房间地理"）、道具卡、特效卡、音色映射表 | 逐类确认；描述词从此锁死 | `duanju-asset-bible` |
| **G3 定妆图** | 角色定妆图与设定表、场景图、道具图 | 挑选定稿，按命名规范归档，文件名回填卡片 | Seedream |
| **G4 分镜表** | 导演处理稿、分镜表（镜号/景别/机位/情绪/台词句 ID） | 先审节奏与镜头设计，再补全提示词 | `duanju-storyboard-studio` |
| **G5 分镜图** | 逐镜分镜图（携带官方参考图） | 逐张验收：脸、空间、物理是否合理 | Seedream |
| **G6 配音** | 语音制作单与 TTS 音频 | 抽检情绪最重句、打断句、旁白句 | `duanju-voice-sheet` + 豆包 TTS |
| **G7 视频片段** | 对话镜（图+音频口型同步）、空镜与首尾帧镜 | 逐段验收；瑕疵留档还是返工由人决定 | Seedance |
| **G8 剪辑成片** | 按分镜表缝合、配环境音床、烧字幕 | 成片人审，通过即可上线 | ffmpeg + PIL |

在分镜环节内部，四个**文件**（导演处理稿、生图提示词、视频生产映射表、视频提示词）和三类**产出**（分镜图、配音片段、视频片段）还要各自再审一次。

### 画面空间设计：让人物不乱跑

AI 生图最常见的问题是**每张图各画各的**：上一镜他站在床右边，下一镜跑到了左边，窗户也换了方位。本工作流用一整套"空间体系"解决这个问题，核心是两点：先把三维空间定死，再在这个空间里选机位。

#### 1. 定位全景 + 站位地图：先把空间定死

每场戏先生成一张**定位全景**：全员按站位入画，人审定稿后，它就是本场人物位置的"第一法源"。同时用文字写一份**站位地图**，例如：

> 知微躺病床（头朝画面左侧），顾景琛立于床右侧（观众右），许如意坐床尾左侧椅子剥橘子（观众左）；全场轴线锁死。主光源：床头监护仪幽光＋壁灯，冷白调。
> ——《因果眼》第 1 集 · 场 1 调度小记

场景卡另设 **"房间地理"** 字段，全剧逐字引用：

> 床头靠内墙，监护仪立在床头旁；大窗户在病床右侧的外墙；壁灯在床头一侧内墙上；房门在床尾方向；输液架立在床侧。

#### 2. 坐标系铁律

- 空间词一律以**画面坐标系**为准（画面左/中/右、前/中/远景）。
- "床头、床尾、门边"这类物体相对词只作补充，而且**必须带换算**，例如"床尾（即画面右侧）"。
- **图文冲突当场修文**：定位全景定稿后，以图为准修订文字，保证图、文、镜三者同源。

#### 3. 机位决策三步（视锥自查）

每个分镜都是在同一个三维空间里**另选一个机位**拍出来的照片，不是对定位图的裁剪。

```mermaid
flowchart TD
    S1["① 选机位<br/>用大白话把镜头放进空间<br/>（镜头站在床尾外侧，朝床头平视）"]
    S2["② 视锥自查：推导入画名单<br/>视锥内未被遮挡的人必然入画<br/>想排除某人？只能让他真的在视锥外"]
    S3["③ 按推导写构图<br/>谁左谁右、谁近谁远、谁挡谁<br/>都是机位的几何结果"]
    S4{"机位改了？"}
    S1 --> S2 --> S3 --> S4
    S4 -->|"是：构图整段作废重写"| S1
    S4 -->|否| OK["编译生图提示词"]
```

#### 4. 分镜底图怎么生成（对照实验定型）

| 方法 | 做法 | 状态 |
|---|---|---|
| **一步合成**（主打法） | 挂"出场人物设定表 + 场景定妆图"做参考；空间完全靠文字三件套：**房间地理句 + 机位句 + 视锥构图句** | ✅ 人物保真最高，背景方位准确 |
| **两段式**（兜底法） | 先纯文字出构图稿，再挂构图稿和设定表注入人物长相 | ✅ 构图刁钻时用；场景色调略有漂移 |
| 定位全景进生图参考 | — | ❌ 废除：会被原构图锚死，机位指令失效 |
| 图生图改视角 | — | ❌ 废除：同上 |

#### 5. 静态戏管位置，运动戏管路径

| 戏的类型 | 空间锚 | 规则 |
|---|---|---|
| **静态戏**（对话、对峙、宴席） | 站位地图 | 无走位剧情时，人物相对位置全场锁死。姿态或位置要变，只能三选一：镜内首尾帧、首帧 + 运动描述、独立动作镜。**禁止瞬移** |
| **运动戏**（追逐、打斗、跟拍） | 运动路径 | 画面内运动方向全场一致（从左往右跑，就每镜都从左往右）。全景看走位，近景看招式，两者交替 |
| **连贯动作段** | 身体动作时间线 | 出图前逐镜写死在哪、什么姿势、朝哪动；姿势翻转必须加连接拍 |

#### 6. 分镜表示例

下面截取自《因果眼》第 1 集分镜表（16:9 横屏）：

| 镜号 | 秒数 | 类型 | 景别 | 角度 | 运镜 | 情绪意图 | 画面内容（节选） |
|---|---|---|---|---|---|---|---|
| c01 | 3 | 空镜 | 特写 | 平视 | 固定 | 悬念起手 | 监护仪屏幕占画面左侧三分之二，心跳线横向缓慢爬行 |
| c03 | 4 | 对话 | 近景 | 平视 | 固定 | 假慈悲的羞辱 | 许如意居左侧前景剥橘子；右后景虚化可见顾景琛立在床边 |
| c06 | 3 | 对话 | 近景 | 平视微仰 | 固定 | 当面商量她的身后事 | 顾景琛居画面右侧，面朝左对许如意作答（与 c05 构成正反打） |
| c08 | 6 | 对话 | 近景 | 微俯越肩 | 缓慢推近 | 全集第一记重锤 | 前景左下是知微侧脸，顾景琛从右侧俯身贴近她耳边 |
| c09 | 3 | 空镜（首尾帧） | 大特写 | 平视 | 固定 | 死亡定格 | 心跳线横贯画面：首帧跳动 → 尾帧拉成直线 |

### 提示词是"编译"出来的，不是随手写的

分镜表是给人审节奏用的；提示词由技能按固定层级"编译"出来，顺序不得调换。导演术语（如"仰拍""越肩"）不直接写进提示词，要先翻译成空间白话。

| 层 | 生图提示词（八层 + 负面模块） | 图生视频提示词（七层·表演优先） |
|---|---|---|
| 1 | 全局风格（必须是第一句，逐字取自风格卡） | 全局风格（与生图同一套） |
| 2 | 用途声明 + 世界观一句 | 剧情与情绪根源：前因、对谁说、情绪基调 |
| 3 | 场景基底 + 房间地理 + 本机位看到的背景 | 画面锚点：景别锁，防止模型自行拉远 |
| 4 | 出场人物与关系、眼神指向 | 运镜：只选一种，写清运镜的过程感 |
| 5 | 站位构图：左中右、前中后景、占比 | 人物动态：一段 150–250 字的说戏叙述 |
| 6 | 镜头语言 + 景深三档 | 收尾：动作自然收住 |
| 7 | 光影：主光源位置与颜色、受光结果 | 参考图与参考音频分工 |
| 8 | 参考图分工：逐张点名各锁什么 | — |
| + | 负面/约束：禁字幕、禁真人写实、禁变形 | — |

**活人感四原则**专治"视频像会动的图片"：

| 原则 | 要点 |
|---|---|
| 生命在场 | 禁用"保持不动 / 画面静止"这类冻结词；每个活人都要写持续的身体状态 |
| 同时性 | 听者的反应与台词并行贯穿全程，不能你说完我才动 |
| 空间在场 | 每镜至少一项画面内的环境动态（纱帘浮动、仪器波形）；剪辑层再铺环境音床 |
| 动机驱动 | 先定情绪基调，所有动作从基调长出；给画面模型说戏和给配音模型说戏同源同法 |

### 配音：先给 TTS"说戏"

- 每句台词有唯一句 ID（如 `e01_s1_l05`），贯穿剧本、配音、分镜和剪辑全流程。
- 使用**三合一说戏指令**（上文情境 + 身体心理状态 + 怎么念），走豆包语音合成大模型 2.0。
- 定音色前必须实际试听：不同音色对说戏指令的响应差别很大。
- 对话镜头**音频先行**：先出配音，再把"分镜图 + 音频"一起交给 Seedance 做口型同步。

### 五个技能

| 技能 | 职责 |
|---|---|
| `duanju-script-studio` | 总纲 → 分集大纲 → 台词剧本，含去 AI 腔规则 |
| `duanju-asset-bible` | 项目资产库：全剧视觉与语音一致性的唯一真相来源 |
| `duanju-storyboard-studio` | 导演处理稿、空间体系、镜头设计，并编译成生图 / 图生视频提示词 |
| `duanju-voice-sheet` | 逐句配音清单（说话人、音色、说戏指令） |
| `duanju-volcano-api` | Seedream / Seedance / 豆包 TTS 接口规格、密钥管理、避坑与参考脚本 |

### 目录结构

| 路径 | 内容 |
|---|---|
| `skills/` | 5 个 Claude Code 技能（复制到你项目的 `.claude/skills/` 即可使用） |
| `docs/` | 文件命名与目录规范、流水线变更记录 |
| `docs/methodology/` | 分镜图写法、图生视频提示词、节奏与连续性等方法论与实测台账 |
| `docs/skill-changelog/` | 技能包 v2 → v4 各版本的安装说明与变更 |
| `projects/yinguoyan/` | 完整示例项目《因果眼》（现代豪门·重生复仇）：剧本、资产卡、分镜表、配音清单、脚本 |
| `projects/qiyuanzhicheng/` | 完整示例项目《起源之城》：调研对齐、规则设定、剧本、资产卡、导演处理稿、分镜与提示词、脚本 |
| `projects/liaochen/scripts/`、`projects/fantuan/scripts/` | 另外两个项目的通用生产脚本（生图 / 视频 / 批量并发提交 / 剧本校对） |

单个项目内部按生产阶段分目录：

```
projects/<项目>/
├── 01_juben/        剧本（总纲、分集大纲、台词剧本）
├── 02_assets/cards/ 资产卡片（生成的图片只存本地）
├── 03_storyboard/   分镜表、导演处理稿、提示词
├── 04_voice/        配音清单
├── 05_clips/        视频片段与剪辑工程（本地）
├── scripts/         调用 API 的生产脚本
└── CLAUDE.md        项目宪法：关卡流程、工作规则、当前进度
```

### 快速开始

1. 安装依赖：Python 3.9+、`pip install pillow`，以及本地 `ffmpeg`。
2. 把 `skills/` 下的技能复制到你项目的 `.claude/skills/`。
3. 复制 `.env.example` 到项目目录（如 `projects/yinguoyan/.env`），填入你自己的火山方舟、豆包 TTS、OpenRouter 密钥。脚本会从**所在项目根目录**的 `.env` 读取密钥。
4. 参照 `projects/yinguoyan/CLAUDE.md` 的关卡流程，在 Claude Code 中逐关推进。

**字幕字体**：烧字幕脚本会自动尝试 macOS 苹方、Windows 微软雅黑、Linux Noto CJK。如果找不到，或者想换字体，设置环境变量即可：

```bash
export SUBTITLE_FONT=/path/to/your/font.ttc
```

字号用 `SUBTITLE_FONT_SIZE` 设置，默认 34。

> ⚠️ 仓库不包含任何生成的图片、视频、音频。脚本运行后会在本地 `02_assets/_gen/`、`05_clips/` 等目录生成，这些目录已被 `.gitignore` 排除。切勿提交 `.env`。

### 说明

- 《因果眼》《起源之城》为原创示例项目，随本仓库以 MIT 协议开源。其他项目目录只保留通用生产脚本，不含剧本和小说文本。
- 调用火山引擎、OpenRouter 等第三方 API 会产生费用（例如 Seedance 实测约 1 元/秒），并需遵守各平台的服务条款与内容规范。项目规则要求每个脚本首次运行前先说明用途和预估费用，批量调用前先跑单条试验。
- 方法论里的模型参数与避坑经验来自 2026 年的实测，模型升级后请自行复核。

### 联系方式

欢迎交流合作、反馈问题：📧 [18211131052@163.com](mailto:18211131052@163.com)

也可以直接在本仓库提 Issue。

### 许可证

[MIT](LICENSE)

---

## English

**An AI comic-drama production workflow, from script to final cut, with a human review gate at every stage.**

**Claude Code Skills** do the thinking: writing the script, building the asset bible, director's treatment, shot design, and compiling prompts. **Volcengine APIs** do the making: Seedream for images, Seedance for image-to-video, Doubao TTS for voice-over. ffmpeg does the final edit.

AI produces; humans decide. No intermediate output moves to the next stage until a person has approved it.

### What problems it solves

| Common failure | How this workflow handles it |
|---|---|
| A character looks different in every shot | **Assets first**: nothing without a card is ever generated; descriptions are reused word for word; reference sheets lock faces |
| Characters jump around, spatial continuity breaks | **Spatial system**: blocking maps, screen-space coordinates, three-step camera decisions (frustum check), master staging shots (see below) |
| Video looks like "moving stills", lip-sync looks like a statue | **Four "aliveness" principles**: living presence, simultaneity, spatial presence, motivation |
| Shots don't cut together | **Layer-by-layer traceability**: every layer quotes the layer above; each shot states what it receives and hands on |
| AI drifts and rework gets expensive | **Stage gates**: nine human-reviewed gates (G0–G8); when a rule changes, prior approvals are invalidated and re-reviewed |

### Pipeline

```mermaid
flowchart LR
    subgraph Think["Claude Code Skills (think)"]
        A["Script<br/>outline → episodes → dialogue"] --> B["Asset bible<br/>six card types + voice map"]
        B --> C["Director's treatment<br/>pacing + spatial map"]
        C --> D["Shot list<br/>shot design + prompt compile"]
        A --> V["Voice sheet<br/>per-line acting directions"]
    end
    subgraph Make["Volcengine APIs (make)"]
        E["Image<br/>Seedream"]
        F["Voice<br/>Doubao TTS"]
        G["Image-to-video<br/>Seedance"]
    end
    D --> E
    V --> F
    E --> G
    F -->|"dialogue shots: audio first,<br/>lip-sync"| G
    G --> H["Final edit<br/>ffmpeg + subtitles"]
```

### Nine human review gates (G0–G8)

Every gate needs **explicit human approval** before the next one starts. Gates are never skipped, and the AI never approves on the human's behalf.

| Gate | AI produces | Human reviews | Skill / tool |
|---|---|---|---|
| **G0 Script** | Series outline, episode outlines, dialogue scripts | Hooks, characters, paywall beats, no "AI-voice" writing | `duanju-script-studio` |
| **G1 Entity census** | Every character / set / prop / FX in the series, with codes | Tiers and codes | `duanju-asset-bible` |
| **G2 Cards** | Style, world, character, set (with "room geography"), prop, FX cards; voice map | Each card type; descriptions are then locked | `duanju-asset-bible` |
| **G3 Look tests** | Character looks and sheets, set and prop images | Pick finals, archive per naming spec, write filenames back into cards | Seedream |
| **G4 Shot list** | Director's treatment, shot list (shot / size / angle / intent / line ID) | Pacing and shot design first, then prompts | `duanju-storyboard-studio` |
| **G5 Storyboard frames** | One frame per shot, with official reference images | Faces, space and physical plausibility, frame by frame | Seedream |
| **G6 Voice** | Voice sheet and TTS audio | Spot-check the most emotional, interrupted and narration lines | `duanju-voice-sheet` + Doubao TTS |
| **G7 Clips** | Dialogue shots (image + audio lip-sync), inserts, first/last-frame shots | Clip by clip; a human decides whether flaws are fixed or logged | Seedance |
| **G8 Final cut** | Assembly per shot list, ambience beds, burned-in subtitles | Final review, then release | ffmpeg + PIL |

Inside the storyboard stage, four **documents** (director's treatment, image prompts, video production map, video prompts) and three kinds of **output** (frames, voice clips, video clips) each get their own review.

### Spatial design: keeping characters where they belong

The most common AI-image failure is that **every frame is drawn independently**: he stands right of the bed in one shot and left of it in the next, and the window moves too. The workflow fixes this with a spatial system built on two ideas: lock the 3D space first, then choose a camera position inside it.

1. **Master staging shot + blocking map**: each scene first gets a wide shot with everyone in place. Once a human approves it, it is the single source of truth for positions. A written blocking map and a **room geography** field on the set card are quoted verbatim for the whole series.
2. **Screen-space rule**: positions are always given in screen coordinates (left / centre / right, foreground / background). Object-relative words like "foot of the bed" must carry a conversion, e.g. "foot of the bed (screen right)". If image and text disagree, the approved image wins and the text is fixed.
3. **Three-step camera decision (frustum check)**: ① place the camera in the room in plain words → ② derive who *must* be in frame from the viewing frustum (the only legitimate way to exclude someone is to put them outside it) → ③ write the composition as the geometric result. **If the camera changes, the whole composition is rewritten.**
4. **How frames are generated** (settled by A/B tests):

| Method | How | Status |
|---|---|---|
| **One-step composite** (primary) | Character sheets + set image as references; space described by **room-geography + camera + frustum-composition sentences** | ✅ Best likeness and background accuracy |
| **Two-pass** (fallback) | Text-only layout draft, then inject faces from character sheets | ✅ For tricky compositions; slight colour drift |
| Master shot as image reference | — | ❌ Dropped: the model copies its framing |
| Image-to-image "move the camera" | — | ❌ Dropped: same reason |

5. **Static scenes lock positions, action scenes lock paths**: in dialogue scenes relative positions never change without an on-screen transition (no teleporting). In chases and fights, screen direction stays consistent along a defined motion path. Continuous action gets a body-pose timeline before any frame is generated.

### Prompts are compiled, not improvised

The shot list is for humans reviewing pacing. Prompts are compiled from it in fixed layers, and the order never changes. Director jargon is translated into plain spatial language.

| Layer | Image prompt (8 layers + constraints) | Video prompt (7 layers, performance first) |
|---|---|---|
| 1 | Global style (always first, verbatim from the style card) | Global style (same as image) |
| 2 | Purpose + one line of world context | Story and emotional cause: what just happened, who is addressed |
| 3 | Set base + room geography + what this camera sees | Framing lock (stops the model zooming out) |
| 4 | Characters, relationships, eye-lines | One camera move, with its sense of process |
| 5 | Blocking: left/centre/right, depth, size in frame | Performance: a 150–250-character acting paragraph |
| 6 | Lens language + three depth-of-field presets | Ending: action settles naturally |
| 7 | Lighting: key light position and colour, how it falls | Reference image / audio roles |
| 8 | Reference roles: what each reference image locks | — |
| + | Constraints: no captions, not photoreal, no deformities | — |

**Four "aliveness" principles** against the "moving still" look: **living presence** (no freeze words; every living person has an ongoing physical state), **simultaneity** (listeners react throughout, not turn by turn), **spatial presence** (at least one environmental motion per shot, plus an ambience bed in the edit) and **motivation** (all movement grows from one emotional keynote, directed the same way as the voice acting).

### Voice: direct the TTS like an actor

- Every line has a unique ID (e.g. `e01_s1_l05`) used across script, voice, storyboard and edit.
- **Three-part acting directions** (preceding situation + physical/mental state + delivery) on Doubao Seed-TTS 2.0.
- Voices are cast by actually listening: they respond very differently to directions.
- Dialogue shots are **audio first**: the voice line is generated, then image and audio go to Seedance together for lip-sync.

### The five skills

| Skill | Role |
|---|---|
| `duanju-script-studio` | Outline → episode outlines → dialogue script, with anti-"AI-voice" rules |
| `duanju-asset-bible` | Project bible: the single source of truth for visual and voice consistency |
| `duanju-storyboard-studio` | Director's treatment, spatial system, shot design, compiled into image / video prompts |
| `duanju-voice-sheet` | Line-by-line voice sheet (speaker, voice ID, acting directions) |
| `duanju-volcano-api` | Seedream / Seedance / Doubao TTS API specs, key handling, pitfalls and reference scripts |

### Repository layout

| Path | Contents |
|---|---|
| `skills/` | Five Claude Code skills (copy into your project's `.claude/skills/`) |
| `docs/` | File naming and folder conventions, pipeline changelog |
| `docs/methodology/` | Methodology for storyboard frames, video prompts, pacing and continuity, plus test logs |
| `docs/skill-changelog/` | Install notes and changes for skill pack v2 → v4 |
| `projects/yinguoyan/` | Full sample project *Yin Guo Yan* ("Karmic Eye", modern family drama / rebirth revenge): script, asset cards, shot lists, voice sheets, scripts |
| `projects/qiyuanzhicheng/` | Full sample project *Qi Yuan Zhi Cheng* ("City of Origins"): research, world rules, script, asset cards, director's treatments, shot lists and prompts, scripts |
| `projects/liaochen/scripts/`, `projects/fantuan/scripts/` | Generic production scripts from two other projects (image / video / concurrent batch runners / script checker) |

Each project is organised by production stage: `01_juben/` (script) → `02_assets/cards/` → `03_storyboard/` → `04_voice/` → `05_clips/`, plus `scripts/` and a `CLAUDE.md` holding the gate process, working rules and current progress.

### Quick start

1. Requirements: Python 3.9+, `pip install pillow`, and `ffmpeg` on your PATH.
2. Copy the folders in `skills/` into your project's `.claude/skills/`.
3. Copy `.env.example` into a project folder (e.g. `projects/yinguoyan/.env`) and fill in your own Volcengine Ark / Doubao TTS / OpenRouter keys. Scripts read `.env` from **their project's root folder**.
4. Follow the stage-gate process in `projects/yinguoyan/CLAUDE.md` inside Claude Code.

**Subtitle font**: the subtitle script tries PingFang (macOS), Microsoft YaHei (Windows) and Noto CJK (Linux). To use another font, or if none is found:

```bash
export SUBTITLE_FONT=/path/to/your/font.ttc
```

Font size is set with `SUBTITLE_FONT_SIZE` (default 34).

> ⚠️ No generated images, videos or audio are included. Scripts write them locally to folders such as `02_assets/_gen/` and `05_clips/`, which are excluded by `.gitignore`. Never commit your `.env`.

### Notes

- *Yin Guo Yan* and *Qi Yuan Zhi Cheng* are original sample projects released under MIT with this repository. Other project folders contain generic production scripts only, with no screenplay or novel text.
- Calling Volcengine, OpenRouter and other third-party APIs costs money (Seedance measured at roughly CNY 1 per second of video) and is subject to each provider's terms and content policies. The project rules require stating each script's purpose and estimated cost before its first run, and testing a single item before any batch.
- Model parameters and pitfalls in the methodology come from 2026 testing; re-check them after model upgrades.
- Documentation, skills and prompts are written in Chinese.

### Contact

Questions, feedback or collaboration: 📧 [18211131052@163.com](mailto:18211131052@163.com)

You can also open an issue in this repository.

### License

[MIT](LICENSE)
