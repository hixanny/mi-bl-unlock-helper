"""Read-only environment, ADB, and Fastboot diagnostics."""

from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

XIAOMI_USB_VID = "2717"
GOOGLE_USB_VID = "18d1"

ADB_PROPS: Tuple[Tuple[str, str], ...] = (
    ("品牌 (Brand)", "ro.product.brand"),
    ("机型 (Model)", "ro.product.model"),
    ("代号 (Codename)", "ro.product.device"),
    ("Android 版本", "ro.build.version.release"),
    ("安全补丁", "ro.build.version.security_patch"),
    ("MIUI / HyperOS 版本", "ro.build.version.incremental"),
    ("HyperOS OS 版本", "ro.mi.os.version.name"),
    ("MIUI 版本号", "ro.miui.ui.version.name"),
    ("区域代码", "ro.miui.region"),
    ("OEM 解锁支持", "ro.oem_unlock_supported"),
    ("BL 锁定状态 (flash.locked)", "ro.boot.flash.locked"),
    ("Verified Boot 状态", "ro.boot.verifiedbootstate"),
    ("Secure Boot 状态", "ro.secureboot.lockstate"),
    ("A/B 槽位后缀", "ro.boot.slot_suffix"),
)

FASTBOOT_VARS: Tuple[str, ...] = (
    "product",
    "unlocked",
    "secure",
    "anti",
    "tokenversion",
    "current-slot",
    "is-userspace",
    "max-download-size",
)

CommandRunner = Callable[[Sequence[str], int], subprocess.CompletedProcess]


def default_runner(cmd: Sequence[str], timeout: int = 10) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(cmd),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


@dataclass
class DoctorReport:
    os_name: str
    os_release: str
    python_version: str
    adb_path: Optional[str]
    adb_version: Optional[str]
    fastboot_path: Optional[str]
    fastboot_version: Optional[str]
    linux_udev_xiaomi_ok: Optional[bool]
    tips: List[str] = field(default_factory=list)


def parse_adb_devices(output: str) -> List[Tuple[str, str]]:
    """Parse `adb devices` stdout into (serial, state) pairs."""
    devices: List[Tuple[str, str]] = []
    for raw_line in output.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("List of devices") or line.startswith("*"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            devices.append((parts[0], parts[1]))
    return devices


def parse_fastboot_devices(output: str) -> List[Tuple[str, str]]:
    """Parse `fastboot devices` stdout into (serial, mode) pairs."""
    devices: List[Tuple[str, str]] = []
    for raw_line in output.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) >= 2:
            devices.append((parts[0], parts[1]))
    return devices


def parse_fastboot_getvar(output: str, var_name: str) -> Optional[str]:
    """Extract a variable value from `fastboot getvar <name>` output (stdout + stderr)."""
    pattern = re.compile(rf"^\s*{re.escape(var_name)}\s*:\s*(.+?)\s*$", re.IGNORECASE)
    for line in output.splitlines():
        match = pattern.match(line)
        if match:
            value = match.group(1).strip()
            if value:
                return value
    return None


def parse_getprop_output(output: str) -> Dict[str, str]:
    """Parse `adb shell getprop` output into a dict."""
    props: Dict[str, str] = {}
    pattern = re.compile(r"^\[([^\]]+)\]:\s*\[(.*)\]$")
    for raw_line in output.splitlines():
        match = pattern.match(raw_line.strip())
        if match:
            props[match.group(1)] = match.group(2)
    return props


def check_linux_udev_rules(rules_dirs: Optional[Sequence[Path]] = None) -> bool:
    """Return True if a udev rules file references Xiaomi USB VID (2717)."""
    dirs = rules_dirs or (Path("/etc/udev/rules.d"), Path("/lib/udev/rules.d"))
    for d in dirs:
        if not d.is_dir():
            continue
        try:
            for rule_file in d.glob("*.rules"):
                try:
                    content = rule_file.read_text(encoding="utf-8", errors="ignore").lower()
                except OSError:
                    continue
                if XIAOMI_USB_VID in content or "51-android" in rule_file.name.lower():
                    return True
        except OSError:
            continue
    return False


def _get_tool_version(path: str, runner: CommandRunner) -> Optional[str]:
    try:
        res = runner([path, "--version"], 5)
    except (OSError, subprocess.SubprocessError):
        return None
    text = (res.stdout or res.stderr or "").strip()
    return text.splitlines()[0] if text else None


