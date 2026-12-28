from pathlib import Path

ROOT = Path.cwd()
CH32 = {
    "ch32v003": ("ch32v003", "4e1b7437ada5d3ae8831a6f4b811a6320e4e23c7",
                 "CH32V00X", "rv32ec", "ilp32e"),
    "ch32v203": ("ch32v20x", "b375bbbc7dfe8642d6fb7c17e6d3207ee1c3c9c1",
                 "CH32V20X", "rv32imac", "ilp32"),
    "ch32v307": ("ch32v307", "8b3699d9e4eafc3102e382b74266a1165a2bb584",
                 "CH32V30X", "rv32imafc", "ilp32f"),
}


def checkout_headers(directory, url, revision, includes):
    """Materialize selected SDK headers from the shared verified cache."""
    from ci.common.sdk_cache import headers

    headers(directory, url, revision, tuple(includes))
    return [directory / path for path in includes]


def ch32_setup(work, target, upstream):
    repo, revision, family, arch, abi = CH32[target]
    evt = "EVT/EXAM"
    includes = checkout_headers(work / "evt",
                                f"https://github.com/openwch/{repo}.git",
                                "HEAD" if upstream else revision, (
                                    f"{evt}/SRC/Core",
                                    f"{evt}/SRC/Peripheral/inc",
                                    f"{evt}/SRC/Debug",
                                    f"{evt}/GPIO/GPIO_Toggle/User",
                                ))
    # The pinned V307 EVT header selects CH32V30x_D8C itself.
    flags = [f"-march={arch}_zicsr_zifencei", f"-mabi={abi}",
             "-Werror=attributes"]
    driver_sources = ("gpio/gpio", "uart/uart", "flash/flash", "wdt/wdt",
                      "wdt/wwdg")
    enabled = [family, "ICACHE", "CH32_DEBUG_OUTPUT", "DRIVER_UART_STREAM",
               "TRACE"]
    if target != "ch32v003":
        driver_sources += ("eth/eth",)
        enabled.append("DRIVER_ETH_STREAM")
    if target == "ch32v203":
        flags.append("-DCH32V20x_D8")
        driver_sources += ("tmr/tmr",)
    return includes, flags, driver_sources, enabled


def compile_platform(target, cc, work, upstream, jobs=None):
    from ci.common.build import compile_board

    return compile_board(ROOT, Path(__file__).resolve().parent, target, cc, work,
                         jobs, "CH32", ch32_setup(work, target, upstream))
