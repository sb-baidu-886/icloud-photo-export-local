# icloud-photo-export-local

一个本地优先的工具集合，用来在 macOS 上把 Apple Photos / iCloud Photos 中的原图和原视频导出到本机。

[English README](README.md) | [隐私说明](PRIVACY.md) | [MIT 许可证](LICENSE)

## 这个仓库现在包含什么

它已经不只是一个单脚本，而是三种可用形态：

1. 一个 Python CLI，用于本地相册导出、分批导出和整库快照导出
2. 一个本地 stdio MCP server，可供 Codex 和 Claude Code 调用
3. 一套给 Codex 和 Claude Code 用的 Skill / 命令包资产

这三种形态都共享同一条底层路径：操作当前这台 Mac 上当前 `Photos` 照片库。

## 为什么要做这个

Apple 给了用户不错的图形界面，但没有提供一个官方的一键 CLI，来做“可控、可续跑、可审计”的本地导出。这个项目的定位，就是补上这一块，同时坚持：

- 不用私有 iCloud API
- 不做网页爬取
- 不依赖无头浏览器
- 不引入远程云端同步服务

这样项目更容易让别人看懂，也更适合个人备份、迁移、搬家这类场景。

## 兼容性

- 仅支持 macOS
- 必须有本机 `Photos`
- 目标 iCloud 账号必须已经登录在 `Photos` 中
- 需要给运行命令的终端或应用授权，让它可以控制 `Photos`

如果开启了“优化 Mac 储存空间”，导出时 `Photos` 可能要先把原件从 iCloud 下载回来。

## 快速开始

### 只安装 Python CLI

```bash
sh scripts/install.sh
icloud-photo-export-local doctor
icloud-photo-export-local
```

### 安装 Codex 集成

```bash
sh scripts/setup-codex.sh
```

这个脚本会安装：

- CLI
- 本地 MCP server
- Codex skill
- Codex MCP 注册

### 安装 Claude Code 集成

```bash
sh scripts/setup-claude-code.sh
```

这个脚本会安装：

- CLI
- 本地 MCP server
- Claude skill
- Claude 命令包
- Claude MCP 注册

### Codex 和 Claude Code 一起装

```bash
sh scripts/setup-all.sh
```

## Python CLI 亮点

- 默认就是交互式向导
- `doctor` 环境检查
- 相册枚举与过滤
- 单相册导出
- 可续跑的相册分批导出
- 可续跑的整库快照导出
- 自动推荐输出路径，包括外置硬盘

示例命令：

```bash
icloud-photo-export-local doctor
icloud-photo-export-local albums list --match 2025
icloud-photo-export-local albums export --album "2025-01"
icloud-photo-export-local albums export --album "2025-01" --batch-size 100
icloud-photo-export-local library export --batch-size 250
```

完整 CLI 文档：

- [docs/python-cli/README.md](docs/python-cli/README.md)
- [docs/python-cli/README.zh-CN.md](docs/python-cli/README.zh-CN.md)

## MCP server 亮点

本地 MCP 命令是：

```bash
icloud-photo-export-local-mcp
```

它提供这些工具：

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

完整 MCP 文档：

- [docs/mcp/README.md](docs/mcp/README.md)
- [docs/mcp/README.zh-CN.md](docs/mcp/README.zh-CN.md)

## Skills 与集成

仓库中包含：

- `skills/codex/` 下的 Codex skill 包
- `skills/claude-code/skills/` 下的 Claude skill
- `skills/claude-code/commands/` 下的 Claude 命令包

Claude 命令包提供这些快捷入口：

- `/icloud-photo-export-local:doctor`
- `/icloud-photo-export-local:list-albums`
- `/icloud-photo-export-local:export-album`
- `/icloud-photo-export-local:library-snapshot`

完整集成文档：

- [docs/integrations/README.md](docs/integrations/README.md)
- [docs/integrations/README.zh-CN.md](docs/integrations/README.zh-CN.md)

## 安全与隐私

- 这个工具操作的是当前这台 Mac 上当前打开的 Photos 照片库
- 它不会直接登录 iCloud 网页
- 它不包含内置遥测或分析
- 它不会把照片或媒体元数据上传到远端服务

完整隐私模型见 [PRIVACY.md](PRIVACY.md)。

## 开发

运行测试：

```bash
python3 -m unittest discover -s tests
```

从源码安装：

```bash
python3 -m pip install .
```
