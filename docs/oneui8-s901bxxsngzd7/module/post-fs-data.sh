#!/system/bin/sh
[ "$(getprop ro.build.version.oneui)" = "80000" ] || exit 0
[ "$(getprop ro.product.system.manufacturer)" = "samsung" ] || exit 0
resetprop -n ro.product.model SM-S9010
resetprop -n ro.product.brand samsung
resetprop -n ro.product.manufacturer samsung
resetprop -n ro.product.device r0q
resetprop -n ro.product.name r0qzcx
resetprop -n ro.csc.sales_code CHC
resetprop -n ro.csc.countryiso_code CN
resetprop -n persist.omc.sales_code CHC
