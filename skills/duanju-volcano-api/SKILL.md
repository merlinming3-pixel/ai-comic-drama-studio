---
name: duanju-volcano-api
description: AI漫剧流水线的火山引擎API调用技能：Seedream文生图/图生图、Seedance 2.0图生视频（含参考音频口型同步、首尾帧）、豆包TTS语音合成的接口规格、密钥管理、试跑规则与实测避坑。只要用户提到调用生图API、视频生成API、TTS接口、批量生成、火山方舟、豆包语音，或流水线进入自动化执行环节，即应使用本技能。
---

# 火山引擎 API 调用技能（漫剧流水线自动化层）

本技能是漫剧四技能（剧本/资产/分镜/语音）的执行臂：把各环节产出的提示词与素材，翻译成火山引擎三个服务的 API 调用。接口规格均经实测验证（2026-07，《因果眼》项目）。

## 规则权重总则（同全流水线）

1. **目标与红线**（硬约束）：密钥安全、先试跑后批量、费用先报备；
2. **结构与流程**（强默认）：本文件的调用流程与参数结构；
3. **数字与配额**（参考值）：并发、轮询间隔等数字按需调整；
4. **手段举例**（工具箱）：参考脚本可自由改写，接口规格为准。

## 密钥管理（红线）

- 全部密钥存放于项目根目录 `.env`，脚本通过读取环境变量文件获得；**严禁**把密钥写进脚本、文档、对话或任何上传内容。
- `.env` 栏位：`ARK_API_KEY`（方舟，生图＋视频共用）｜`VOLC_TTS_APPID`＋`VOLC_TTS_ACCESS_TOKEN`（豆包TTS）｜可选 `SEEDREAM_MODEL`/`SEEDANCE_MODEL`/`SEEDANCE_RESOLUTION` 等模型开关。
- 密钥形态速查：方舟 API Key 形如 `ark-` 开头或 UUID 串（**不是**控制台列表里 `apikey-日期` 格式的"名称"列）；TTS 需要 APPID＋Access Token 两串。

## 通用执行规则

1. **先试跑后批量**：任何脚本首次运行、任何新模型/新参数，先跑 1 条最便宜的样本给用户验收，通过后再批量；批量前向用户报用途与预估费用。
2. **产出即中转**：生成物先落 `_gen/` 中转目录，用户选定后归档正式目录，落选进 `99_淘汰区/`。
3. **错误处理**：HTTP 400 读返回体的 `error.message`（参数问题会写明是哪个参数）；401 是密钥问题；`ModelNotOpen` 是模型未在方舟"开通管理"激活。
4. **文字彩票原则**：画面内文字（短信、按钮）生成错字时**重抽而不打补丁**（程序贴字是平的、假的）；重抽时把文字分行逐字写进提示词并声明"画面上只出现这几个字"。

## 服务一：Seedream 文生图/图生图（方舟）

- **接口**：`POST https://ark.cn-beijing.volces.com/api/v3/images/generations`，鉴权 `Authorization: Bearer {ARK_API_KEY}`。
- **请求体**：`{"model": 模型ID, "prompt": 提示词, "size": "宽x高"（如1440x2560竖屏/2560x1440横屏）, "response_format": "url", "watermark": false, "image": 参考图}`。
- **参考图**：`image` 传 data URL（`data:image/png;base64,...`）；多图传数组，**数组顺序＝提示词分工句里的图1/图2/图3**。
- **返回**：`data[0].url` 为生成图下载地址（限时有效，立即下载落盘）。
- 模型ID示例（以方舟开通管理页为准）：`doubao-seedream-4-5-251128`、`doubao-seedream-5-0-lite-260128`、`doubao-seedream-5-0-pro-*`。
- **组图生成（连贯分镜的官方能力）**：`Seedream 5.0 Lite/4.5/4.0` 支持（Pro 不支持、传参报错）——请求体加 `"sequential_image_generation":"auto"`（＋可选 `"sequential_image_generation_options":{"max_images":N}`，N∈[1,15]），一次生成**一组内容关联、风格色调高度一致**的图（同主体多分镜／连贯分镜）；文生/单图生/多图生组图均可，**参考图数＋生成数≤15**。默认 `"disabled"` 只出单图。
- **助力生视频（官方最佳实践）**：①**宽高比必须匹配**——Seedream 图宽高比＝目标视频宽高比，否则视频裁剪/变形；②生图提示词可加 **"视频静帧画面"** 引导出更适配生视频的图；③首尾帧用图公式＝主体＋主体从首帧到尾帧的动作变化＋运镜，过渡衔接词（360度环绕/原地转身/走出入画面）让首尾过渡自然。
- **size / prompt**：像素方式总像素约 [921600, 4.6M]、宽高比 [1/16,16]；或 `1K/2K` 档＋prompt 描述比例（16:9 2K≈2816x1584）。prompt 建议 ≤300 汉字（过长模型丢细节）。

