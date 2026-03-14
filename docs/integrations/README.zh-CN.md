# 集成与 Skills

这个仓库同时提供 Codex 和 Claude Code 的集成资产。

## 包含哪些内容

### Codex

- 本地 MCP server 接入方式
- Codex skill 包

源码位置：

- `skills/codex/icloud-photo-export-local/SKILL.md`
- `skills/codex/icloud-photo-export-local/agents/openai.yaml`

### Claude Code

- 本地 MCP server 接入方式
- Claude skill
- Claude 命令包

源码位置：

- `skills/claude-code/skills/icloud-photo-export-local/SKILL.md`
- `skills/claude-code/commands/icloud-photo-export-local/*.md`

## 快速安装

### Codex

```bash
sh scripts/setup-codex.sh
```

这个脚本会：

- 把 CLI 和 MCP 命令安装到 `~/.local`
- 把 Codex skill 复制到 `~/.codex/skills/icloud-photo-export-local`
- 用 `codex mcp add` 注册本地 MCP server

### Claude Code

```bash
sh scripts/setup-claude-code.sh
```

这个脚本会：

- 把 CLI 和 MCP 命令安装到 `~/.local`
- 把 Claude skill 复制到 `~/.claude/skills/icloud-photo-export-local`
- 把 Claude 命令包复制到 `~/.claude/commands/icloud-photo-export-local`
- 用 `claude mcp add --scope user` 注册本地 MCP server

### 两边一起

```bash
sh scripts/setup-all.sh
```

## Claude 命令包

Claude 命令包会提供这些快捷入口：

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`

这些命令本质上都是对本地 CLI 工作流的薄封装。

## Skill 的作用

这些 skill 的目的，是让代理知道怎样更安全地使用这个项目：

- 先跑 `doctor`
- 不要先假设相册名，先列出相册
- 大型导出先做 dry-run 或 plan
- 空间不足时优先分批导出
- 记得提醒 `Optimize Mac Storage` 的影响

## 手动安装

如果你不想用安装脚本，也可以手动复制 skill 目录，然后手动注册 MCP server：

- Codex: `codex mcp add icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp`
- Claude Code: `claude mcp add --scope user icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp`

## 相关文档

- [项目总览](../../README.zh-CN.md)
- [Python CLI 说明](../python-cli/README.zh-CN.md)
- [MCP 说明](../mcp/README.zh-CN.md)
