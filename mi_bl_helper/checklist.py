"""Pre-unlock safety checklist for Xiaomi/Redmi/POCO devices."""

from __future__ import annotations

from typing import Tuple

CHECKLIST_ITEMS: Tuple[Tuple[str, str], ...] = (
    (
        "已完整备份个人数据",
        "官方解锁 Bootloader 会**强制清空手机全部用户数据**（照片、微信聊天记录、应用数据等）。请先备份到电脑或云端。",
    ),
    (
        "记住小米账号与 Google 账号密码",
        "解锁清空后首次开机可能触发查找手机/FRP 激活验证，务必确认能正常接收短信验证码。",
    ),
    (
        "电池电量 ≥ 50%",
        "避免解锁或重启过程中因电量不足导致异常断电。",
    ),
    (
        "确认了解保修与安全影响",
        "解锁 BL 后可能影响部分官方保修条款、NFC/银行支付类应用风控、以及 Play Integrity / Widevine 等级。",
    ),
    (
        "准备可靠的 USB 数据线与接口",
        "优先使用原装数据线和电脑主板后置 USB 2.0 接口，避免使用前置面板或劣质转接器。",
    ),
    (
        "已关闭 Wi-Fi 并用移动数据完成官方绑定",
        "在【开发者选项 → 设备解锁状态】绑定账号与设备；HyperOS 用户需先在官方【小米社区】获得解锁资格。",
    ),
    (
        "已下载官方原版 Mi Unlock 工具",
        "请从小米官方页面 https://en.miui.com/unlock/ 获取最新版，切勿运行来历不明的修改版程序。",
    ),
)