## 服务一·补：OpenRouter gpt-image-2 出图（可选生图后端·实测2026-07）

> 本剧《起源之城》分镜图已从 Seedream 切到 **OpenRouter 的 `openai/gpt-image-2`**（用户定）。作为可选生图后端，接口与实测特性如下；换项目按需选用，与 Seedream 二选一。

- **接口**：`POST https://openrouter.ai/api/v1/images`，header `Authorization: Bearer <OPENROUTER_API_KEY>`（key 进根 `.env`）。body：`{model:"openai/gpt-image-2", prompt, size:"1280x720", quality:"medium", output_format:"png", input_references:[{type:"image_url","image_url":{url: base64或http}}]}`；返回 `data[i].b64_json`（base64 图）。
- **挂参考图锁一致**：`input_references` 传多张，**既锁脸/场景、也锁风格**——挂厚涂参考图把 gpt-image-2 的写实倾向拉回厚涂。逐镜出图把**上一镜定稿图**也挂进去＝"图像承接"（文字承接＋图像承接双保险，钉住连贯线）；故须**逐镜定稿再出下一镜**。
- **尺寸**：长宽须被 16 整除（1920×1080 被拒→1920×1088）；**720P（1280×720）够用**，成片若 480P 则 720P 缩下去绰绰有余、比 1080P 省钱（约 $0.03–0.06/张）。
- **实测强项**：①**锁脸稳、2-3人/人+怪/系统屏+清晰人脸同框都不崩**（解锁 Seedream 时代要拆镜/外部出图的同框与群像，见分镜技能防崩§7）②**中文文字能力强**——系统面板/预警屏的字直接写进提示词一步渲出、零错字，**不再走 PIL 后期叠字**。③厚涂输出（挂厚涂参考图后）实测能过 Seedance 的"疑似真人"拦截。
- **实测坑**：①**内容审核严**——血腥/暴力/贴身威胁（血、刺扎脸、枪抵喉、绑）易被 OpenAI 安全系统拒，**软化措辞**（去血、"毒刺钉脸"→"藤刺插墙"、"受惊"→"错愕"）后画面基本不变、可过；②**偏写实沉重、夜戏易暗**——风格块必带"厚涂CG插画、绝非写实照片"红线；暗黑会在"逐镜挂上一镜"的参考链里滚雪球累积，解法＝锚一张干净的早期定稿图＋加重"清晰干净轻盈无噪点"词＋**出图后本地 ffmpeg 统一补亮度/降噪**（`eq=gamma=1.10:...,hqdn3d=...`，不花算力、非破坏、只调亮度不改内容）。
- **只用锁定的那一个模型**、别擅自换别的（用户红线）。脚本示例：项目 `实验_openrouter分镜图/gen_openrouter.py`（`shot <镜名>` 逐镜出、挂参考图）。

## 服务二：Seedance 2.0 图生视频（方舟，异步任务）

- **提交**：`POST https://ark.cn-beijing.volces.com/api/v3/contents/generations/tasks`，鉴权同上。请求体 `{"model": 模型ID, "content": [...]}`，content 为多模态数组：
  - 文本项：`{"type":"text","text": 提示词 + " --resolution 720p --duration 6 --ratio 9:16 --watermark false"}`（参数以 `--` 命令附在文本尾部）；
  - 图片项：`{"type":"image_url","image_url":{"url": dataURL},"role": 角色}`；
  - 音频项：`{"type":"audio_url","audio_url":{"url": dataURL},"role":"reference_audio"}`。
