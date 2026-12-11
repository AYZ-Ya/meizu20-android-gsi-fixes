#!/system/bin/sh
# Late-start service: settings provider must be ready before writing.
[ "$(getprop ro.build.version.oneui)" = "80000" ] || exit 0
[ "$(getprop ro.product.system.manufacturer)" = "samsung" ] || exit 0
n=0
while [ "$(getprop sys.boot_completed)" != "1" ]; do
  n=$((n + 1))
  [ "$n" -lt 120 ] || exit 1
  sleep 2
done
MODDIR=${0%/*}
MANAGER_APK="$MODDIR/manager/MagiskManager.apk"
{
  settings put global captive_portal_http_url http://connect.rom.miui.com/generate_204 &&
  settings put global captive_portal_https_url https://connect.rom.miui.com/generate_204 &&
  echo 'Network validation endpoints applied.'
  manager_path="$(pm path com.topjohnwu.magisk 2>/dev/null)"
  case "$manager_path" in
    *'/data/app/'*) echo 'Magisk manager is already a user application; preserving it.' ;;
    *'/system/'*|*'/system_ext/'*|*'/product/'*)
      echo 'Magisk manager still has a system APK. Remove or mask it before installing as user.' ;;
    *)
      if [ -f "$MANAGER_APK" ]; then
        pm install -r --user 0 "$MANAGER_APK"
      else
        echo 'Magisk manager installation resource is absent.'
      fi
      ;;
  esac
} > "$MODDIR/network-fix.log" 2>&1