def run_doctor(runner: CommandRunner = default_runner) -> DoctorReport:
    os_name = platform.system()
    os_release = platform.release()
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"

    adb_path = shutil.which("adb")
    fastboot_path = shutil.which("fastboot")
    adb_ver = _get_tool_version(adb_path, runner) if adb_path else None
    fb_ver = _get_tool_version(fastboot_path, runner) if fastboot_path else None

    udev_ok: Optional[bool] = None
    tips: List[str] = []

    if not adb_path or not fastboot_path:
        tips.append(
            "未检测到完整的 Android Platform Tools（adb / fastboot）。"
            "请从 Google 官方下载并加入 PATH：https://developer.android.com/tools/releases/platform-tools"
        )

    if os_name == "Linux":
        udev_ok = check_linux_udev_rules()
        if not udev_ok:
            tips.append(
                f"未检测到包含小米 USB VID ({XIAOMI_USB_VID}) 的 udev 规则。"
                "Linux 下连接 Fastboot 可能需要配置规则，详见 docs/drivers-and-usb.md。"
            )
    elif os_name == "Windows":
        tips.append(
            "Windows 运行官方 Mi Unlock 前，请确保已安装小米 USB 驱动；"
            "若出现 Fastboot 断连或 'Press any key to shutdown'，请优先改用主板后置 USB 2.0 接口。"
        )
    elif os_name == "Darwin":
        tips.append(
            "macOS 可使用 `brew install android-platform-tools` 安装 adb / fastboot；"
            "官方 Mi Unlock 客户端仅提供 Windows 版。"
        )

    if os.environ.get("WSL_DISTRO_NAME"):
        tips.append("检测到 WSL 环境：USB 设备默认不会直通，建议在宿主机使用 Platform Tools 或配置 usbipd-win。")

    return DoctorReport(
        os_name=os_name,
        os_release=os_release,
        python_version=py_ver,
        adb_path=adb_path,
        adb_version=adb_ver,
        fastboot_path=fastboot_path,
        fastboot_version=fb_ver,
        linux_udev_xiaomi_ok=udev_ok,
        tips=tips,
    )


def inspect_adb_device(runner: CommandRunner = default_runner) -> Tuple[Optional[str], Dict[str, str], List[str]]:
    """Inspect a connected ADB device using strictly read-only commands.

    Returns (serial_or_none, props_dict, notes).
    """
    adb_path = shutil.which("adb")
    if not adb_path:
        return None, {}, ["未找到 `adb` 命令，请先运行 `doctor` 查看安装指引。"]

    try:
        dev_res = runner([adb_path, "devices"], 10)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, {}, [f"执行 `adb devices` 失败：{exc}"]

    devices = parse_adb_devices(dev_res.stdout or "")
    if not devices:
        return None, {}, [
            "未检测到 ADB 设备。请确认已开启【开发者选项 → USB 调试】并允许本机授权。"
        ]

    ready = [d for d in devices if d[1] == "device"]
    if not ready:
        states = ", ".join(f"{s} ({st})" for s, st in devices)
        return None, {}, [f"检测到设备但未就绪：{states}。若为 unauthorized，请在手机上点击允许调试。"]

    serial = ready[0][0]
    notes: List[str] = []
    if len(ready) > 1:
        notes.append(f"检测到 {len(ready)} 台就绪设备，当前默认读取第一台：{serial}")

    try:
        prop_res = runner([adb_path, "-s", serial, "shell", "getprop"], 10)
    except (OSError, subprocess.SubprocessError) as exc:
        return serial, {}, [f"读取设备属性失败：{exc}"]

    all_props = parse_getprop_output(prop_res.stdout or "")
    selected: Dict[str, str] = {}
    for label, key in ADB_PROPS:
        if key in all_props and all_props[key]:
            selected[label] = all_props[key]

    locked = all_props.get("ro.boot.flash.locked")
    if locked == "1":
        notes.append("当前状态：Bootloader **已锁定 (locked)**。")
    elif locked == "0":
        notes.append("当前状态：Bootloader **已解锁 (unlocked)**。")

    oem_supported = all_props.get("ro.oem_unlock_supported")
    if oem_supported == "1":
        notes.append("系统支持 OEM 解锁（请在开发者选项中确认已开启【OEM 解锁】）。")

    return serial, selected, notes


def inspect_fastboot_device(runner: CommandRunner = default_runner) -> Tuple[Optional[str], Dict[str, str], List[str]]:
    """Inspect a connected Fastboot device using strictly read-only `getvar` queries."""
    fb_path = shutil.which("fastboot")
    if not fb_path:
        return None, {}, ["未找到 `fastboot` 命令，请先运行 `doctor` 查看安装指引。"]

    try:
        dev_res = runner([fb_path, "devices"], 10)
    except (OSError, subprocess.SubprocessError) as exc:
        return None, {}, [f"执行 `fastboot devices` 失败：{exc}"]

    devices = parse_fastboot_devices(dev_res.stdout or "")
    if not devices:
        return None, {}, [
            "未检测到 Fastboot 设备。请先将手机关机，长按【音量下 + 电源键】进入 Fastboot 模式后连接数据线。"
        ]

    serial = devices[0][0]
    notes: List[str] = []
    if len(devices) > 1:
        notes.append(f"检测到 {len(devices)} 台 Fastboot 设备，当前默认读取第一台：{serial}")

    values: Dict[str, str] = {}
    for var_name in FASTBOOT_VARS:
        try:
            res = runner([fb_path, "-s", serial, "getvar", var_name], 5)
        except (OSError, subprocess.SubprocessError):
            continue
        combined = "\n".join(filter(None, [res.stdout, res.stderr]))
        val = parse_fastboot_getvar(combined, var_name)
        if val is not None:
            values[var_name] = val

    unlocked = values.get("unlocked", "").lower()
    if unlocked in ("yes", "true"):
        notes.append("Fastboot 报告：Bootloader **已解锁**。")
    elif unlocked in ("no", "false"):
        notes.append("Fastboot 报告：Bootloader **未解锁**。请使用小米官方 Mi Unlock 工具按流程解锁。")

    if "anti" in values:
        notes.append(f"防回滚版本 (anti) = {values['anti']}：未来刷机时切勿刷入 anti 值更低的旧版固件。")

    return serial, values, notes
