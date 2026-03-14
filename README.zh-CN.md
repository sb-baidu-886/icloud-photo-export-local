# icloud-photo-export-local

[![CI](https://img.shields.io/github/actions/workflow/status/sb-baidu-886/icloud-photo-export-local/ci.yml?branch=main&label=ci)](https://github.com/sb-baidu-886/icloud-photo-export-local/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/sb-baidu-886/icloud-photo-export-local?display_name=tag)](https://github.com/sb-baidu-886/icloud-photo-export-local/releases)
[![License](https://img.shields.io/github/license/sb-baidu-886/icloud-photo-export-local)](LICENSE)

一个本地优先的工具集合，用来在 macOS 上把 Apple Photos / iCloud Photos 中的原图和原视频导出到本机。

[English README](README.md) | [隐私说明](PRIVACY.md) | [Release Notes](https://github.com/sb-baidu-886/icloud-photo-export-local/releases) | [MIT 许可证](LICENSE)

## 为什么要做这个项目

Apple 给了用户不错的图形界面，但没有提供一个官方的一键 CLI，来做“可控、可续跑、完全本地”的照片导出。这个项目补上这一块，同时明确不依赖：

- 私有 iCloud API
- 网页爬取
- 无头浏览器自动化
- 远程云端同步服务

整个流程都发生在本机，操作的是当前这台 Mac 上当前 `Photos` 照片库。

## 你会得到什么

- 一个 Python CLI，用于相册导出、分批导出和整库快照导出
- 一个给 Codex 和 Claude Code 使用的本地 stdio MCP server
- 一套给 Codex 和 Claude Code 使用的 Skill / 命令资产
- CLI、MCP、集成方式的中英双语文档

## 先选使用方式

| 方式 | 适合谁 | 主要入口 |
| --- | --- | --- |
| Python CLI | 想直接在终端里用、想要交互式向导、想自己控制导出流程 | `icloud-photo-export-local` |
| MCP server | 想让 Codex 或 Claude Code 帮你查相册、规划导出、触发导出 | `icloud-photo-export-local-mcp` |
| Skills / commands | 想让代理天然理解这套安全工作流，并获得快捷命令 | `skills/codex/` 与 `skills/claude-code/` |

## 快速安装

### 只装 CLI

```bash
sh scripts/install.sh
icloud-photo-export-local doctor
icloud-photo-export-local
```

### 安装 Codex 集成

```bash
sh scripts/setup-codex.sh
```

### 安装 Claude Code 集成

```bash
sh scripts/setup-claude-code.sh
```

### 全部一起装

```bash
sh scripts/setup-all.sh
```

## 常见工作流

### 先检查本机环境

```bash
icloud-photo-export-local doctor
```

### 找相册

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

### 导出单个相册

```bash
icloud-photo-export-local albums export --album "2025-01"
```

### 分批可续跑导出

```bash
icloud-photo-export-local albums export --album "2025-01" --batch-size 100
icloud-photo-export-local library export --batch-size 250
```

## 为什么别人可以更放心地用

- 默认就是本地优先
- 工具本身不做 iCloud 直接登录
- 没有内置遥测或分析
- 不会把照片或媒体元数据上传到远端
- 依赖的是本机 macOS `Photos` 自动化路径，而不是不透明的云端接口

完整隐私模型见 [PRIVACY.md](PRIVACY.md)。

## 兼容性

- 仅支持 macOS
- 必须有本机 `Photos`
- 目标 iCloud 账号必须已经登录在 `Photos` 中
- 需要给运行命令的终端或应用授权，让它可以控制 `Photos`

如果启用了“优化 Mac 储存空间”，导出时 `Photos` 可能需要先把原件从 iCloud 拉回本机。

## 文档导航

### 从这里开始

- [Python CLI 文档](docs/python-cli/README.zh-CN.md)
- [Python CLI 文档，English](docs/python-cli/README.md)
- [MCP 文档](docs/mcp/README.zh-CN.md)
- [MCP 文档，English](docs/mcp/README.md)
- [集成文档](docs/integrations/README.zh-CN.md)
- [集成文档，English](docs/integrations/README.md)

### 仓库里的集成资产

- [Codex skill](skills/codex/icloud-photo-export-local/SKILL.md)
- [Claude Code skill](skills/claude-code/skills/icloud-photo-export-local/SKILL.md)
- [Claude Code command pack](skills/claude-code/commands/icloud-photo-export-local)

## 代理集成

本地 MCP server 提供这些工具：

- `doctor`
- `albums_list`
- `plan_album_export`
- `export_album`
- `plan_library_export`
- `export_library`

手动注册方式：

```bash
codex mcp add icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
claude mcp add --scope user icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
```

Claude Code 命令快捷入口包括：

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`

## 开发

运行测试：

```bash
python3 -m unittest discover -s tests
```

从源码安装：

```bash
python3 -m pip install .
```
