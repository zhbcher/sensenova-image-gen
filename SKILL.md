---
name: sensenova-image-gen
description: 商汤生图 — 使用 SenseNova U1 Fast 模型生成图像。当用户需要 AI 生成图片、画图、插图、海报、头像，或明确提到"生图""画一张""生成图像""商汤生图""SenseNova""U1 Fast"时触发。支持双模式：本地直接出图（Mode A）或纯 prompt 顾问（Mode C）。含 10 大类结构化 prompt 模板。
---

# 商汤生图 (SenseNova Image Generation)

使用 SenseNova U1 Fast 模型进行文生图。API 遵循标准 OpenAI Images API 协议。

**第一步必须先确定当前运行模式。**

## 运行模式

### Mode A · 本地生图

**触发条件**：`SENSENOVA_API_KEY` 已设置（环境变量或 OpenClaw 配置）。

**行为**：完整端到端——选模板 → 构造 prompt → 保存 prompt → 调用 `scripts/generate.py` → 出图落盘。

### Mode C · Prompt 顾问

**触发条件**：无 API Key（`SENSENOVA_API_KEY` 未设置）。

**行为**：退化为 prompt 撰写顾问——选模板 → 填字段 → 渲染最终 prompt → 保存到 `output/prompts/` → 告知用户如何执行。

> SenseNova 没有图片编辑 endpoint，因此无 Mode B（宿主委托）。如果用户想用其他工具出图，告知用户直接拿保存的 prompt 去执行即可。

### 模式决策表

| 条件 | 模式 | 调用脚本？ | 保存 prompt？ | 出图？ |
|------|------|-----------|-------------|--------|
| 有 `SENSENOVA_API_KEY` | **A** | ✅ `generate.py` | ✅ 自动 | ✅ 自动 |
| 无 API Key | **C** | ❌ | ✅ 必须 | ❌ |

### 模式不确定时

- 如果你判断不了是否有 Key，**直接问用户**："你配了 SenseNova 的 API Key 吗？有我就直接出图，没有我先帮你写好 prompt。"
- Mode A 调脚本失败（401 / 网络）→ 报错并降级到 Mode C。

---

## API 概览

| 项目 | 值 |
|------|-----|
| Base URL | `https://token.sensenova.cn/v1` |
| 协议 | OpenAI Images API (`POST /v1/images/generations`) |
| 模型 | `sensenova-u1-fast` |
| Prompt 上限 | 4096 token |
| 支持尺寸 | 11 种（见下方） |

### 支持尺寸（11 种）

| 尺寸 | 比例 | 推荐场景 |
|------|------|----------|
| `2048x2048` | 1:1 | 头像、方形图标、贴纸 |
| `2752x1536` | 16:9 | 横幅、PPT封面、信息图 |
| `1536x2752` | 9:16 | 手机壁纸、竖版海报 |
| `3072x1376` | 21:9 | 超宽横幅 |
| `1344x3136` | 9:21 | 极窄竖条 |
| `1664x2496` | 2:3 | 竖版卡片 |
| `2496x1664` | 3:2 | 横版卡片 |
| `1760x2368` | 3:4 | 竖版文档 |
| `2368x1760` | 4:3 | 横版文档 |
| `1824x2272` | 4:5 | 社交媒体竖图 |
| `2272x1824` | 5:4 | 社交媒体横图 |

---

## 输出目录与命名

### 默认输出路径

- **Prompt 文件**：`output/prompts/<task-slug>-<timestamp>.md`（Mode A / C 均保存）
- **图片文件**：`output/images/<task-slug>-<timestamp>.png`（仅 Mode A）

### 命名规则

- `<task-slug>`：根据任务自动提取短名称（英文小写，连字符分隔），如 `tech-poster`、`cat-avatar`
- `<timestamp>`：`YYYYMMDD-HHMMSS`

示例：
- `output/prompts/tech-architecture-poster-20260509-201530.md`
- `output/images/tech-architecture-poster-20260509-201530.png`

如果用户显式指定了 `--output` 路径，尊重用户选择。

---

## Prompt 保存规则

| 模式 | 是否保存 | 规则 |
|------|---------|------|
| Mode A | ✅ 必须 | 生成前先保存 prompt |
| Mode C | ✅ 必须 | 保存后告知用户路径和使用方式 |

通用规则：
1. 用户给的 prompt 文本，也要保存到 `output/prompts/`
2. 用户指定了 `--prompt-output` 则尊重之
3. 否则使用默认命名规则

---

## 快速开始

### 基础生成

```bash
python3 scripts/generate.py \
  --prompt "一只在太空站里喝咖啡的橘猫，数字艺术风格" \
  --size 2048x2048
```

### 使用 Prompt 文件

```bash
python3 scripts/generate.py \
  --prompt-file output/prompts/cat-space-20260509-200000.md \
  --size 2048x2048
```

---

## 模板索引

10 大类结构化 prompt 模板，放在 `references/prompts/`。按任务类型只读对应的一个模板文件，不要全读。

### 1. 海报与 Campaign (`references/prompts/poster/`)

