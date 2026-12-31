# platform-wch 文档

先按 CH32 型号选择 EVT 头文件，再核对指令集、ABI 和中断入口。

## 从哪里开始

| 任务 | 阅读入口 |
|---|---|
| 选择 EVT、配置中断入口和系统节拍 | [核心特性](../README.md#核心特性) · [快速开始](../README.md#快速开始) |
| 核对 GPIO 复用、DMA 与串口配置 | [使用说明](../README.md#外设指南) · [常见问题](../README.md#常见问题) |
| 复现 `ch32v003` 任务 | [板级样例](../ci/ch32/ch32v003.hts) · [测试矩阵](../ci/README.md#测试矩阵) · [本地运行](../ci/README.md#本地运行指南) |

## 包与接入指南

| 包名 | 包目录 | 安装后的说明 |
|---|---|---|
| [wch,ch32](../ch32/README.md) | `ch32` | `platform/README.md` |

## 安装与验证

在 mrX 根目录执行。示例使用 `main`，可复现构建请将它替换为完整提交 SHA。

```bash
python scripts package install https://github.com/mrXena/platform-wch.git --ref main --path ch32
python scripts package status wch,ch32 --check
```

从源码仓库运行测试，参见 [CI 说明](../ci/README.md)。更多命令见 [mrX 包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md)。
