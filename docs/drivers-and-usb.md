# 驱动安装、Linux udev 规则与 USB 断连修复

## 1. 下载 Android Platform Tools

使用 `mi-bl-helper doctor` / `info` / `fastboot` 前，请先从 Google 官方下载 Platform Tools 并加入 `PATH`：
- 官方地址：[https://developer.android.com/tools/releases/platform-tools](https://developer.android.com/tools/releases/platform-tools)
- macOS 快捷安装：`brew install android-platform-tools`
- Ubuntu / Debian：`sudo apt install adb fastboot`

## 2. Windows 驱动与 AMD USB 断连问题

### 安装驱动
- 打开官方 **Mi Unlock** 解压目录，运行自带的 `driver_install.exe`（或通过右上角齿轮图标检查驱动）。
- 若设备管理器中出现黄色感叹号 **Android** 设备，右键选择「更新驱动程序 → 浏览我的电脑 → 让我从计算机上的可用驱动程序列表中选取 → Android Bootloader Interface」。

### 解决 `Press any key to shutdown` / Fastboot 秒断
常见于 **USB 3.0 / AMD Ryzen** 平台：
1. 优先将手机插到**机箱主板后置 USB 2.0（通常为黑色）接口**。
2. 更换原装或高质量支持数据传输的 USB-A 转 USB-C 数据线。
3. 若主板仅有 USB 3.x 接口，可串接一个外置 **USB 2.0 Hub** 作为过渡。
4. 避免使用虚拟机直通或 WSL 默认环境；WSL 用户若确需使用，需单独配置 `usbipd-win`。

## 3. Linux `udev` 规则配置

在 Linux 上执行 `fastboot devices` 若出现 `no permissions`，可创建规则文件（小米 USB VID 为 `2717`，Google Fastboot 通用 VID 为 `18d1`）：

```bash
sudo tee /etc/udev/rules.d/51-xiaomi-android.rules <<'EOF'
# Xiaomi / Redmi / POCO
SUBSYSTEM=="usb", ATTR{idVendor}=="2717", MODE="0666", GROUP="plugdev", TAG+="uaccess"
# Google Fastboot
SUBSYSTEM=="usb", ATTR{idVendor}=="18d1", MODE="0666", GROUP="plugdev", TAG+="uaccess"
EOF

sudo udevadm control --reload-rules
sudo udevadm trigger
```

完成后重新拔插数据线，再运行 `mi-bl-helper doctor` 验证。