- `brand-poster.md` — 品牌主视觉海报（产品 / 文字主张）
- `event-poster.md` — 活动 / 峰会 / 发布会海报
- `movie-poster.md` — 电影 / 剧集海报

### 2. 信息图 (`references/prompts/infographic/`)

- `dense-infographic.md` — 高密度信息图（多模块布局，左右/上下分区）
- `comparison-infographic.md` — A vs B 对比信息图
- `step-by-step-infographic.md` — 步骤教程图（编号 + 插图 + 说明）
- `kpi-dashboard.md` — KPI 仪表盘 / 年度总结图

### 3. UI 界面样机 (`references/prompts/ui-mockup/`)

- `mobile-app-screen.md` — 移动 App 界面样机
- `web-dashboard.md` — Web 管理后台 Dashboard
- `chat-interface.md` — 聊天 / 对话界面

### 4. 插画场景 (`references/prompts/illustration/`)

- `scene-concept.md` — 电影感概念大场景
- `healing-scene.md` — 治愈系日常场景
- `minimalist-mood.md` — 极简留白氛围图

### 5. 产品视觉 (`references/prompts/product/`)

- `white-background-product.md` — 纯白底电商主图
- `studio-product.md` — 影棚级商业产品图
- `exploded-view.md` — 产品爆炸视图

### 6. 头像与肖像 (`references/prompts/avatar/`)

- `professional-portrait.md` — 职业商务肖像
- `stylized-avatar.md` — 风格化头像（卡通 / 像素 / 拟物）
- `character-sheet.md` — 角色设定图

### 7. 学术图 (`references/prompts/academic/`)

- `method-pipeline.md` — 方法总览 / Pipeline 图
- `architecture-diagram.md` — 神经网络架构图
- `graphical-abstract.md` — 期刊 Graphical Abstract

### 8. 技术图 (`references/prompts/technical/`)

- `system-architecture.md` — 系统架构图
- `flowchart.md` — 流程图 / 决策图
- `sequence-diagram.md` — 时序图

### 9. 文字排版 (`references/prompts/typography/`)

- `title-poster.md` — 大字主张型海报
- `bilingual-layout.md` — 中英双语版式

### 10. 电商视觉 (`references/prompts/ecommerce/`)

- `live-commerce.md` — 直播带货截图样机
- `product-card.md` — 商品卡 / 详情页主图

---

## Prompt 编写工作流（双模式共用）

无论 Mode A / C，前 5 步共用：

1. 解析用户需求：生图目标是什么？用途是什么？
2. 匹配模板分类：参考上方模板索引，只读对应的一个 `.md`
3. 填模板字段：用户明说的直接填、有默认值的用默认、缺关键信息则精确提问
4. 选择尺寸：根据用途从 11 种尺寸中选（海报→16:9，头像→1:1，壁纸→9:16 ...）
5. 渲染最终 prompt + 保存到 `output/prompts/`

分叉：
6-A. **Mode A**：调 `scripts/generate.py --prompt-file ... --size ...` → 图片落到 `output/images/`
6-C. **Mode C**：展示保存的 prompt 给用户 + 告知如何执行（复制到 ChatGPT / 直接贴命令行）

---

## Prompt 编写要点

SenseNova U1 Fast (4096 token) 擅长结构化详细描述：

1. **描述布局结构**：明确左右、上下、网格分区。"左侧 40% 是产品图，右侧 60% 是 3 个卖点卡片"
2. **指定配色方案**：主色调 + 辅助色 + 背景。"柔和粉蓝渐变背景，白色卡片，深蓝文字"
3. **定义视觉风格**：一个短语定调。"可爱卡通风格""数字艺术""写实产品摄影""手绘水彩"
4. **列出内容清单**：需要出现的具体文字、元素、图标
5. **控制画面密度**：信息图可以密集，头像/海报适当留白

### 反模式

- ❌ "画一张好看的图" — 太模糊
- ❌ "参考某某风格" 但不描述风格特征 — SenseNova 不理解"参考"
- ❌ 中英混杂 — 统一用一种语言
- ❌ prompt 太短（<50字）— 信息密度不够

---

## 询问规则

关键信息缺失且会显著影响结果时才问。根据模板字段精确提问，不要笼统。

例如"海报模板"缺主体时：
- 海报主题是什么？（产品 / 活动 / 品牌主张？）
- 目标受众是谁？
- 要什么情绪？（科技感 / 温暖 / 高端 / 年轻活力？）

缺信息不多的用默认值直接填，不要问。

---

## Mode C 告知模板

```
✅ Prompt 已生成并保存到：output/prompts/<filename>.md

你可以这样用：
  1. 直接复制 prompt 内容丢到 ChatGPT 或支持图片生成的平台
  2. 或者配置好 SENSENOVA_API_KEY 后告诉我"出图"，我直接调接口生成
```

---

## 参考

- `references/api.md` — 完整 API 参考文档
- `references/prompts/` — 10 类结构化 prompt 模板
- `manifest.json` — 技能元数据
