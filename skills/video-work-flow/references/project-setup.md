# 在视频项目中配置 Codex

## 项目级技能

把完整的 `video-work-flow` 技能目录复制到视频项目的 `.agents/skills/video-work-flow/`，包括 `SKILL.md`、`agents/`、`assets/` 和 `references/`。从视频项目根目录打开 Codex 并调用 `$video-work-flow`。接稿、A/V 表和分镜可直接使用。

## 剪映时间线读取

1. 准备 Windows、剪映专业版、64 位 Python 3.11+ 和 `uv`。在本机工具目录内执行以下命令，创建 MCP 所需的虚拟环境。提交号对应本配置核对过的入口和工具。

   ```powershell
   git clone https://github.com/jedliuai/jianying-mcp.git
   Set-Location jianying-mcp
   git checkout --detach 38a293468ba6a09229551a3b0fe67fc5cf81db92
   uv sync --frozen
   ```

2. 将[配置模板](../assets/codex-config.toml)放到视频项目的 `.codex/config.toml`。已有该文件时，合并 `mcp_servers.jianying-local` 配置并保留其他设置。如果同名配置已存在，在原表里更新字段，确保每个表只出现一次。填写以下本机绝对路径。

   | 字段 | 填写内容 |
   | --- | --- |
   | `command` | MCP 工具目录的 `.venv\Scripts\python.exe` |
   | `args` | MCP 工具目录的 `run_mcp.py`，保留数组格式 |
   | `JIANYING_INSTALL_DIR` | 本机含 `videoeditor.dll` 的剪映版本目录 |
   | `JIANYING_DRAFT_ROOT` | 所用草稿目录的直接上一级，见下文 |

   如果草稿文件直接在 `<项目>/剪映工程/`，把 `JIANYING_DRAFT_ROOT` 指向项目根目录，草稿名填 `剪映工程`。如果文件在 `<项目>/剪映工程/<草稿名>/`，把它指向 `<项目>/剪映工程/`，草稿名填实际子目录名。始终读取本项目的同一份草稿。

3. 在 Codex 中信任视频项目并重开会话。用 `jianying_doctor` 核对剪映安装目录和草稿根目录，用 `list_jianying_drafts` 找到草稿，再用 `inspect_jianying_draft`（`include_segments=true`）读轨道、实例和工程时间。以同一份草稿的原生数据或剪映界面补核素材路径、素材入出点和播放速度。读取受阻时记录缺失字段或失败步骤。

MCP 配置放在项目里，从项目加载。Windows 路径由各机器填写，模板使用 TOML 单引号保留反斜杠。配置只启用环境检查、草稿列表和时间线读取。

[Codex 项目配置](https://developers.openai.com/codex/config-basic) · [Codex 技能发现路径](https://developers.openai.com/codex/skills) · [剪映 MCP 对应版本](https://github.com/jedliuai/jianying-mcp/tree/38a293468ba6a09229551a3b0fe67fc5cf81db92)

## 剪映操作和素材检查

建稿、替换、播放、保存重开和导出用本机剪映界面。需要代理操作界面且宿主支持 Windows Computer Use 时，使用宿主提供的桌面控制能力。逐帧解码和 4K60 核验可用 `ffmpeg` 与 `ffprobe`，使用前检查 `ffmpeg -version` 和 `ffprobe -version`。外部动效按镜头选择工具，需要可调参数的代码动效时可用 Remotion。
