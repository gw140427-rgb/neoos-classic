#!/usr/bin/env bash
# Read-only NeoOS LFS build-host preflight. No installs, downloads, or writes.
set -u

printf '%s\n' 'NeoOS PC Edition — LFS preflight (read-only)'
printf 'Kernel: '; uname -sr 2>/dev/null || printf '%s\n' 'unknown'
printf 'Architecture: '; uname -m 2>/dev/null || printf '%s\n' 'unknown'

if [[ -r /proc/meminfo ]]; then
  awk '/^MemTotal:/ {printf "RAM total: %.1f GiB\n", $2/1048576} /^MemAvailable:/ {printf "RAM available: %.1f GiB\n", $2/1048576}' /proc/meminfo
else
  printf '%s\n' 'RAM: /proc/meminfo unavailable'
fi

printf '%s\n' 'Disk space for current directory:'
df -h . 2>/dev/null || printf '%s\n' 'df unavailable'

printf '%s\n' 'Tool availability:'
for tool in bash gcc g++ make bison perl python3 tar xz gzip patch awk sed findmnt git sha256sum; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '  [available] %s\n' "$tool"
  else
    printf '  [missing]   %s\n' "$tool"
  fi
done

case "$(uname -m 2>/dev/null || true)" in
  x86_64) printf '%s\n' 'Architecture check: x86_64 host detected.' ;;
  *) printf '%s\n' 'Architecture check: LFS PC build target is x86_64; use a suitable x86_64 build host or explicitly configure a cross-build.' ;;
esac

printf '%s\n' 'No files were created or modified. No packages were installed. No services were stopped.'
