# platform-wch 文档

先按 CH32 型号选择 EVT 头文件，再核对指令集、ABI 和中断入口。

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
