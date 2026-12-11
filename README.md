# MEIZU 20 · Android 17 GSI 兼容修复

English summary below.

面向 MEIZU 20 的 AOSP Android 17 DSU 适配，解决启动回退、手势导航缺失和震动无输出，并调整状态栏开孔、边距及图标比例。仓库提供设备上已采用的修复方法、补丁脚本、运行时资源叠加层（RRO）和验证记录。

## 版本与下载

| Android GSI | 构建 ID / 构建号 | 修复资料 | 官方基础镜像 |
| --- | --- | --- | --- |
| Android 17 QPR3 Beta 3 GSI | `DP11.261016.003` / `16708287` | [Release](https://github.com/AYZ-Ya/meizu20-android17-gsi-fixes/releases/tag/dp11.261016.003-16708287) | [ARM64、无 GMS，约 1.19 GB](https://dl.google.com/developers/android/cinnamonbun/images/gsi/aosp_arm64-exp-DP11.261016.003-16708287-d735a3b1.zip) |

## 实机基线

| 项目 | 已验证环境 |
| --- | --- |
| 设备与宿主 | MEIZU 20 · Flyme 10.5.5.1A · vendor SDK 33 |
| 内核与启动环境 | Linux 5.15.94 · Magisk 30.7 |
| GSI | AOSP ARM64 Android 17 · DP11.261016.003 / 16708287 |
| 安装方式 | DSU Sideloader Plus 1.0.0 (228) · Root 模式 |

## 已采用的修复

| 问题 | 方案 |
| --- | --- |
| ZIP 安装后重启回 Flyme | 直接安装仅含 system 的 `.img.gz`，避开原版安装器误收 `vbmeta.img` 的问题。另附安装器源码补丁。 |
| `bpfloader-failed` | 将 14 处返回值未被使用的 BPF atomic fetch-add 改为普通 atomic add，在加载前挂载同版本 tethering APEX 内容。 |
| 相机监听注册导致 SystemServer 重启 | 在 `cameraserver` 中仅对可选 Binder 冻结回调的 `-ENOSYS` 返回做兼容处理。 |
| 侧滑返回、上滑多任务不可用 | 通过框架 RRO 恢复导航区域，并默认启用手势导航。 |
| 状态栏位置及比例 | 高度 116 px，匹配居中开孔。左侧和顶部参考 Flyme，右侧保留原 GSI 的 4 dp 边距，主要文字和图标约为原尺寸的 85%。 |
| 震动无输出 | 将高通震动 HAL 指向魅族马达节点，补充所需权限，通过 `duration` / `activate` 提供基础定时震动。 |

实机确认 Android 17 启动完成、Wi-Fi、返回与多任务手势、状态栏和基础震动正常。v1.0 完成过全新 DSU 安装，v1.1 在现有 DSU 中应用并重启验证，导出的压缩包通过 ext4 与 gzip 检查。相机补丁验证了启动时的监听注册兼容性，拍照、蜂窝网络、蓝牙和指纹仍待单独验证。

## 使用与复现

- [修复原理与镜像集成](docs/integration.md) 记录输入文件、补丁、目标位置及启动顺序。
- [DSU 安装与验证](docs/validation.md) 记录安装、返回 Flyme 和验证方法。
- [patches/](patches/) 提供二进制补丁脚本、SHA-256 记录及安装器源码补丁。
- [boot/](boot/) 与 [overlays/](overlays/) 提供启动配置及两套 RRO 源码。

本仓库提供修复资料。基础镜像取自 Google 的 [GSI 发布页](https://developer.android.com/topic/generic-system-image/releases)，安装使用 [DSU Sideloader Plus](https://github.com/yangFenTuoZi/DSU-Sideloader-Plus)。

## English summary

Compatibility fixes for the AOSP Android 17 ARM64 GSI (DP11.261016.003 / 16708287) on the MEIZU 20 via Dynamic System Updates. The repository documents the system-only install, kernel BPF compatibility, optional camera Binder callback handling, gesture navigation, status bar overlays, and timed haptics. Verified on Flyme 10.5.5.1A with Linux 5.15.94 and Magisk 30.7.

## 许可证

仓库代码和文档采用 [Apache-2.0](LICENSE)。AOSP、DSU Sideloader Plus、Magisk 及设备厂商组件沿用各自的许可。
