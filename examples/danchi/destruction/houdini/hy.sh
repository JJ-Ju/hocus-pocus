#!/bin/bash
# usage: hy.sh <script.py> [args]   (my own headless Houdini; scratch prefs; neutral cwd)
SL="D:/HocusPocus-work/slice"
cd "$SL/cwd"
export HOUDINI_USER_PREF_DIR="$SL/prefs/houdini__HVER__"
export PYTHONDONTWRITEBYTECODE=1
export HOUDINI_NO_ENV_FILE=1
"C:/Program Files/Side Effects Software/Houdini 22.0.466/bin/hython.exe" "$@"
