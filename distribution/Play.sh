#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
root=$PWD
engine="$root/engine/spring"
if [ -d "$root/Contents" ]; then
  engine="$root/Contents/MacOS/spring"
  export VK_DRIVER_FILES="$root/Contents/Resources/kosmickrisp_mesa_icd.aarch64.json"
  export VK_ICD_FILENAMES="$VK_DRIVER_FILES"
  export GALLIUM_DRIVER=zink
  export FONTCONFIG_FILE="$root/Contents/Resources/fontconfig.conf"
fi
printf 'Zero-K data directory containing maps and games or packages (paste path without quotes)\n'
IFS= read -r data
data=${data%/}
[ -d "$data" ] || { echo 'Data directory missing'; exit 1; }
data=$(cd "$data" && pwd -P)
if [[ "$data" == *:* || "$root" == *:* || "$data" == "$root"* ]]; then
  echo "Choose a separate data directory and avoid colons in paths."; exit 1
fi
printf 'Installed map title [TitanDuel 2.2]\n'
IFS= read -r map
profile="$root/profile"
mkdir -p "$profile"
cd "$profile"
export SPRING_DATADIR="$root/engine:$data" SPRING_ISOLATED="$profile" SPRING_WRITEDIR="$profile" XDG_CACHE_HOME="$profile/cache"
exec "$engine" --isolation --isolation-dir="$profile" --write-dir="$profile" --config="$profile/springsettings.cfg" --game="FRUIT Spatial Audio v0.2.0" --map="${map:-TitanDuel 2.2}"
