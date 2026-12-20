#!/usr/bin/env bash
# One new attempt per directory. Preserve native diagnostics, also on failure.
set -eu
out=$1
shift
mkdir "$out"
date -u +%FT%TZ > "$out/start"
printf '%q ' "$@" > "$out/command"
free -b > "$out/memory"
nvidia-smi -i 0 --query-gpu=timestamp,memory.used,memory.free,utilization.gpu,temperature.gpu --format=csv,nounits --loop-ms=250 > "$out/gpu.csv" &
gpu=$!
vmstat -t 10 > "$out/vmstat" &
vm=$!
finish() {
    status=$?
    kill "$gpu" "$vm" 2>/dev/null || true
    wait "$gpu" "$vm" 2>/dev/null || true
    free -b >> "$out/memory"
    date -u +%FT%TZ > "$out/end"
    echo "$status" > "$out/exit"
}
trap finish EXIT
/usr/bin/time -v -o "$out/time" "$@" > "$out/report.json" 2> "$out/backend.log"
