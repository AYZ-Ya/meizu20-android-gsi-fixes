#!/system/bin/sh
[ "$(getprop ro.build.version.oneui)" = "80000" ] || exit 0
[ "$(getprop ro.product.system.manufacturer)" = "samsung" ] || exit 0
# These keys were absent before the original repair. Do not undo later edits.
[ "$(settings get global captive_portal_http_url)" != "http://connect.rom.miui.com/generate_204" ] || settings delete global captive_portal_http_url
[ "$(settings get global captive_portal_https_url)" != "https://connect.rom.miui.com/generate_204" ] || settings delete global captive_portal_https_url
