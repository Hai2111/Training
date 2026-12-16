#!/bin/sh
# pcbops trên Linux/macOS: Python có module pcbnew của KiCad (thường là python3 hệ thống khi cài KiCad).
KIT="$(cd "$(dirname "$0")" && pwd)"
PY="${KICAD_PYTHON:-python3}"
unset PYTHONHOME
exec "$PY" "$KIT/pcbops/__main__.py" "$@"
