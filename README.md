# platform-wch

<p align="left">
  <a href="https://github.com/mrXena/platform-wch/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-wch/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-wch/actions/workflows/ci.yml"><img src="https://github.com/mrXena/platform-wch/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

简体中文 | [English](README_en.md)

面向 WCH CH32 RISC-V 芯片的 [mrX](https://github.com/mrXena/mrX) 平台包。在同一套驱动接口下，通过 Kconfig 选择 EVT 系列，使用 HardTree 描述封装实际引出的引脚和外设。

[支持范围](#支持范围) · [快速开始](#快速开始) · [外设指南](#外设指南) · [常见问题](#常见问题) · [本地验证与持续集成](#本地验证与持续集成)

## 架构概览

```text
Application -> mrX kernel / driver APIs
                      |
             ch32/platform/
             |-- port/       mr_port_*
             `-- drivers/    HardTree -> peripheral instances
                      |
             WCH EVT + QingKe core
```

## 目录结构

```text
platform-wch/
├── ch32/
│   ├── package.toml       # 安装清单
│   ├── README.md          # 随包安装的移植手册
│   ├── include/platform/  # Kconfig + mr_platform.h
│   └── platform/          # platform.c + port/ + drivers/
├── documents/             # 文档目录
├── ci/ch32/               # SDK 编译脚本与板级样例
└── ci/run.py              # 本地测试入口
```

## 支持范围

| 模块       | WCH CH32                                                     |
|------------|--------------------------------------------------------------|
| SDK 选项   | CH32V00x、VM00X、V10x、V20x、V205、V30x、V4x7                |
| 时钟与中断 | SysTick、临界区、快速中断、诊断输出                          |
| 片上外设   | GPIO / EXTI、UART、I2C、SPI、ADC、DAC、DMA、定时器、PWM      |
| 型号相关   | Flash、Ethernet、IWDG / WWDG 等能力取决于具体芯片及 EVT 版本 |

具体可用资源由芯片型号、封装、SDK 和板级接线决定。可从这些编译样例开始：[ch32v003](ci/ch32/ch32v003.hts) · [ch32v203](ci/ch32/ch32v203.hts) · [ch32v307](ci/ch32/ch32v307.hts)

## 快速开始

### 1. 安装平台包

准备 Python 3.11+、Git 和板级工程。在 mrX `develop` 根目录执行。一个工程只能安装一个平台，切换前先卸载原平台。

```bash
python -m pip install -r scripts/requirements.txt
python scripts package install https://github.com/mrXena/platform-wch.git --ref main --path ch32
python scripts package status wch,ch32 --check
python scripts kconfig
```

安装后可离线查阅 `platform/README.md`。团队工程可将以下依赖合并到 `packages.toml`，用已验证的提交 ID 替换 `main`，再执行 `python scripts package sync`。

```toml
[packages]
"wch,ch32" = { git = "https://github.com/mrXena/platform-wch.git", path = "ch32", ref = "main" }
```

### 2. 配置工程与资源归属

1. 在 `WCH EVT SDK family` 选择与工程匹配的系列。CH32V003 选 `MR_USE_CH32V00X`，CH32V002/004/005/006/007 选 `MR_USE_CH32VM00X`。CH32V203CCT6 使用 V205 SDK，不能只按型号前缀判断。
2. 保留 EVT 启动文件、`SystemInit`、型号宏及 `-march` / `-mabi`。加入 Core、Peripheral/inc 和 `system_ch32*.h` 所在目录。用 `exist-mask` 限定端口实际可用的引脚。
3. `SystemInit` 完成后初始化诊断通道，再调用 `mr_user_init()`。平台接管 `SysTick_Handler`，请移除工程中重复的处理函数。

### 3. 描述外设并构建

下面是 [ch32v003.hts](ci/ch32/ch32v003.hts) 中的 GPIO 节点。启用 `MR_USE_DRIVER_GPIO` 后，将节点加入 `board.hts` 的根节点内，按板级资源调整端口、掩码或回调。

```dts
gpio_d: gpio-d {
    compatible = "wch,ch32-gpio";
    status = "early";
    wch,gpiox = GPIOD;
    wch,clock-mask = RCC_IOPDEN;
    wch,port-source = <3>;
    exist-mask = <0x64>;
    wch,exti-mask = <0x04>;
};
```

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

把 `include/` 加入搜索路径，将框架和安装后 `platform/` 下的源码纳入同一工程。使用 GNU ld 时，对实际链接脚本执行 `python scripts sections -i <脚本路径>`，保留原有内存布局。

## 外设指南

[WCH CH32 平台手册](ch32/README.md)列出了各外设的 HardTree 属性、资源占用和使用限制。

[GPIO](ch32/README.md#gpio) · [UART](ch32/README.md#uart) · [SPI 与 I2C](ch32/README.md#spi-与-i2c) · [定时器与模拟外设](ch32/README.md#定时器与模拟外设) · [DMA 与 Flash](ch32/README.md#dma-与-flash) · [Ethernet](ch32/README.md#ethernet) · [IWDG 和 WWDG](ch32/README.md#iwdg-和-wwdg)

## 常见问题

- `WCH-Interrupt-fast` 属性报错：核对 WCH GCC 版本与目标 ABI；本地 CI 可通过 `MRX_CC_CH32` 指定编译器。
- 运行后延时异常：EVT 的 `Delay_Us`、`Delay_Ms` 会重配 SysTick。启动 mrX 后改用框架延时接口，并核对 `SystemCoreClock`。
- 切换平台前执行 `python scripts package uninstall wch,ch32`，并同步更新工程的依赖声明。

## 本地验证与持续集成

使用 WCH RISC-V GCC 检查上述板级样例和平台源码能否与 SDK 一起编译。CI 只编译目标文件，固件链接、下载和实板运行需在应用工程验证。

在本仓库根目录执行。假设已将 mrX 的 `develop` 分支检出到相邻的 `../mrX`，并安装所需工具链：

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job ch32v003
```

## 文档导航

- [包与接入文档](documents/README.md)
- [WCH CH32 · 平台手册](ch32/README.md) · [Kconfig](ch32/include/platform/Kconfig) · [package.toml](ch32/package.toml)
- [mrX · 工程接入](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [平台移植契约](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md)
- [测试矩阵与工具链](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-wch/actions/workflows/ci.yml)

## 许可证

[Apache-2.0](LICENSE)