- **两种模式不可混用**（实测）：
  - **首尾帧模式**（空镜/状态过渡）：图片 role 用 `first_frame`（＋可选 `last_frame`），不带音频；构图锁得死。
  - **参考媒体模式**（对话口型同步）：图片 role 用 `reference_image`（可多张），音频 role 用 `reference_audio`——口型自动贴合音频。**实测特性：此模式参考图管人物长相与场景，但管不死构图**（会自行拉远/重新取景），对话镜头的视频提示词必须按分镜技能的"景别锁"把景别与人物占位写死。
  - **多图连续长镜（含多台词）**（同场连续段）：参考媒体模式可传**多张 reference_image（最多9张）＋多段 reference_audio（最多3段）＋最多3段参考视频**，配分时段时间线提示词，一次出一条带运镜过渡、可含多句对白的连贯长镜（对应分镜技能"视频产出两法·B"）。**音频靠文字里 @ 对应**：写"`X-Y秒 @图N 面对镜头说话、口型同步@音频M`"，模型即知谁在哪段说话（多音频≠只第一条生效，那是TTS说戏词的坑，别混）。
- **连贯长镜硬约束（官方指南实测2026-07）**：**一条提示词里镜头变化别超过 2-3 个**，超了模型乱套→整场要切成若干"2-3镜连续段"、每段一次生成，不是全场一条到底；每段按"**时长＋景别＋运镜(推/拉/摇/移/环绕/航拍/固定)＋画面＋光影＋音效**"分行写；`@图N作为首帧`/`@视频N参考运镜` 等 @ 标签写清素材用途、别让模型猜。
- **轮询**：`GET .../tasks/{id}`，`status` 为 `succeeded` 时取 `content.video_url` 下载；`failed` 读 `error`。间隔 5-10 秒。
- **实测限制**：**时长＝Seedance 2.0 最长约 15 秒**（早期方舟实测 2-12 秒稳，12-15 需实测；`--duration`/frames）；**参考音频最低 1.8 秒**——更短的台词用 ffmpeg `apad` 在尾部补静音到 2 秒以上再提交（禁改原始配音文件）；分辨率按项目定（如统一 `--resolution 480p`）；计费约 1 元/秒（低分辨率更低），**全流水线最贵、试跑纪律最严**（新镜先出 1 条样片再批量）。
- **内容审核误伤**：输出被 `SensitiveContentDetected` / `PolicyViolation` 拦截时先原样重试一次（有随机性）；仍被拦则把提示词里的威胁/暴力/贴身动作措辞改温和（"重锤/轻蔑/绝望"→"平静/淡淡笑意/怔怔"），画面结果基本不变。
- **输入图"疑似真人"拦截（实测2026-07）**：**过于写实的输入图**会被判 `InputImageSensitiveContentDetected.PrivacyInformation`（"may contain real person"）而拒绝进视频——必须用厚涂/风格化图。**gpt-image-2 补充实测**：多数半写实厚涂图能过，但**半写实的女性脸/清丽面孔更容易踩线**（实测同一批图里陆砚男性脸全过、阿岚女性脸的双人镜稳定被拦，与调不调亮无关）。**解法＝该镜重出一版、提示词首句加重"明显厚涂手绘笔触、CG插画、压低照片级写实与皮肤毛孔细节、绝非真人照片"，构图/人物/轴线不变即过**（实例 c11→c11b）。故凡送 Seedance 的写实倾向人物镜（尤其女性近景），可**预判先出厚涂版**再喂视频，别等被拦才返工。
- 模型ID示例：`doubao-seedance-2-0-260128`。

## 服务三：豆包 TTS 语音合成

