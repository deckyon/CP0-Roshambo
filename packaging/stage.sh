#!/usr/bin/env bash
set -euo pipefail

install -D -m 0644 roshambo.py "$STAGE$APP_INSTALL_DIR/roshambo.py"

tmp=$(mktemp)
cat >"$tmp" <<'LAUNCHER'
#!/bin/sh
exec python3 /usr/share/APPLaunch/apps/roshambo/roshambo.py "$@"
LAUNCHER
install -D -m 0755 "$tmp" "$STAGE$INSTALL_PREFIX/bin/roshambo"
rm -f "$tmp"

# Make sure the non-root launcher user can read everything installed.
chmod 0755 "$STAGE"
find "$STAGE/usr" -type d -exec chmod 0755 {} +
find "$STAGE/usr" -type f -exec chmod 0644 {} +
chmod 0755 "$STAGE$INSTALL_PREFIX/bin/roshambo"
