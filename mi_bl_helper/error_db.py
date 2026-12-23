"""Offline lookup database for common official Xiaomi unlock error codes & symptoms."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


@dataclass(frozen=True)
class ErrorEntry:
    code: str
    title: str
    keywords: Tuple[str, ...]
    cause: str
    solutions: Tuple[str, ...]


ERROR_ENTRIES: Tuple[ErrorEntry, ...] = (
    ErrorEntry(
        code="WAIT_72H_168H",
        title="需要等待 72 / 168 / 360 小时后再解锁",
        keywords=("168", "72", "360", "hours", "小时", "wait", "等待"),
        cause="小米官方风控冷却期。新绑定账号、更换设备、或首次申请均可能触发倒计时。",
        solutions=(
            "严格保持手机中登录的小米账号不变，**不要**退出账号、**不要**恢复出厂设置、**不要**重复点击「绑定账号和设备」（否则会重置计时）。",
            "正常插卡使用手机并保持网络连接，等待倒计时归零后再用官方 Mi Unlock 解锁。",
        ),
    ),
    ErrorEntry(
        code="10008",
        title="账户信息或绑定参数校验失败",
        keywords=("10008", "account", "账号"),
        cause="手机端「设备解锁状态」中的绑定状态失效，或系统时间与服务器偏差过大。",
        solutions=(
            "确保手机已打开【自动确定日期和时间】与移动数据（关闭 Wi-Fi 绑定）。",
            "在开发者选项 → 设备解锁状态 中重新退出/登录小米账号并绑定一次（注意可能会重新计算冷却时间）。",
        ),
    ),
    ErrorEntry(
        code="20036",
        title="账号未通过风控 / 未绑定或异常",
        keywords=("20036", "bind", "绑定"),
        cause="设备与账号未完成有效绑定，或账号注册时间过短/活跃度不足。",
        solutions=(
            "先在手机【设置 → 我的设备 → 全部参数】连点版本号打开开发者选项。",
            "插入已激活 SIM 卡，**关闭 Wi-Fi 使用移动数据**，在【设备解锁状态】完成绑定。",
        ),
    ),
    ErrorEntry(
        code="20041",
        title="小米账号未绑定手机号或实名信息不全",
        keywords=("20041", "phone", "手机号", "realname", "实名"),
        cause="小米官方解锁服务要求账号绑定有效手机号并完成基本安全校验。",
        solutions=(
            "前往 account.xiaomi.com 完善账号手机号绑定与安全验证后重试。",
        ),
    ),
    ErrorEntry(
        code="20045",
        title="当前系统 / 社区账号未获得解锁资格（常见于 HyperOS）",
        keywords=("20045", "hyperos", "quota", "资格", "社区", "澎湃"),
        cause="Xiaomi HyperOS 要求先在官方【小米社区】App 中申请并获批解锁资格，仅在开发者选项绑定不够。",
        solutions=(
            "国行版：打开最新版【小米社区】App → 我的 → 申请解锁资格（按官方要求完成等级/答题等条件）。",
            "国际版：打开 Xiaomi Community App，将地区设为 Global → Me → Unlock bootloader 手动申请。",
            "可用本工具的 `ntp` 命令校准北京时间，提前几分钟打开官方 App 手动操作。",
        ),
    ),
    ErrorEntry(
        code="20091",
        title="手机处于受保护/异常状态",
        keywords=("20091", "20095", "locked", "security"),
        cause="服务器检测到设备端安全状态异常（如查找手机、安全校验未同步）。",
        solutions=(
            "确认【查找手机】状态正常，重启手机并在移动网络下重新登录小米账号。",
            "若仍持续报错，建议联系小米官方客服核实账号与设备状态。",
        ),
    ),
    ErrorEntry(
        code="86006",
        title="请求参数异常（常见于老版本 MIUI 或系统未升级）",
        keywords=("86006", "86015", "86023", "参数", "invalid"),
        cause="手机端系统或云服务版本过旧，向绑定接口发送了已废弃的字段。",
        solutions=(
            "先将系统升级到当前通道的稳定版/最新官方包，或尝试切换最新稳定版 ROM。",
            "确认已使用官方原版 Mi Unlock 工具（不要使用来历不明的修改版）。",
        ),
    ),
    ErrorEntry(
        code="USB_SHUTDOWN",
        title="进入 Fastboot 后显示 Press any key to shutdown",
        keywords=("press any key", "shutdown", "usb", "amd", "ryzen", "usb3"),
        cause="常见于 USB 3.0 / AMD Ryzen 主板控制器与手机 Fastboot 协议的兼容性问题。",
        solutions=(
            "优先改用机箱**后置 USB 2.0 黑色接口**。",
            "尝试更换原装或高质量支持数据传输的 USB-A 转 C 线材，或中间串接一个 USB 2.0 Hub。",
            "检查设备管理器中是否有感叹号驱动（参考 docs/drivers-and-usb.md）。",
        ),
    ),
    ErrorEntry(
        code="NOT_CONNECTED",
        title="Mi Unlock / fastboot 显示未连接手机",
        keywords=("not connected", "未连接", "no permissions", "udev", "driver", "驱动"),
        cause="缺少对应驱动（Windows）、缺少 udev 规则（Linux），或数据线仅支持充电。",
        solutions=(
            "先运行本工具的 `mi-bl-helper doctor` 检查环境。",
            "Windows：使用官方 Mi Unlock 目录自带的驱动安装程序重新安装驱动。",
            "Linux：添加包含小米 VID `2717` 的 udev 规则并重插数据线（详见 docs/drivers-and-usb.md）。",
        ),
    ),
)


def search_errors(query: str) -> List[ErrorEntry]:
    """Search error entries by code, title, cause, or keyword (case-insensitive)."""
    q = query.strip().lower()
    if not q:
        return list(ERROR_ENTRIES)
    matches: List[ErrorEntry] = []
    for entry in ERROR_ENTRIES:
        haystack = " ".join(
            [entry.code, entry.title, entry.cause, *entry.keywords, *entry.solutions]
        ).lower()
        if q in haystack:
            matches.append(entry)
    return matches
