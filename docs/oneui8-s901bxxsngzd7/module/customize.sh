#!/system/bin/sh
[ "$(getprop ro.build.version.oneui)" = "80000" ] || abort "Requires One UI 8; not for AOSP or Flyme."
[ "$(getprop ro.product.system.manufacturer)" = "samsung" ] || abort "Samsung framework required."
[ -f /system/etc/permissions/privapp-permissions-com.sec.android.app.samsungapps.xml ] || abort "Galaxy Store privileged permission allowlist required."
ui_print "Installs store, identity, network fix, audio effects config, UI sound level, Bixby Wakeup and CSC."
REPLACE="/system/app/MagiskManager /system/app/GalaxyStore"
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$MODPATH/post-fs-data.sh" 0 0 0755
set_perm "$MODPATH/service.sh" 0 0 0755
set_perm "$MODPATH/uninstall.sh" 0 0 0755
