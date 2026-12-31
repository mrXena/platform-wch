# platform-wch

<p align="left">
  <a href="https://github.com/mrXena/platform-wch/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-wch/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-wch/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/mrXena/platform-wch/ci.yml?branch=main&style=flat-square&label=CI" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

[简体中文](README.md) | English

**platform-wch** is the [mrX](https://github.com/mrXena/mrX) platform package for WCH CH32 RISC-V chips. Select your EVT SDK family via Kconfig and describe the routed pins and peripherals for your package with HardTree.

## Architecture Overview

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

## Key Features

- **Multi-Family EVT Support**: One unified driver interface covering CH32V00x, VM00X, V10x, V20x, V205, V30x, and V4x7.
- **System Port & Interrupts**: Provides SysTick tick generation, critical sections, fast interrupt support, and diagnostic output.
- **On-Chip Peripheral Drivers**: Covers GPIO / EXTI, UART, I2C, SPI, ADC, DAC, DMA, Timers, and PWM; Flash, Ethernet, and IWDG / WWDG depend on the specific part and EVT version.
- **Package Pin Masking**: Use HardTree `exist-mask` to restrict each port to pins physically routed on your package.

## Directory Structure

```text
platform-wch/
├── ch32/
│   ├── package.toml       # Install manifest (package wch,ch32)
│   ├── README.md          # Installed CH32 manual (platform/README.md)
│   ├── include/platform/  # Kconfig, mr_platform.h
│   └── platform/          # platform.c, port/, and on-chip drivers/
├── documents/             # Documentation index
├── ci/                    # SDK build scripts, board samples, and CI runner
└── LICENSE                # Apache-2.0 license
```

## Quick Start

- **Prerequisites**: Python 3.11+, Git, an existing WCH EVT project, and the WCH RISC-V GCC toolchain.
- **Working directory**: Run steps 1–4 from the **`mrX/` root directory**. Only one platform package can be installed per project; uninstall the previous one before switching (`python scripts package uninstall <old-pkg>`).

### 1. Install Host Tool Dependencies

```bash
python -m pip install -r scripts/requirements.txt
```

### 2. Install the CH32 Platform Package

```bash
python scripts package install https://github.com/mrXena/platform-wch.git --ref main --path ch32
```

> For reproducible team projects, declare the dependency in `packages.toml` (replace `main` with a verified commit SHA) and run `python scripts package sync`:
>
> ```toml
> [packages]
> "wch,ch32" = { git = "https://github.com/mrXena/platform-wch.git", path = "ch32", ref = "main" }
> ```

### 3. Configure Kconfig

Open menuconfig and generate `include/mrX/mr_config.h`:

```bash
python scripts kconfig
```

Select the matching series under `WCH EVT SDK family`:

- CH32V003: select `MR_USE_CH32V00X`.
- CH32V002/004/005/006/007: select `MR_USE_CH32VM00X`.
- CH32V203CCT6 uses the V205 SDK—do not rely solely on the part prefix.
- Enable the peripheral drivers you need (e.g., `MR_USE_DRIVER_GPIO`).

### 4. Describe Peripherals and Generate Headers

Add the peripherals managed by mrX under the root node of `board.hts` (example from [ch32v003.hts](ci/ch32/ch32v003.hts)):

```dts
gpio_d: gpio-d {
    /* Bind CH32 GPIO backend and auto-init at early stage */
    compatible = "wch,ch32-gpio";
    status = "early";
    /* EVT port instance, clock enable mask, and EXTI port source (D=3) */
    wch,gpiox = GPIOD;
    wch,clock-mask = RCC_IOPDEN;
    wch,port-source = <3>;
    /* Masks for pins physically routed on this package and EXTI-enabled pins */
    exist-mask = <0x64>;
    wch,exti-mask = <0x04>;
};
```

Compile the hardware tree to generate `mr_hardgen.h`:

```bash
python scripts htc -i board.hts --require-binding --strict-bindings
```

See full board samples: [ch32v003](ci/ch32/ch32v003.hts) · [ch32v203](ci/ch32/ch32v203.hts) · [ch32v307](ci/ch32/ch32v307.hts).

### 5. Add to Your Build and Linker Script

- Keep the EVT startup file, `SystemInit`, part macro, and `-march` / `-mabi` flags; include `Core`, `Peripheral/inc`, and the directory containing `system_ch32*.h`.
- Add `<mrX>/include` to your include paths and compile the framework and installed `platform/` `.c` sources directly into the link (do not archive them into a static library first, or linker-section registrations will be dropped).
- For **GNU ld**, patch your linker script:

```bash
python scripts sections -i <linker_script>.lds
```

### 6. Initialize the Framework in Your Application

Call `mr_user_init()` once after `SystemInit()` and diagnostic console setup:

```c
#include <mrX.h>

int main(void) {
    /* 1. Complete clock and diagnostic console initialization */
    SystemInit();

    /* 2. Initialize mrX platform, kernel services, and registered initcalls */
    mr_user_init();

    /* 3. Enter application main loop */
    while (1) {
    }
}
```

> **Note**: This platform owns `SysTick_Handler`. Remove any duplicate handler from your project.

## Troubleshooting

- **`WCH-Interrupt-fast` attribute error**: Check your WCH GCC version and target ABI; set `MRX_CC_CH32` to select the compiler for local CI.
- **Timing drift after startup**: EVT's `Delay_Us` / `Delay_Ms` reconfigure SysTick. Use mrX delay APIs after `mr_user_init()` and verify `SystemCoreClock`.
- **Switching platforms**: Run `python scripts package uninstall wch,ch32` first and update `packages.toml`.

## Local Verification & CI

Run from this repository root with `mrX` checked out at `../mrX` and WCH RISC-V GCC installed. CI verifies object compilation against the SDK; linking, flashing, and hardware testing must be done in your application project.

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job ch32v003
```

## Documentation Navigation

| Category | Documents | Description |
|:---|:---|:---|
| **Platform Manual** | [WCH CH32 Manual](ch32/README.md) · [Docs Index](documents/README.md) | Installed peripheral manual, properties, and limits (Chinese) |
| **Peripherals** | [GPIO](ch32/README.md#gpio) · [UART](ch32/README.md#uart) · [SPI & I2C](ch32/README.md#spi-与-i2c) · [Timers & Analog](ch32/README.md#定时器与模拟外设) · [DMA & Flash](ch32/README.md#dma-与-flash) · [Ethernet](ch32/README.md#ethernet) · [IWDG & WWDG](ch32/README.md#iwdg-和-wwdg) | HardTree attributes, resource usage, and limits |
| **Config & Manifest** | [Kconfig](ch32/include/platform/Kconfig) · [package.toml](ch32/package.toml) | Platform options and install file mapping |
| **mrX Framework** | [Usage Guide](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [Package Management](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [Platform Layer](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md) | General integration, package commands, and `mr_port_*` contract |
| **Verification & CI** | [CI Matrix & Toolchains](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-wch/actions/workflows/ci.yml) | Build matrix, local reproduction, and CI status |

## License

This project is licensed under the [Apache-2.0](LICENSE) License.
