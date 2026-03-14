# Python CLI 说明

`icloud-photo-export-local` 是一个本地优先的 macOS 命令行工具，用来把 Apple Photos / iCloud Photos 中的原图和原视频导出到本机。

## 适合什么场景

适合以下需求：

- 想直接在终端里使用
- 希望有一个交互式向导
- 想按相册做可续跑导出
- 想把整库做成本地快照
- 不想依赖私有 iCloud API 或网页爬取

## 使用前提

- macOS
- 本机有 `Photos`
- 目标 iCloud 账号已经登录到这台 Mac 的 `Photos`
- 运行终端已经获得控制 `Photos` 的权限

## 安装

### 无依赖安装

```bash
sh scripts/install.sh
```

默认会安装：

- `~/.local/bin/icloud-photo-export-local`
- `~/.local/bin/icloud-photo-export-local-mcp`

### 指定安装前缀

```bash
PREFIX="$HOME/.local" sh scripts/install.sh
```

### 通过 pip 安装

```bash
python3 -m pip install .
```

## 默认使用流程

### 1. 先做环境检查

```bash
icloud-photo-export-local doctor
```

### 2. 列出相册

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

### 3. 运行交互式向导

```bash
icloud-photo-export-local
```

向导会帮你完成：

- 环境体检
- 选择导出源：相册或全库
- 选择整批导出还是分批导出
- 推荐输出目录
- 选择 dry-run 或真实导出

## 常见命令

### 导出单个相册

```bash
icloud-photo-export-local albums export --album "2025-01"
```

### 导出到自定义目录

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --out ~/Pictures/iCloud\ Exports/Albums/2025-01
```

### 分批导出相册

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --batch-size 100
```

### 先做 dry-run

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --batch-size 100 \
  --dry-run
```

### 导出整个照片库

```bash
icloud-photo-export-local library export
```

### 分批导出整个照片库

```bash
icloud-photo-export-local library export --batch-size 250
```

### 只检查前 N 项做 dry-run

```bash
icloud-photo-export-local library export --limit 100 --dry-run
```

## 断点续跑机制

可续跑模式会在输出目录写入本地 manifest：

```text
.icloud-photo-export-local-manifest.json
```

manifest 会记录：

- 当前导出模式
- 已完成的媒体项 ID
- 已完成的年月分桶

如果任务中断，使用同样的命令和同样的输出目录再次运行即可，工具会自动跳过已经完成的内容。

## 输出目录结构

全库导出默认按 `年/月` 分目录：

```text
Library Snapshot 2026-03-14/
  2024/
    12/
  2025/
    01/
  unknown-date/
```

相册的分批导出也会使用同样的年月分桶方式。

## 安全提醒

- 如果启用了“优化 Mac 储存空间”，导出前 `Photos` 可能需要先从 iCloud 拉回原件
- 全库导出通常需要大量磁盘空间
- 大型导出更适合写到外置硬盘
- 这个工具不会删除 iCloud 或 Photos 里的内容

## 相关文档

- [项目总览](../../README.zh-CN.md)
- [MCP 说明](../mcp/README.zh-CN.md)
- [集成说明](../integrations/README.zh-CN.md)
