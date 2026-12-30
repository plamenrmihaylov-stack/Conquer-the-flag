#!/usr/bin/env bash
# Install a bounded, user-only WSL/Linux timer for a dated Stage05 series.
set -euo pipefail
series=${1:?provide series start date YYYYMMDD}
[[ "$series" =~ ^[0-9]{8}$ ]]
root=$(cd "$(dirname "$0")/.." && pwd)
[[ "$root" =~ ^/[a-zA-Z0-9_./-]+$ && -f "$root/ffc/ffc.h" ]]
name="ffc-stage05-$series"
units="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
mkdir -p "$units"
service="$units/$name.service"
timer="$units/$name.timer"
if [[ -e "$service" || -e "$timer" ]]; then
    echo "Unit already exists, refusing to overwrite." >&2
    exit 1
fi
date -u -d "$series" +%F >/dev/null
set -C
cat >"$service" <<UNIT
[Unit]
Description=Checked FFC Stage05 daily validation $series
[Service]
Type=oneshot
WorkingDirectory=$root
ExecStart=/usr/bin/python3 -B Stage05/daily.py --ffc ffc --root Stage05/stress_test_results --series $series
NoNewPrivileges=yes
TimeoutStartSec=45min
UNIT
{
    echo '[Unit]'
    echo "Description=Check Stage05 validation windows for $series"
    echo '[Timer]'
    for i in {0..7}; do
        echo "OnCalendar=$(date -u -d "$series +$i days" +%F) *:00,30:00 UTC"
    done
    echo 'Persistent=true'
    echo 'AccuracySec=30s'
    echo '[Install]'
    echo 'WantedBy=timers.target'
} > "$timer"
systemd-analyze --user verify "$service" "$timer"
systemctl --user daemon-reload
systemctl --user enable --now "$name.timer"
systemctl --user list-timers "$name.timer" --no-pager
