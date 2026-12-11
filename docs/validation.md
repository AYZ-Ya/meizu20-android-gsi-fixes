# DSU 安装与验证

## 安装修复后的镜像

1. 按[集成指南](integration.md)准备单一 system `.img.gz`。
2. 在 Flyme 中打开 [DSU Sideloader Plus](https://github.com/yangFenTuoZi/DSU-Sideloader-Plus)，选择 Root 模式并直接载入该文件。
3. 如需移除旧 DSU，先备份其中的数据。移除 DSU 会清除该实例的用户空间。
4. 等待安装完成，再选择「重启到 DSU」。本次验证使用了 2 GiB 的 DSU 用户空间。
5. 单次 DSU 启动后正常重启即可返回 Flyme。启用持续启动时，可通过 DSU 通知返回原系统。

## 验证启动和交互

在 GSI 中启用 USB 调试并授权电脑后运行：

```sh
adb shell getprop ro.system.build.fingerprint
adb shell getprop sys.boot_completed
adb shell getprop bpf.progs_loaded
adb shell settings get secure navigation_mode
```

系统指纹应含 `17/DP11.261016.003/16708287`。后三项预期为 `1`、`1`、`2`。使用 system 指纹可避免宿主属性覆盖造成误判。

连接 Wi-Fi，试用侧滑返回和上滑停顿进入多任务，并检查状态栏是否避开开孔。可通过 Android 震动服务验证 300 ms 定时脉冲，确认实际震动并正常停止：

```sh
adb shell cmd vibrator_manager synced -f -d DSU_haptics_check oneshot 300
```

## 已验证范围

v1.0 通过安装器全新安装；v1.1 的最终改动在现有 DSU 中经过重启验证，导出镜像通过 ext4 与 gzip 检查。Wi-Fi、手势、状态栏和基础震动已在实机确认。相机监听兼容修复已随系统启动验证，完整拍照、通话、移动数据、蓝牙、指纹、休眠及长期运行仍待测试。震动覆盖基础定时脉冲和系统回退效果。

如启动回退，优先检查上一轮内核日志中的 `vbmeta` 或 `bpfloader-failed`，以及有 Root 权限时可读取的 `/metadata/gsi/dsu_prepare.log`。若已进入系统动画，检查 logcat 中的 SystemServer 与 CameraService 记录。
