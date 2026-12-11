# MEIZU 20 · Android GSI 兼容修复

汇集 MEIZU 20 通过动态系统更新（DSU）运行 Android GSI 的实机兼容修复。每个 GSI 构建对应独立的 Release，提供经验证的修复方案、补丁、集成文档和实测结果。

## 版本与下载

| GSI 版本 | 构建 ID / 构建号 | 修复资料 | 上游镜像 |
| --- | --- | --- | --- |
| Android 17 QPR3 Beta 3 GSI | `DP11.261016.003` / `16708287` | [Release](https://github.com/AYZ-Ya/meizu20-android-gsi-fixes/releases/tag/dp11.261016.003-16708287) · [镜像集成](https://github.com/AYZ-Ya/meizu20-android-gsi-fixes/blob/dp11.261016.003-16708287/docs/integration.md) · [安装与验证](https://github.com/AYZ-Ya/meizu20-android-gsi-fixes/blob/dp11.261016.003-16708287/docs/validation.md) | [ARM64、无 GMS，约 1.19 GB](https://dl.google.com/developers/android/cinnamonbun/images/gsi/aosp_arm64-exp-DP11.261016.003-16708287-d735a3b1.zip) |
| One UI 8 GSI（Android 16 · AxisGSI） | `S901BXXSNGZD7` · r0s | [Release](https://github.com/AYZ-Ya/meizu20-android-gsi-fixes/releases/tag/oneui8-s901bxxsngzd7) · [安装与修复说明](docs/oneui8-s901bxxsngzd7/) | [AxisGSI 原版](https://sourceforge.net/projects/axisgsiupdates/files/oneui/OneUI8-16-r0s-S901BXXSNGZD7-30062026-AxisGSI.zip/download) |

按构建 ID 或构建号选择对应 Release，并查阅其中的实测 Flyme、内核及 Magisk 版本。二进制补丁按构建验证，应用前请核对该版本记录的输入文件 SHA-256。

## 当前已收录方案

Android 17 QPR3 Beta 3 的修复覆盖 DSU 启动、内核 BPF 与相机服务兼容、手势导航、状态栏和基础震动。实机确认可进入锁屏和桌面，Wi-Fi、手势、状态栏及定时震动正常。详细条件和结果见上表的 Release。

One UI 8 的方案覆盖 Galaxy Store 安装权限、联网检测、系统音频和 Bixby 初始化，提供可用于现有 GSI 的 Magisk 模块。两套方案均以 [DSU Sideloader Plus](https://github.com/yangFenTuoZi/DSU-Sideloader-Plus) 作为实测安装入口。

## English summary

Device-specific fixes for running Android GSIs on the MEIZU 20 via Dynamic System Updates. Use the build ID in the release index to find the matching patches, integration guide, and test results.

## 许可证

仓库代码和文档采用 [Apache-2.0](LICENSE)。AOSP、DSU Sideloader Plus、Magisk 及设备厂商组件沿用各自的许可。
