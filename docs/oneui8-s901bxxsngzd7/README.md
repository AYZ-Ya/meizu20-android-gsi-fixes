# One UI 8 GSI · S901BXXSNGZD7

面向 MEIZU 20 的 One UI 8（Android 16）DSU 适配，基于 AxisGSI 的 `OneUI8-16-r0s-S901BXXSNGZD7-30062026-AxisGSI.zip`。`S901BXXSNGZD7` 是基础固件标识，修复后在系统中使用 `SM-S9010` 身份和 `CHC` CSC。

[AxisGSI 原版下载](https://sourceforge.net/projects/axisgsiupdates/files/oneui/OneUI8-16-r0s-S901BXXSNGZD7-30062026-AxisGSI.zip/download) · [修复镜像与 Magisk 模块](https://github.com/AYZ-Ya/meizu20-android-gsi-fixes/releases/tag/oneui8-s901bxxsngzd7)

## 选择安装方式

| 当前环境 | 使用方式 |
| --- | --- |
| 准备全新安装 DSU | 下载并合并两个镜像分卷，使用 DSU Sideloader Plus 安装 `MEIZU20_OneUI8_Convenience_v1.3.img.gz`。 |
| 已运行对应 One UI 8 GSI，且已有 Magisk Root | 在 GSI 内通过 Magisk 安装 `MEIZU20_OneUI8_Convenience_Module_v1.0.zip`，保留当前 DSU 用户空间。 |

### 全新安装

1. 从 Release 下载两个 `.img.gz.partNN` 文件与 `SHA256SUMS.txt`，将分卷放在同一目录。
2. 按 `01`、`02` 的顺序逐字节合并。分卷是 gzip 文件的连续片段。

   Linux / macOS：

   ```sh
   cat MEIZU20_OneUI8_Convenience_v1.3.img.gz.part01 MEIZU20_OneUI8_Convenience_v1.3.img.gz.part02 > MEIZU20_OneUI8_Convenience_v1.3.img.gz
   ```

   Windows（在命令提示符 CMD 中执行）：

   ```bat
   copy /b MEIZU20_OneUI8_Convenience_v1.3.img.gz.part01+MEIZU20_OneUI8_Convenience_v1.3.img.gz.part02 MEIZU20_OneUI8_Convenience_v1.3.img.gz
   ```

3. 用 `sha256sum` 或 PowerShell 的 `Get-FileHash` 校验结果。合并后镜像 SHA-256 为 `758d015d447dcc6cce13cde72b4f927913645e65af8f7f09dddf7fdc10cf7696`。
4. 在 Flyme 用 DSU Sideloader Plus 的 Root 模式直接选取合并后的 `.img.gz`。系统分区解压后为 7 GiB，建议给 DSU 用户空间分配至少 8 GiB。移除旧 DSU 前先备份其中的数据。
5. 安装完成后重启到 DSU。镜像已集成主要修复。

### 现有 GSI 安装模块

在 One UI 8 内打开 Magisk，选择「模块 → 从本地安装」，选取完整 ZIP，重启 GSI。模块要求已有 Magisk Root、三星框架和 Galaxy Store 特权权限白名单。模块 ID 为 `meizu20_oneui_store_identity`，可覆盖同 ID 旧版。若之前用分体模块实现同样的覆盖，请先在 Magisk 中禁用这些分体模块，避免重复加载。

模块额外包含主输入端口的 16-bit 音频策略覆盖。禁用模块并重启可撤销文件覆盖；卸载脚本会清理由模块设置且当前仍匹配的联网检测地址。

## 实机验证通过的功能

| 功能 | 实测结果 |
| --- | --- |
| Galaxy Store 安装 | 迁移至特权应用目录后，系统授予 `INSTALL_PACKAGES`，可通过商店安装 Bixby 3.5.49.0。 |
| 联网检测 | 更换检测地址后，设备的 HTTP 和 HTTPS 探测均返回 204。 |
| Magisk 管理器 | 重装后的在用 GSI 中，确认管理器以用户应用安装。 |
| 系统声音 | 加入 `/system/etc/audio_effects_sec.xml` 后，实测重启及响铃时 audioserver 稳定，设备恢复声音。 |
| 系统 UI 音效 | 22 个音效的采样统一衰减 10 dB，用户确认按键和触摸音量改善。 |
| Bixby 初始化 | 补齐 CHC/CN CSC 后，用户确认能进入 Bixby。 |

以上结果来自在用 GSI 和分体修复。发布用 v1.3 镜像通过文件系统与压缩完整性检查，v1.0 模块通过 ZIP 与脚本检查。两个发布包的全新安装仍待实机验证。

## 修复实现

- **Galaxy Store**。将原签名商店 APK 放到 `/system/priv-app/GalaxyStore/`，遮蔽普通系统应用目录，使用基础 GSI 已有的权限白名单。
- **系统音频**。在 `/system/etc` 提供 `audio_effects_sec.xml`，解决音效配置缺失导致的 audioserver 重启。UI 音量通过衰减音频采样调整。
- **Bixby 初始化**。启动时设置 `ro.csc.sales_code=CHC`、`ro.csc.countryiso_code=CN`、`persist.omc.sales_code=CHC`。包内补齐 Bixby Wakeup 服务，供录音链路建立。
- **网络与管理器**。启动完成后设置联网检测地址，保留正常检测流程。Magisk 管理器 APK 放在应用扫描目录外，由 Package Manager 在启动后安装为用户应用。

[模块脚本](module/)提供安装环境检查、启动属性、延迟服务和卸载逻辑。整合镜像来自 AxisGSI 移植版，Samsung 组件沿用各自的许可。
