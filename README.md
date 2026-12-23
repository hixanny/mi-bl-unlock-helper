# mi-bl-unlock-helper

[![CI](https://github.com/hixanny/mi-bl-unlock-helper/actions/workflows/ci.yml/badge.svg)](https://github.com/hixanny/mi-bl-unlock-helper/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)

一个面向 **小米 / Redmi / POCO 手机** 的 **Bootloader 官方解锁辅助工具与文档库**。采用 Python 标准库实现（**零第三方依赖**），专注解决官方解锁流程中的环境排查、设备只读诊断、报错速查、北京时间校时与解锁前安全备份核对。

> **合规声明与边界说明**
> - 本项目**仅围绕小米官方解锁流程**（Mi Unlock / 小米社区 / Xiaomi Community）提供辅助诊断与指引。
> - 本项目**不包含**、也不会集成任何绕过官方验证、漏洞利用、EDL 强解、签名伪造、验证码绕过或自动抢资格脚本。
> - 解锁 Bootloader 会**强制清空手机全部用户数据**，并可能影响保修、银行支付及 NFC 功能，请务必先完成备份并由设备所有者本人操作。

## 功能特性

- **环境体检 (`doctor`)**：检测 `adb`、`fastboot`、Python、操作系统及 Linux 小米 USB `udev` 规则（VID `2717`），提示 WSL/Windows/macOS 常见问题。
- **ADB 只读诊断 (`info`)**：读取品牌、机型、代号、Android / MIUI / HyperOS 版本、区域代码、`ro.boot.flash.locked`、`ro.oem_unlock_supported` 等关键属性。
- **Fastboot 只读检查 (`fastboot`)**：只读查询 `product`、`unlocked`、`secure`、`anti`（防回滚版本）、`tokenversion`、`current-slot` 等变量（**绝不执行刷写、擦除、加/解锁命令**）。
- **官方错误码速查 (`errors`)**：离线检索 `72/168/360 小时等待`、`10008`、`20036`、`20041`、`20045`、`20091`、`86006`、`Press any key to shutdown` 等常见报错与排查步骤。
- **北京时间校时 (`ntp`)**：纯标准库 SNTP 校时，显示本机与 `UTC+8` 标准时间的毫秒级偏差及下次 `00:00` 手动申请窗口倒计时（不访问任何小米 API）。
- **解锁前安全检查清单 (`checklist`)**：数据备份、账号密码、电量、USB 接口与官方工具下载核对（支持 `-i` 交互确认）。

## 快速开始

### 1. 直接运行（无需安装依赖）

```bash
git clone https://github.com/hixanny/mi-bl-unlock-helper.git
cd mi-bl-unlock-helper

# 启动交互式菜单
python3 -m mi_bl_helper
```

### 2. 安装为命令行工具（可选）

```bash
pip install -e .
mi-bl-helper --help
```

### 常用子命令

```bash
# 检查 adb / fastboot / udev 环境
mi-bl-helper doctor

# 读取已连接手机的只读信息（需开启 USB 调试）
mi-bl-helper info

# 读取 Fastboot 模式下的只读变量
mi-bl-helper fastboot

# 搜索官方解锁报错（留空显示全部）
mi-bl-helper errors 20045
mi-bl-helper errors shutdown

# 查看北京时间 (UTC+8) 偏差与手动申请倒计时
mi-bl-helper ntp

# 交互式解锁前安全检查清单
mi-bl-helper checklist -i
```

## 文档导航

- [HyperOS（澎湃 OS）官方申请与解锁流程](./docs/hyperos-guide.md)
- [MIUI 传统绑定与 Mi Unlock 解锁流程](./docs/miui-guide.md)
- [驱动安装、Linux udev 规则与 USB 断连修复](./docs/drivers-and-usb.md)
- [常见官方错误码与排查速查表](./docs/error-codes.md)

## 项目结构

```text
mi-bl-unlock-helper/
├── .github/workflows/ci.yml   # Python 3.9-3.12 自动测试
├── docs/                      # 官方流程、驱动与错误码文档
├── mi_bl_helper/              # 零依赖 CLI 工具包
│   ├── checks.py              # doctor / adb / fastboot 只读诊断
│   ├── checklist.py           # 解锁前安全清单
│   ├── cli.py                 # 命令行与交互菜单
│   ├── error_db.py            # 官方错误码离线库
│   └── ntp_clock.py           # SNTP 北京时间校时
├── tests/                     # 单元测试
├── LICENSE                    # MIT License
└── pyproject.toml
```

## 官方资源链接

- 小米官方解锁工具下载（Mi Unlock）：[https://en.miui.com/unlock/](https://en.miui.com/unlock/)
- Android 官方 Platform Tools（adb / fastboot）：[https://developer.android.com/tools/releases/platform-tools](https://developer.android.com/tools/releases/platform-tools)

## 开发与测试

```bash
python3 -m compileall -q mi_bl_helper tests
python3 -m unittest discover -s tests -v
```

## 开源协议

[MIT License](./LICENSE)
