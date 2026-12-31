# platform-wch

<p align="left">
  <a href="https://github.com/mrXena/platform-wch/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-wch/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-wch/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/mrXena/platform-wch/ci.yml?branch=main&style=flat-square&label=CI" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

简体中文 | [English](README_en.md)

**platform-wch** 是面向 WCH CH32 RISC-V 芯片的 [mrX](https://github.com/mrXena/mrX) 平台包，通过 Kconfig 选择对应的 EVT SDK 系列，并使用 HardTree 描述封装实际引出的引脚与外设。

## 架构概览

```text
  +-------------------------------------------------------------------+
  |           Your CH32 Application (EVT Startup / SystemInit)        |
  +---------------------------------+---------------------------------+
                                    | Call API / mr_user_init()
                                    v
  +-------------------------------------------------------------------+
  |                      mrX Framework Core                           |
  |              kernel / libc / drivers / fs / components            |
  +---------------------------------+---------------------------------+
                                    | mr_port_* & driver ops
                                    v
  +-------------------------------------------------------------------+
  |               platform-wch (installed to platform/)               |
  |  +--------------------------+----------------------------------+  |
  |  | port/                    | drivers/                         |  |
  |  | SysTick / IRQ / Diag     | HardTree -> peripheral instances |  |
  |  +--------------------------+----------------------------------+  |
  +---------------------------------+---------------------------------+
                                    |
                                    v
  +-------------------------------------------------------------------+
  |                    WCH EVT SDK + QingKe Core                      |
  +-------------------------------------------------------------------+
```

## 核心特性

- **多系列 EVT 适配**：同一套驱动接口覆盖 CH32V00x、VM00X、V10x、V20x、V205、V30x 与 V4x7。
- **系统端口与中断**：提供 SysTick 节拍、临界区、快速中断与诊断输出支持。
- **片上外设驱动**：覆盖 GPIO / EXTI、UART、I2C、SPI、ADC、DAC、DMA、定时器与 PWM；Flash、Ethernet、IWDG / WWDG 等能力取决于具体芯片型号与 EVT 版本。
- **封装引脚裁剪**：通过 HardTree 的 `exist-mask` 精确限定端口实际可用引脚，避免误配未引出管脚。

## 目录结构

```text
platform-wch/
├── ch32/
│   ├── package.toml       # 安装清单（包名 wch,ch32）
│   ├── README.md          # 随包安装的 CH32 移植手册（安装后为 platform/README.md）
│   ├── include/platform/  # Kconfig、mr_platform.h
│   └── platform/          # platform.c、port/ 与片上外设驱动实现 drivers/
├── documents/             # 仓库文档入口
├── ci/                    # SDK 编译脚本、板级样例与本地验证入口
└── LICENSE                # Apache-2.0 许可证
```

## 快速开始

- **前置条件**：Python 3.11+、Git、已有 WCH EVT 工程（以及 WCH RISC-V GCC 工具链）。
- **执行位置**：第 1～4 步在 **`mrX/` 根目录**执行；一个工程只能安装一个平台包，切换平台前先卸载原平台（`python scripts package uninstall <旧包名>`）。

### 1. 安装主机工具依赖

```bash
python -m pip install -r scripts/requirements.txt
```

### 2. 安装 CH32 平台包

```bash
python scripts package install https://github.com/mrXena/platform-wch.git --ref main --path ch32
```

> 团队或正式工程可将依赖写入 `packages.toml`（建议将 `main` 替换为已验证的提交 SHA），后续只需执行 `python scripts package sync`：
>
> ```toml
> [packages]
> "wch,ch32" = { git = "https://github.com/mrXena/platform-wch.git", path = "ch32", ref = "main" }
> ```

### 3. 配置 Kconfig

打开交互式配置并生成 `include/mrX/mr_config.h`：

```bash
python scripts kconfig
```

在 `WCH EVT SDK family` 菜单中选择与工程匹配的系列：

- CH32V003 选 `MR_USE_CH32V00X`。
- CH32V002/004/005/006/007 选 `MR_USE_CH32VM00X`。
- CH32V203CCT6 使用 V205 SDK，切勿仅按型号前缀判断。
- 按需启用外设驱动（如 `MR_USE_DRIVER_GPIO`）。

### 4. 描述板级外设并生成头文件

在板级 `board.hts` 根节点下添加需要由 mrX 管理的外设节点（以 [ch32v003.hts](ci/ch32/ch32v003.hts) 的 GPIOD 为例）：

```dts
gpio_d: gpio-d {
    /* 绑定 CH32 GPIO 驱动，并在早期阶段自动初始化 */
    compatible = "wch,ch32-gpio";
    status = "early";
    /* EVT 端口句柄、时钟使能掩码与 EXTI 端口源编号（D=3） */
    wch,gpiox = GPIOD;
    wch,clock-mask = RCC_IOPDEN;
    wch,port-source = <3>;
    /* 当前封装实际引出的引脚掩码与允许使用 EXTI 的引脚掩码 */
    exist-mask = <0x64>;
    wch,exti-mask = <0x04>;
};
```

编译硬件树并生成 `mr_hardgen.h`：

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

完整板级样例可参考：[ch32v003](ci/ch32/ch32v003.hts) · [ch32v203](ci/ch32/ch32v203.hts) · [ch32v307](ci/ch32/ch32v307.hts)。

### 5. 纳入应用构建与链接段

- 保留 EVT 启动文件、`SystemInit`、型号宏及 `-march` / `-mabi`；加入 `Core`、`Peripheral/inc` 和 `system_ch32*.h` 所在目录。
- 将 `<mrX>/include` 加入头文件搜索路径，把框架及安装后 `platform/` 下的 `.c` 源码加入工程直接链接（不要先打成静态库，否则注册段会被丢弃）。
- 使用 **GNU ld** 时，对工程链接脚本执行：

```bash
python scripts sections -i <linker_script>.lds
```

### 6. 在应用中启动框架

`SystemInit()` 和诊断通道初始化完成后调用一次 `mr_user_init()`：

```c
#include <mrX.h>

int main(void) {
    /* 1. 完成系统时钟与诊断串口初始化 */
    SystemInit();

    /* 2. 初始化 mrX 平台、内核服务与注册的 initcall */
    mr_user_init();

    /* 3. 进入应用主循环 */
    while (1) {
    }
}
```

> **提示**：平台已接管 `SysTick_Handler`，请移除工程中重复的处理函数。

## 常见问题

- **`WCH-Interrupt-fast` 属性报错**：核对 WCH GCC 版本与目标 ABI；本地 CI 可通过 `MRX_CC_CH32` 指定编译器。
- **运行后延时异常**：EVT 的 `Delay_Us` / `Delay_Ms` 会重配 SysTick。启动 mrX 后请改用框架延时接口，并核对 `SystemCoreClock`。
- **切换平台失败**：先执行 `python scripts package uninstall wch,ch32`，并同步更新 `packages.toml`。

## 本地验证与 CI

在本仓库根目录执行（需已将 `mrX` 检出到相邻的 `../mrX` 并安装 WCH RISC-V GCC 工具链）。CI 仅检查目标文件能否与 SDK 编译通过，完整链接与实板运行需在应用工程验证。

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job ch32v003
```

## 文档导航

| 分类 | 文档 | 说明 |
|:---|:---|:---|
| **平台手册** | [WCH CH32 平台手册](ch32/README.md) · [包文档入口](documents/README.md) | 随包安装的外设说明、属性与使用限制 |
| **外设章节** | [GPIO](ch32/README.md#gpio) · [UART](ch32/README.md#uart) · [SPI 与 I2C](ch32/README.md#spi-与-i2c) · [定时器与模拟外设](ch32/README.md#定时器与模拟外设) · [DMA 与 Flash](ch32/README.md#dma-与-flash) · [Ethernet](ch32/README.md#ethernet) · [IWDG 和 WWDG](ch32/README.md#iwdg-和-wwdg) | 各外设 HardTree 属性、资源占用与限制 |
| **配置与清单** | [Kconfig](ch32/include/platform/Kconfig) · [package.toml](ch32/package.toml) | 平台配置项与安装文件映射 |
| **mrX 框架** | [工程接入](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [包管理](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [平台移植契约](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md) | 通用接入流程、包命令与 `mr_port_*` 契约 |
| **验证与 CI** | [测试矩阵与工具链](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-wch/actions/workflows/ci.yml) | 编译任务列表、本地复现与 CI 状态 |

## 许可证

本项目基于 [Apache-2.0](LICENSE) 许可证开源。
