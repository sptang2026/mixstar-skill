# Mixstar Skill — 电影同框照 Agent Skill

把你上传的人像自然融入经典电影或剧集场景，与主演或经核实的小众配角同框合影。

纯独立 Agent Skill，直接调用你当前 Agent（Codex、Claude Code、Antigravity、Cursor 等）自带的推理、检索和生图能力，无需注册登录、无需配置后端数据库，也不依赖任何第三方网站接口。

## 能做什么

- **分步引导出片**：上传照片 → 选电影（内置 6 部经典快捷入口，也支持任意电影/剧集）→ 选同框角色（兼顾主角与小众配角）→ 选真实剧情场景或开盲盒 → 设置比例、清晰度与数量（1–3 张）→ 生成同框照。
- **反幻觉事实核验**：自动核对影片版本、演员与角色对应关系及真实出场情节，拒绝乱编跨片客串；原创互动会明确标注。
- **全套续作能力**：
  - **重拍（Retake）**：复用原提示词与原始人像重新抽一张。
  - **局部修改（Refine）**：基于已出成片定向调整光线、表情或细节，保持人物与服装连贯。
  - **三视角服装设定图（Sheet）**：结合成片服装与原始人像，生成正面、侧面、背面 3 张独立 9:16 全身设定图。
- **零侵入适配**：自动识别你当前 Agent 可用的图像生成/编辑工具，不绑定特定厂商模型；若当前环境暂未接入生图工具，也会完整产出可用的提示词计划。

## 快速安装

### 方式一：命令行一键安装（推荐）

```bash
npx skills add sptang2026/mixstar-skill
```

### 方式二：手动克隆到你的 Agent Skills 目录

按你使用的工具选择对应目录：

```bash
# 通用 Agent 目录（Codex / 通用 CLI）
git clone https://github.com/sptang2026/mixstar-skill.git ~/.agents/skills/mixstar

# Claude Code
git clone https://github.com/sptang2026/mixstar-skill.git ~/.claude/skills/mixstar

# Google Antigravity
git clone https://github.com/sptang2026/mixstar-skill.git ~/.gemini/config/skills/mixstar
```

## 怎么用

安装完成后，在对话中附上你的人像照片（或给出本地图片路径），直接说：

- `用 $mixstar 根据我的照片做一张电影同框照`
- `用这张照片，我想进《教父》1972，和迈克尔同框，给我几个真实场景选一下`
- `用这张图全盲盒生成 2 张 16:9 电影穿越照`
- 出图后继续追问：`第 2 张改成夜景` / `用第 1 张的衣服生成三视角服装设定图`

## 使用前提

- 你所使用的 Agent 需要能读取本地或聊天图片；直接出图需要当前环境已启用支持**参考图输入**的生图/修图工具或 MCP。
- 可选辅助脚本 `scripts/build_plan.py` 仅使用 Python 3 标准库（不联网、不读密钥），无 Python 环境也可直接按 `SKILL.md` 执行。

## 目录结构

```text
mixstar-skill/
├── SKILL.md                      # Skill 主入口与完整交互流程
├── agents/
│   └── openai.yaml               # Codex / OpenAI Agent 界面元数据
├── references/
│   ├── cinema-workflow.md        # 选片、配角核验与场景菜单规范
│   ├── image-adapter.md          # 多宿主图像工具适配与传图规则
│   ├── prompt-rules.md           # 提示词规范与计划脚本字段说明
│   └── examples.md               # 典型对话与边界情况示例
├── scripts/
│   └── build_plan.py             # 可选标准库计划构建脚本（纯离线）
├── README.md
└── LICENSE
```

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。
