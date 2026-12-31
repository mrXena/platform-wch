# platform-wch 文档

先按 CH32 型号选择 EVT 头文件，再核对指令集、ABI 和中断入口。

## 从哪里开始

| 任务 | 阅读入口 |
|:---|:---|
| 从零接入 CH32 平台、选择 EVT 系列与配置中断入口 | [核心特性](../README.md#核心特性) · [快速开始](../README.md#快速开始) |
| 核对各外设 HardTree 属性、复用与限制 | [WCH CH32 平台手册](../ch32/README.md) · [常见问题](../README.md#常见问题) |
| 复现 `ch32v003` 编译验证 | [板级样例](../ci/ch32/ch32v003.hts) · [测试矩阵](../ci/README.md#测试矩阵) · [本地运行](../ci/README.md#本地运行指南) |

## 包与接入指南

| 包名 | 包目录 | 安装后的说明 |
|:---|:---|:---|
| [wch,ch32](../ch32/README.md) | `ch32` | `platform/README.md` |

## 安装与验证

在 `mrX/` 根目录执行。示例使用 `main`，可复现构建请替换为完整提交 SHA。

```bash
python scripts package install https://github.com/mrXena/platform-wch.git --ref main --path ch32
python scripts package status wch,ch32 --check
```

从源码仓库运行测试参见 [CI 说明](../ci/README.md)。更多命令见 [mrX 包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md)。
