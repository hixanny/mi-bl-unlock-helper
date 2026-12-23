"""Command-line interface and interactive menu for mi-bl-unlock-helper."""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from typing import Optional, Sequence

from . import __version__
from .checklist import CHECKLIST_ITEMS
from .checks import inspect_adb_device, inspect_fastboot_device, run_doctor
from .error_db import search_errors
from .ntp_clock import format_duration, query_ntp, seconds_until_next_cst_midnight

BANNER = f"""\
========================================================
  小米 / Redmi / POCO BL 官方解锁辅助工具 v{__version__}
  (仅基于官方解锁流程 · 只读检测 · 零绕过/零自动抢资格)
========================================================"""


def cmd_doctor() -> int:
    report = run_doctor()
    print(f"操作系统   : {report.os_name} ({report.os_release})")
    print(f"Python     : {report.python_version}")
    print(f"adb        : {report.adb_path or '未安装'}")
    if report.adb_version:
        print(f"  版本     : {report.adb_version}")
    print(f"fastboot   : {report.fastboot_path or '未安装'}")
    if report.fastboot_version:
        print(f"  版本     : {report.fastboot_version}")
    if report.linux_udev_xiaomi_ok is not None:
        status = "已检测到小米 VID 规则" if report.linux_udev_xiaomi_ok else "未检测到小米 VID (2717) 规则"
        print(f"udev 规则  : {status}")

    if report.tips:
        print("\n建议：")
        for tip in report.tips:
            print(f"  - {tip}")
    else:
        print("\n环境检查通过！")
    return 0


def cmd_info() -> int:
    serial, props, notes = inspect_adb_device()
    if serial:
        print(f"已连接 ADB 设备：{serial}")
    if props:
        print("-" * 48)
        for label, value in props.items():
            print(f"  {label:<28} : {value}")
    if notes:
        print("\n说明：")
        for note in notes:
            print(f"  - {note}")
    return 0 if serial else 1


def cmd_fastboot() -> int:
    serial, values, notes = inspect_fastboot_device()
    if serial:
        print(f"已连接 Fastboot 设备：{serial}")
    if values:
        print("-" * 48)
        for key, value in values.items():
            print(f"  {key:<20} : {value}")
    if notes:
        print("\n说明：")
        for note in notes:
            print(f"  - {note}")
    return 0 if serial else 1


def cmd_errors(query: str = "") -> int:
    matches = search_errors(query)
    if not matches:
        print(f"未找到与 `{query}` 匹配的错误码或关键词。请尝试：`mi-bl-helper errors` 查看全部。")
        return 1
    for entry in matches:
        print(f"\n[{entry.code}] {entry.title}")
        print(f"  常见原因：{entry.cause}")
        print("  处理建议：")
        for sol in entry.solutions:
            print(f"    * {sol}")
    return 0


def cmd_ntp() -> int:
    print("正在通过 SNTP 查询北京时间 (UTC+8)...")
    res = query_ntp()
    if res is not None:
        now_utc = res.ntp_utc
        beijing = res.beijing_time
        print(f"NTP 服务器 : {res.server} (RTT: {res.rtt_ms:.1f} ms)")
        print(f"北京时间   : {beijing.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} UTC+8")
        print(f"本机偏差   : {res.offset_seconds:+.3f} 秒（正值表示本机慢于标准时间）")
        if abs(res.offset_seconds) > 1.0:
            print("  提示：本机时间偏差超过 1 秒，建议先同步系统时间。")
    else:
        now_utc = dt.datetime.now(dt.timezone.utc)
        print("无法连接 NTP 服务器（可能受网络/防火墙限制），以下使用本机时间估算。")

    next_mid, remaining = seconds_until_next_cst_midnight(now_utc)
    print(f"下次 00:00 (UTC+8) : {next_mid.strftime('%Y-%m-%d %H:%M:%S')} (剩余 {format_duration(remaining)})")
    print("提示：该时间仅用于你本人提前在官方 Xiaomi Community / 小米社区 App 中手动申请资格。")
    return 0


def cmd_checklist(interactive: bool = False) -> int:
    print("解锁 Bootloader 前安全检查清单：")
    print("-" * 52)
    passed = 0
    for idx, (title, detail) in enumerate(CHECKLIST_ITEMS, start=1):
        print(f"\n{idx}. {title}")
        print(f"   {detail}")
        if interactive:
            ans = input("   是否已完成？[y/N]: ").strip().lower()
            if ans in ("y", "yes", "是"):
                passed += 1
    if interactive:
        print(f"\n完成进度：{passed}/{len(CHECKLIST_ITEMS)}")
        if passed < len(CHECKLIST_ITEMS):
            print("建议先完成全部检查项，再使用官方 Mi Unlock 进行解锁。")
        else:
            print("全部确认完成！请打开官方 Mi Unlock 工具（https://en.miui.com/unlock/）按提示操作。")
    return 0


def interactive_menu() -> int:
    print(BANNER)
    actions = {
        "1": ("环境检查 (adb / fastboot / udev)", cmd_doctor),
        "2": ("读取 ADB 设备信息与 BL 状态 (只读)", cmd_info),
        "3": ("读取 Fastboot 变量 (只读 getvar)", cmd_fastboot),
        "4": ("查询官方解锁错误码 / 症状", lambda: cmd_errors(input("输入错误码或关键词（留空显示全部）: "))),
        "5": ("北京时间 (UTC+8) SNTP 校时与倒计时", cmd_ntp),
        "6": ("解锁前安全检查清单（交互式）", lambda: cmd_checklist(interactive=True)),
        "0": ("退出", None),
    }
    while True:
        print("\n请选择功能：")
        for key, (label, _) in actions.items():
            print(f"  [{key}] {label}")
        try:
            choice = input("请输入编号: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n已退出。")
            return 0
        if choice == "0":
            return 0
        action = actions.get(choice)
        if not action:
            print("无效选项，请重新输入。")
            continue
        print()
        action[1]()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mi-bl-helper",
        description="小米 / Redmi / POCO 手机 Bootloader 官方解锁辅助工具（仅只读诊断与官方指引）",
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("doctor", help="检查 adb / fastboot / udev 环境")
    sub.add_parser("info", help="通过 ADB 只读查看设备信息与 BL 状态")
    sub.add_parser("fastboot", help="通过 Fastboot 只读查看 getvar 变量")

    err_p = sub.add_parser("errors", help="查询常见官方解锁错误码与解决方法")
    err_p.add_argument("query", nargs="*", help="错误码或关键词，如 20045、168、usb")

    sub.add_parser("ntp", help="SNTP 北京时间 (UTC+8) 校时与手动申请倒计时")

    chk_p = sub.add_parser("checklist", help="显示解锁前安全检查清单")
    chk_p.add_argument("-i", "--interactive", action="store_true", help="逐项交互确认")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        return interactive_menu()
    if args.command == "doctor":
        return cmd_doctor()
    if args.command == "info":
        return cmd_info()
    if args.command == "fastboot":
        return cmd_fastboot()
    if args.command == "errors":
        return cmd_errors(" ".join(args.query))
    if args.command == "ntp":
        return cmd_ntp()
    if args.command == "checklist":
        return cmd_checklist(interactive=args.interactive)
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
