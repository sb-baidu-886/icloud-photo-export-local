# icloud-photo-export-local

一个本地优先的 macOS 命令行工具，用来把 Apple Photos / iCloud Photos 里的原图和原视频导出到你自己的电脑。

[English README](README.md) | [隐私说明](PRIVACY.md) | [MIT 许可证](LICENSE)

## 项目定位

这个工具解决的是一个很具体的问题：

- 你已经在 Mac 上登录了自己的 iCloud Photos
- 你想按相册导出，或者把整个照片库完整搬下来
- 你不想依赖网页手工下载
- 你希望导出可以断点续跑
- 你希望工具足够透明，别人也能放心使用

它不调用私有 iCloud API，也不做网页爬取，而是通过 macOS `照片/Photos` 应用自带的自动化接口来完成导出。

## 核心特性

- 默认就是交互式向导
- `doctor` 环境检查
- `albums list` 相册枚举
- 单相册导出
- 分批相册导出
- 全库快照导出
- 断点续跑
- 自动推荐导出路径
- 无内置遥测、无分析、无远程上传

## 它是怎么工作的

整个流程都发生在本机：

1. 工具通过 AppleScript / JXA 调用本机 `Photos`
2. 读取当前照片库中的相册名或媒体元数据
3. 把原始文件导出到你指定的目录
4. 如果是可续跑模式，会在输出目录里写一个本地 manifest

也就是说：

- 不会直接登录 iCloud 网页
- 不会把照片元数据上传到远端
- 不会偷偷跑网络同步服务

## 适用条件

- 仅支持 macOS
- 必须有本机 `Photos`
- 目标 iCloud 账号必须已经登录在这台 Mac 的 `Photos` 里
- 第一次使用时，需要 macOS Automation 授权
- 建议第一次先运行 `icloud-photo-export-local doctor`

## 安装

### 推荐方式：无依赖安装

```bash
sh scripts/install.sh
```

默认会安装到：

```bash
~/.local/bin/icloud-photo-export-local
```

### 指定安装前缀

```bash
PREFIX=/tmp/icloud-photo-export-demo sh scripts/install.sh
```

### 可选：用 pip 安装

如果你的 Python 环境已经带了 `setuptools`，也可以：

```bash
python3 -m pip install .
```

## 快速开始

### 1. 直接运行向导

```bash
icloud-photo-export-local
```

默认会进入交互式向导，依次帮你做：

- 环境体检
- 选择导出源：相册 or 全库
- 选择一次性导出 or 分批导出
- 推荐导出路径
- 选择先 dry-run 还是直接执行

### 2. 手动检查环境

```bash
icloud-photo-export-local doctor
```

### 3. 查看当前相册

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match 2025
```

## 常见用法

### 导出单个相册

```bash
icloud-photo-export-local albums export --album "2025-01"
```

### 导出到自定义目录

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --out ~/Downloads/exports/2025-01
```

### 按批次导出相册

```bash
icloud-photo-export-local albums export \
  --album "2025-01" \
  --batch-size 100
```

### 只看计划，不实际导出

```bash
icloud-photo-export-local "2025-01" --dry-run
```

### 导出整个照片库快照

```bash
icloud-photo-export-local library export
```

### 分批导出整个照片库

```bash
icloud-photo-export-local library export --batch-size 250
```

### 只检查前 N 条做 dry-run

```bash
icloud-photo-export-local library export --limit 20 --dry-run
```

## 命令说明

### `wizard`

```bash
icloud-photo-export-local wizard
```

启动交互式向导。不带参数直接运行命令时，默认就是它。

### `doctor`

```bash
icloud-photo-export-local doctor
```

会检查：

- 当前平台
- macOS 版本
- `Photos` 是否存在
- Photos 的脚本字典是否存在
- `osascript` 是否可用
- 当前用户目录下可用磁盘空间
- Automation 授权提醒

### `albums list`

```bash
icloud-photo-export-local albums list
icloud-photo-export-local albums list --match travel
```

列出当前照片库里的相册名。

### `albums export`

```bash
icloud-photo-export-local albums export --album "2025-01"
```

常用参数：

- `--out <path>`：指定输出目录
- `--batch-size <n>`：本次只导出 N 个新的媒体项
- `--limit <n>`：只检查前 N 个媒体项
- `--dry-run`：只看计划，不真正导出
- `--force`：允许在已有内容的目录中导出
- `--no-open`：不自动打开 `Photos`

### `library export`

```bash
icloud-photo-export-local library export
```

常用参数：

- `--out <path>`：指定输出目录
- `--batch-size <n>`：本次只导出 N 个新的媒体项
- `--limit <n>`：只检查前 N 个媒体项
- `--dry-run`：只看计划，不真正导出
- `--force`：允许在已有内容但没有 manifest 的目录中开始导出
- `--json`：输出机器可读的 JSON 摘要
- `--no-open`：不自动打开 `Photos`

## 断点续跑

可续跑模式会在输出目录里生成：

```bash
.icloud-photo-export-local-manifest.json
```

这个 manifest 会记录：

- 导出模式
- 已完成的媒体项 ID
- 已完成的年月分桶

下次使用相同命令和相同输出目录时，工具会自动跳过已经完成的内容。

## 输出目录结构

全库导出默认会按 `年/月` 分目录：

```text
Library Snapshot 2026-03-14/
  2024/
    12/
  2025/
    01/
  unknown-date/
```

相册的分批导出也会采用 `年/月` 分桶，避免文件名冲突。

## 安全与注意事项

- 这个工具操作的是当前这台 Mac 上当前照片库的内容
- 如果开启了“优化 Mac 储存空间”，导出时 `Photos` 可能要先从 iCloud 下载原件
- 全库导出很占空间，建议优先导出到外置硬盘
- 向导会推荐路径，但你还是应该在真正开始前确认一次
- 不要把导出的照片目录和 manifest 提交到 Git 仓库

## 隐私

这个项目是本地优先的，设计目标就是“可检查、可理解、可放心使用”。  
详细说明见 [PRIVACY.md](PRIVACY.md)。

简版结论：

- 没有内置联网请求
- 没有遥测
- 没有分析上报
- 没有远程上传

## 常见问题

### 工具不能控制 Photos

检查：

- `系统设置 > 隐私与安全性 > 自动化`
- 你使用的终端是否已被允许控制 `Photos`

### `doctor` 提示磁盘空间不足

先换一个空间更大的目标目录，最好是外置硬盘，再开始全库导出。

### 导出很慢

如果开启了“优化 Mac 储存空间”，很多原件可能需要先从 iCloud 下载到本机，再导出。

### 上一次中断了怎么办

用相同命令和相同输出目录重新运行。如果 manifest 还在，工具会继续跳过已完成部分。

## 开发

运行测试：

```bash
python3 -m unittest discover -s tests
```

## 许可证

MIT，见 [LICENSE](LICENSE)。
