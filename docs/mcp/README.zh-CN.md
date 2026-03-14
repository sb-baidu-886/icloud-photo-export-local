# MCP 服务说明

`icloud-photo-export-local-mcp` 把本机 Apple Photos 的导出能力暴露成一个 stdio MCP server，方便 Codex 和 Claude Code 调用。

## 为什么要用 MCP

适合这种场景：

- 让代理先检查本机环境
- 让代理列出相册
- 让代理先做导出计划，再决定是否开始导出
- 让代理直接触发相册导出或全库导出

它仍然是本地优先的，底层和 CLI 共用同一套 Python 逻辑与 `Photos` 自动化路径。

## 安装

先安装本地命令：

```bash
sh scripts/install.sh
```

安装后会得到：

```bash
~/.local/bin/icloud-photo-export-local-mcp
```

## 手动接入 Codex

```bash
codex mcp add icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
```

## 手动接入 Claude Code

```bash
claude mcp add --scope user icloud-photo-export-local -- ~/.local/bin/icloud-photo-export-local-mcp
```

## 一步安装脚本

- Codex: `sh scripts/setup-codex.sh`
- Claude Code: `sh scripts/setup-claude-code.sh`
- 两边一起: `sh scripts/setup-all.sh`

这些脚本会安装本地命令，并在检测到对应 CLI 时自动注册 MCP server。

## 暴露出的工具

### `doctor`

检查当前 Mac 是否适合做 Photos 自动化。

### `albums_list`

列出当前照片库中的相册名。

参数：

- `match`：可选，相册名子串过滤
- `open_photos`：可选，布尔值，默认 `true`

### `plan_album_export`

只生成单相册导出计划，不实际写文件。

参数：

- `album`：必填，相册名
- `out`：可选，输出路径
- `limit`：可选，只检查前 N 个媒体项
- `batch_size`：可选，可续跑批次大小
- `open_photos`：可选，默认 `true`

### `export_album`

执行真实的单相册导出。

参数：

- `album`：必填，相册名
- `out`：可选，输出路径
- `timeout`：可选，超时时间
- `batch_size`：可选，可续跑批次大小
- `limit`：可选，只检查前 N 个媒体项
- `force`：可选，布尔值
- `open_photos`：可选，默认 `true`

### `plan_library_export`

只生成全库导出计划，不实际写文件。

参数：

- `out`：可选，输出路径
- `limit`：可选，只检查前 N 项
- `batch_size`：可选，可续跑批次大小
- `open_photos`：可选，默认 `true`

### `export_library`

执行全库导出。

参数：

- `out`：可选，输出路径
- `timeout`：可选，超时时间
- `limit`：可选，只检查前 N 项
- `batch_size`：可选，可续跑批次大小
- `force`：可选，布尔值
- `open_photos`：可选，默认 `true`

## 运行特点

- 这是本地 stdio server，不是远程服务
- 它依赖当前 macOS 图形会话和当前 Photos 照片库
- 它不能绕过 Automation 授权弹窗
- 如果开启了“优化 Mac 储存空间”，真实导出时 `Photos` 可能要先下载原件

## 相关文档

- [项目总览](../../README.zh-CN.md)
- [Python CLI 说明](../python-cli/README.zh-CN.md)
- [集成说明](../integrations/README.zh-CN.md)