- **接口**：`POST https://openspeech.bytedance.com/api/v1/tts`，鉴权 header `Authorization: Bearer;{ACCESS_TOKEN}`（注意是**分号**）。
- **请求体**：`{"app":{"appid":APPID,"token":TOKEN,"cluster":"volcano_tts"},"user":{"uid":任意},"audio":{"voice_type":音色ID,"encoding":"mp3","speed_ratio":语速,"emotion":情绪,"enable_emotion":true},"request":{"reqid":uuid,"text":台词,"text_type":"plain","operation":"query"}}`。
- **返回**：`code==3000` 成功，`data` 为 base64 音频，解码落盘为 `句ID.mp3`。
- **情绪参数**：语音制作单里的人读指令需翻译为接口枚举值——angry/sad/happy/surprise/scare/hate/annoyed/tear/novel_dialog（平和叙事）等；不支持情绪参数的音色靠语速与文本标点控制。
- **停顿控制（实测2026-07）**：省略号交给模型是抽奖；改用 SSML 显式停顿——`text_type` 设 `"ssml"`，文本包 `<speak>…</speak>`，停顿处插 `<break time="700ms"/>`，毫秒级可控（虚弱攒力/重锤前蓄势必用）。SSML 与 emotion、speed_ratio 可叠加。
- **语音合成大模型2.0（v3接口，实测接通2026-07）**：
  - 接口：`POST https://openspeech.bytedance.com/api/v3/tts/unidirectional`，请求头 `X-Api-App-Id`＋`X-Api-Access-Key`（与v1同一套APPID/Token即可）＋`X-Api-Resource-Id: seed-tts-2.0`＋`X-Api-Request-Id`(uuid)。
  - 请求体：`{"user":{"uid":…},"req_params":{"text":台词,"speaker":音色ID,"audio_params":{"format":"mp3","sample_rate":24000},"additions":"{JSON字符串}"}}`；响应为流式JSON行，逐行取`data`(base64)拼接成音频。
  - **说戏指令＝`additions.context_texts`**（JSON字符串内的数组，**只第一条生效**，内容不计费）：写"用……的语气/状态/节奏说"的自然语言说戏词；`additions.model:"seed-tts-2.0-expressive"`开表现力增强档。
  - **2.0官方音色＝`_uranus_bigtts`后缀**（如 zh_female_vv_uranus_bigtts、zh_male_m191_uranus_bigtts）；v1老音色（moon/mars后缀）与seed-tts-2.0资源不匹配会报55000000。
  - **实测废弃项**：正文内联`[#指令]`/`[标签]`写法在v1、v3都会被照字念出，一律不用；逐句COT标签`<cot text=情绪>`仅声音复刻ICL2.0克隆音色支持（克隆＋标签=细粒度终极方案，官方音色用context_texts）。
  - **2.0 逐句可控参数（放 `audio_params`）**：`speech_rate`[-50,100]（0=正常、100=2倍——**注意不是 v1 的 1.0 倍率刻度**）、`pitch_rate`[-12,12]（音调）、`loudness_rate`[-50,100]（音量）；逐句微调，情感主要靠说戏词、这三项做辅助。
  - **音色混合（mix）**：V3 支持最多 **3 个音色加权混合**成一个专属音（预设音色都不够味时用）；混好的配比等同一个音色锁进音色映射表全剧复用。
  - **成功码**：v3 流式返回 `code:20000000`＝OK（音频跨多帧在 `data` 里拼接），别把它当错误中断。
  - **实测坑**：文本**开头带省略号 ＋ 极低 `loudness_rate`（如 -15）会合成成几乎无声**——去掉开头省略号、音量别压太狠（气声用 -6 左右即可）。
  - 已知特性：不同音色对说戏指令的响应度差异大，选角要实测；长文本情感会衰减——逐句合成正好规避。
- **语速**：v1 用 `speed_ratio` 浮点（1.0=正常）；2.0 用 `speech_rate`[-50,100]（0=正常）——两套刻度别混。项目应定一个全剧标准语速（经用户试听），其余档位相对浮动。

## 参考脚本（references/，《因果眼》实测实现，可改写复用）

- `gen_image_example.py`：生图（单图/多参考图/定妆/分镜底图通用）
- `gen_video_example.py`：视频（首尾帧与参考媒体双模式、提交-轮询-下载全流程；示例内提示词为旧版，表演写法以分镜技能『活人感四原则＋说戏叙述段』为准）
- `gen_voice_example.py`：TTS（逐句合成、情绪与语速参数化）
- `edit_episode_example.py`：G8剪辑（逐段规范化→concat缝合→旁白铺轨与末帧克隆撑齐→SRT字幕）
- `burn_subs_pil_example.py`：字幕烧录备选方案（ffmpeg无libass时：Pillow渲染字幕PNG＋overlay按时间叠加）
