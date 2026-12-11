#!/system/bin/sh
exec > /metadata/gsi/dsu_prepare.log 2>&1
expected=1b2bb136a4de20830e92ed78d915edf0245f886a4c111526fdf63b6c1c798fa1
actual=$(sha256sum /apex/com.android.tethering/etc/bpf/mainline/netd.o)
case "$actual" in "$expected "*) ;; *) echo "Unexpected original netd.o; refusing override"; exit 1;; esac
mount -o bind /system/dsu_tethering_compat /apex/com.android.tethering || exit 1
sha256sum /apex/com.android.tethering/etc/bpf/mainline/netd.o
expected_vib=e47c62e133c3dd42082434a5a2e7f1463f0e7ee19a07d9955c34049a9c9352bd
actual_vib=$(sha256sum /vendor/lib64/vendor.qti.hardware.vibrator.impl.so)
case "$actual_vib" in "$expected_vib "*) ;; *) echo "Unexpected original vibrator HAL; refusing override"; exit 1;; esac
if [ ! -x /system/etc/meizu20_compat/magiskpolicy ]; then
    echo "Required Magisk policy tool is unavailable"; exit 1
fi
/system/etc/meizu20_compat/magiskpolicy --live "allow hal_vibrator_default vib_strength_sysfs dir { search getattr open read }" "allow hal_vibrator_default vib_strength_sysfs file { open read write getattr }" || exit 1
chown system:system /sys/class/meizu/motor/state /sys/class/meizu/motor/duration /sys/class/meizu/motor/activate
chmod 0660 /sys/class/meizu/motor/state /sys/class/meizu/motor/duration /sys/class/meizu/motor/activate
mount -o bind /system/etc/meizu20_compat/vendor.qti.hardware.vibrator.impl.so /vendor/lib64/vendor.qti.hardware.vibrator.impl.so || exit 1
sha256sum /vendor/lib64/vendor.qti.hardware.vibrator.impl.so
