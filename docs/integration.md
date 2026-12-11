# 修复原理与镜像集成

以 MEIZU 20 的 Flyme 10.5.5.1A 和 AOSP ARM64 `DP11.261016.003 / 16708287` 为基线。以下路径均以解包后的 Android 镜像根目录为准。需准备 Linux、Python 3、e2fsprogs、AAPT2、apksigner、签名密钥和对应固件。相机脚本另需 `pyelftools` 和 `capstone`（验证使用 Capstone 4）。

## 1. 使用 system-only 镜像

原始 ZIP 为 `aosp_arm64-exp-DP11.261016.003-16708287-d735a3b1.zip`，SHA-256 为 `d735a3b11fe1b76a736f325f5500f7211167642fe2ed39dae0cf530d1cf51436`。从中提取 `system.img`。如为 Android sparse 格式，用 `simg2img` 转为 raw ext4。

DSU Sideloader Plus 1.0.0 (228) 的 ZIP 分区过滤把 `vbmeta.img` 解析成 `img`，导致 DSU 装入额外的 vbmeta 分区。该设备启动时无法解析对应的 `/vbmeta`，在 first-stage init 阶段回退。成功方案是直接安装单一 system `.img.gz`。[安装器源码补丁](../patches/dsu-sideloader-plus/skip-unsupported-partitions.patch) 可应用于上游提交 [`baa856f`](https://github.com/yangFenTuoZi/DSU-Sideloader-Plus/commit/baa856f2031699ed48be9de7570b2eadf2cde45a)，将过滤逻辑改为读取扩展名前的分区名。实机使用的是单镜像方案。

## 2. 生成二进制补丁

在工作目录准备以下输入。执行脚本前，对照 [proofs](../patches/proofs/) 中的 `original_sha256` 核对输入；执行后核对 `patched_sha256`。

| 输入文件名 | 提取位置 | 脚本输出 |
| --- | --- | --- |
| `netd.original.o` | tethering APEX 内的 `etc/bpf/mainline/netd.o` | `netd.compat.o` |
| `cameraserver.original` | GSI 的 `/system/bin/cameraserver` | `cameraserver.compat` |
| `vibrator_impl_reference.so` | Flyme 的 `/vendor/lib64/vendor.qti.hardware.vibrator.impl.so` | `vibrator_impl_compat.so` |

```sh
python3 /path/to/repo/patches/patch_netd_bpf.py
python3 /path/to/repo/patches/patch_camera.py
python3 /path/to/repo/patches/patch_vibrator.py
```

- **BPF**。从 GSI 的 `/system/apex/com.android.tethering.capex` 提取 `original_apex`，再提取并以只读方式挂载其中的 `apex_payload.img`。将完整 payload 树复制到镜像的 `/system/dsu_tethering_compat/`，保留链接、权限和适用的 SELinux 标签，将其中的 `etc/bpf/mainline/netd.o` 替换为补丁结果。脚本逐处检查返回值的寄存器活性，去掉 14 条指令的 `BPF_FETCH` 位并保留原子加法。启动时使用目录 bind mount，让加载器和 BPF 对象来自同一文件系统，满足加载器的设备检查。
- **相机**。用 `cameraserver.compat` 替换 GSI 中的相机服务二进制，保留原权限、属主和 `cameraserver_exec` 标签。补丁只将可选的 Binder `addFrozenStateChangeCallback` 返回 `-ENOSYS` 时转换为成功，保留死亡通知注册和其他错误处理。
- **震动**。将输出放到 `/system/etc/meizu20_compat/vendor.qti.hardware.vibrator.impl.so`，设置 `vendor_file` 标签。补丁将 LED 后端路径从 `/sys/class/leds/vibrator` 改为 `/sys/class/meizu/motor`。运行时仅给震动 HAL 补充马达节点所需的 SELinux 权限。定时震动由 `duration` / `activate` 驱动。

## 3. 接入启动流程

| 源文件 | 镜像位置 |
| --- | --- |
| [boot/dsu_prepare.sh](../boot/dsu_prepare.sh) | `/system/etc/dsu_prepare.sh` |
| [boot/dsu_prepare.rc](../boot/dsu_prepare.rc) | `/system/etc/init/dsu_prepare.rc` |
| [boot/netbpfload.patch](../boot/netbpfload.patch) | 应用于 `/system/etc/init/netbpfload.rc` |

从当前 Magisk 30.7 环境取得 ARM64 `magiskpolicy`，放到 `/system/etc/meizu20_compat/magiskpolicy`，使用 `0755` 和 `system_file` 标签。宿主 Magisk 提供 init 服务所需的 `magisk` SELinux 域。脚本先匹配原始 BPF 和 HAL 文件的哈希，再建立相应挂载；init 顺序为 `dsu_prepare` → 重启震动服务 → `bpfloader`。挂载只在 GSI 运行时生效，Flyme vendor 镜像继续提供原版文件。启动日志写入 `/metadata/gsi/dsu_prepare.log`，每次覆盖。

## 4. 构建并安装 RRO

使用支持 Android 17 资源表的 AAPT2（验证版本 `9.5.0-16666295`）和该 GSI 自带的 `/system/framework/framework-res.apk`。在仓库根目录运行，先设置 `FRAMEWORK_RES` 和 `KEYSTORE` 指向准备好的资源 APK 和签名密钥。

```sh
mkdir -p build
for name in Meizu20Hardware Meizu20SystemUI; do
    src="overlays/$name"
    aapt2 compile --dir "$src/res" -o "build/$name-res.zip"
    aapt2 link --manifest "$src/AndroidManifest.xml" -I "$FRAMEWORK_RES" \
        -o "build/$name-unsigned.apk" "build/$name-res.zip"
    apksigner sign --ks "$KEYSTORE" --out "build/$name.apk" "build/$name-unsigned.apk"
done
```

每个 APK 放入 `/system/product/overlay/<名称>/<名称>.apk`。将 [overlays/config.xml](../overlays/config.xml) 的配置合并进 `/system/product/overlay/config/config.xml`，已有同名包时更新条目。始终将两个不可变 RRO 放在可变条目前面，并启用可变的手势导航叠加层。硬件 RRO 提供导航区域、栏高和开孔坐标；SystemUI RRO 单独调整内边距及文字图标尺寸。参见 [AOSP RRO 文档](https://source.android.com/docs/core/runtime/rros)。

## 5. 打包验证

在独立的 raw ext4 镜像副本中集成上述文件。原镜像若启用了 ext4 `shared_blocks`，先在卸载状态扩容到 3 GiB，并用 `e2fsck -E unshare_blocks` 解除共享块，再以读写方式挂载。完成后保留镜像中文件的属主、权限和 SELinux 标签，卸载并检查：

```sh
e2fsck -fn system.img
gzip -c system.img > meizu20-android17-system.img.gz
gzip -t meizu20-android17-system.img.gz
sha256sum meizu20-android17-system.img.gz
```

接下来按 [DSU 安装与验证](validation.md) 操作。
