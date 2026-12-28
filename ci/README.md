# platform-wch CI

[![CI](https://github.com/mrXena/platform-wch/actions/workflows/ci.yml/badge.svg)](https://github.com/mrXena/platform-wch/actions/workflows/ci.yml)

`ch32/compile.py` 管理 WCH EVT、目标指令集及 ABI，`ch32/*.hts` 提供板级样例。
指定 `MRX_CC_CH32` 可使用本机 WCH GCC；`--install-missing` 允许下载校验后的
工具链到框架构建缓存。`--upstream-sdk` 检查最新 EVT。仅编译对象，不链接固件。

## 选择验证目标

| 任务 | 入口 | 检查重点 |
|---|---|---|
| `ch32v003` | [V003](ch32/ch32v003.hts) | `CH32V00X`、`rv32ec`、`ilp32e` |
| `ch32v203` | [V203](ch32/ch32v203.hts) | `CH32V20X`、`rv32imac`、`ilp32` |
| `ch32v307` | [V307](ch32/ch32v307.hts) | `CH32V30X`、`rv32imafc`、`ilp32f` |

表中为基础指令集。[compile.py](ch32/compile.py) 还会加入 `_zicsr_zifencei` 并将属性警告视为错误。遇到中断属性或 ABI 报错，先核对实际使用的 WCH GCC 与所选目标。

## 本地运行

从本仓库根目录执行，默认使用相邻的 `../mrX`，可用 `--mrx` 指定其他检出目录。
需要 Python 3.11+、Git、框架 `scripts/requirements.txt` 和对应的编译器。
测试读取本仓库的工作树，在独立框架快照中安装和构建，包含未提交的改动。

```bash
python ci/run.py --list
python ci/run.py --mrx ../mrX --job ch32v003 --dry-run
python ci/run.py --mrx ../mrX --job ch32v003
python ci/run.py
```

## GitHub Actions

PR：`ch32v003`。推送、手动和每日任务：`ch32v003, ch32v203, ch32v307`。
定时使用官方最新 SDK，其他运行默认固定 SDK。组织变量 `MRX_CI_REF` 应设置为包含 `ci/integration/run.py` 的 mrX 完整提交 SHA；
未设置时使用工作流固定的 [`4c4ca0c`](https://github.com/mrXena/mrX/commit/4c4ca0cd2b9dea7d80bcafb8da9dbd8ad7fb531a)。工具链和缓存见 [mrX CI](https://github.com/mrXena/mrX/blob/develop/ci/README.md)。

## 排查失败

1. 先用 `--list` 确认任务名，再通过 `--dry-run` 核对框架路径和将要执行的命令。
2. 复现远程失败时，使用日志中的框架提交、工具链版本和同一任务。工作树包含本地修改，必要时同时核对两个仓库的 `git status`。
3. 如果只有每日检查失败，比较该次运行与普通推送使用的依赖版本。保留首条编译或测试错误及其上下文。

返回[仓库首页](../README.md)。
