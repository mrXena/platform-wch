# platform-wch

<p align="left">
  <a href="https://github.com/mrXena/platform-wch/stargazers"><img src="https://img.shields.io/github/stars/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Stars" alt="GitHub stars"></a>
  <a href="https://github.com/mrXena/platform-wch/network/members"><img src="https://img.shields.io/github/forks/mrXena/platform-wch?style=flat-square&logo=github&label=GitHub%20Forks" alt="GitHub forks"></a>
  <a href="https://github.com/mrXena/platform-wch/actions/workflows/ci.yml"><img src="https://github.com/mrXena/platform-wch/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square" alt="License"></a>
  <img src="https://img.shields.io/badge/Language-C99-00599C?style=flat-square" alt="Language">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
</p>

[简体中文](README.md) | English

The [mrX](https://github.com/mrXena/mrX) port for WCH CH32 RISC-V devices
selects an EVT family in Kconfig. HardTree describes the pins and peripherals
available on your board.

[Capabilities](#capabilities) · [Quick start](#quick-start) · [Peripheral guide](#peripheral-guide) · [Troubleshooting](#troubleshooting) · [Local checks and CI](#local-checks-and-ci)

## Architecture

```text
Application -> mrX kernel / driver APIs
                      |
             ch32/platform/
             |-- port/       mr_port_*
             `-- drivers/    HardTree -> peripheral instances
                      |
             WCH EVT + QingKe core
```

## Repository layout

```text
platform-wch/
├── ch32/
│   ├── package.toml       # Package manifest
│   ├── README.md          # Installed port guide
│   ├── include/platform/  # Kconfig + mr_platform.h
│   └── platform/          # platform.c + port/ + drivers/
├── documents/             # Documentation index
├── ci/ch32/               # SDK build checks and board examples
└── ci/run.py              # Local CI entry point
```

## Capabilities

| Area          | WCH CH32                                                                           |
|---------------|------------------------------------------------------------------------------------|
| EVT families  | CH32V00x, VM00X, V10x, V20x, V205, V30x and V4x7                                   |
| Core          | SysTick, critical sections, fast interrupts and diagnostics                        |
| Peripherals   | GPIO / EXTI, UART, I2C, SPI, ADC, DAC, DMA, timers and PWM                         |
| Device limits | Flash, Ethernet and IWDG / WWDG capabilities vary with the device and EVT release. |

Availability depends on the device, package, SDK and wiring. Start with a build
fixture: [ch32v003](ci/ch32/ch32v003.hts) · [ch32v203](ci/ch32/ch32v203.hts) · [ch32v307](ci/ch32/ch32v307.hts)

## Quick start

### 1. Install the port

Prepare Python 3.11+, Git and a board project. Run in the mrX `develop` root.
Uninstall any previous platform first.

```bash
python -m pip install -r scripts/requirements.txt
python scripts package install https://github.com/mrXena/platform-wch.git --ref main --path ch32
python scripts package status wch,ch32 --check
python scripts kconfig
```

The offline guide is at `platform/README.md`. For reproducible builds, merge
this entry into `packages.toml`, replace `main` with a tested commit ID and run
`python scripts package sync`.

```toml
[packages]
"wch,ch32" = { git = "https://github.com/mrXena/platform-wch.git", path = "ch32", ref = "main" }
```

### 2. Configure the board and assign resources

1. Select the matching `WCH EVT SDK family`. Use `MR_USE_CH32V00X` for CH32V003
   and `MR_USE_CH32VM00X` for CH32V002/004/005/006/007. CH32V203CCT6
   specifically uses the V205 SDK.
2. Keep EVT startup, `SystemInit`, device defines, `-march` and `-mabi`. Include
   Core, Peripheral/inc and the directory containing `system_ch32*.h`. Limit
   each GPIO port to available pins with `exist-mask`.
3. Initialize diagnostics after `SystemInit`, then call `mr_user_init()`. Remove
   any duplicate `SysTick_Handler` from the application.

### 3. Describe peripherals and build

From [ch32v003.hts](ci/ch32/ch32v003.hts) — enable `MR_USE_DRIVER_GPIO`, place
this GPIO node inside the root of `board.hts` and adapt the port, masks or
callbacks to your board.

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

Add `include/` to the search path and compile the framework with the installed
`platform/` sources. For GNU ld, run
`python scripts sections -i <linker-script>` on the application script to retain
registration sections and the original memory layout.

## Peripheral guide

The [WCH CH32 port guide](ch32/README.md) (Chinese) lists HardTree properties,
resource requirements and limits.

[GPIO](ch32/README.md#gpio) · [UART](ch32/README.md#uart) · [SPI and I2C](ch32/README.md#spi-与-i2c) · [Timers and analog devices](ch32/README.md#定时器与模拟外设) · [DMA and Flash](ch32/README.md#dma-与-flash) · [Ethernet](ch32/README.md#ethernet) · [IWDG and WWDG](ch32/README.md#iwdg-和-wwdg)

## Troubleshooting

- If `WCH-Interrupt-fast` is rejected, verify WCH GCC and the target ABI. Set
  `MRX_CC_CH32` to select a compiler for CI.
- EVT `Delay_Us` and `Delay_Ms` reconfigure SysTick. Use mrX delays after
  startup and check `SystemCoreClock`.
- To remove this port, run `python scripts package uninstall wch,ch32` and
  update the project dependency list.

## Local checks and CI

WCH RISC-V GCC compiles the platform against the SDK using the board fixtures
above. Linking, flashing and hardware validation belong to the application
project.

Run from this repository with the mrX `develop` checkout at `../mrX` and the
required toolchain on PATH:

```bash
python -m pip install -r ../mrX/scripts/requirements.txt
python ci/run.py --list
python ci/run.py --mrx ../mrX --job ch32v003
```

## Documentation

- [Package and documentation index](documents/README.md)
- [WCH CH32 · Port guide (Chinese)](ch32/README.md) · [Kconfig](ch32/include/platform/Kconfig) · [package.toml](ch32/package.toml)
- [mrX · Integration](https://github.com/mrXena/mrX/blob/develop/documents/usage.md) · [Packages](https://github.com/mrXena/mrX/blob/develop/documents/scripts/package/package.md) · [Port API](https://github.com/mrXena/mrX/blob/develop/documents/platform/platform.md)
- [Test matrix and tools](ci/README.md) · [GitHub Actions](https://github.com/mrXena/platform-wch/actions/workflows/ci.yml)

## License

[Apache-2.0](LICENSE)
