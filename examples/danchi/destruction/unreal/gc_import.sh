#!/bin/bash
# imp.sh <variant bgeo name without _pieces> <outname> <bars 0|1|2> [src dir] [look new|worn|decayed]: Houdini Engine bake, then fitted convex hulls
U=/d/HocusPocus-work/ue
SRC=${4:-D:/HocusPocus-work/slice/out/v1}
A=$U/DanchiSlice/Content/Slice/GC/$2.uasset
# both must go first: a changed .hdalc does not replace the loader already in the project, and the bake does not
# replace a collection that exists (it dies on an editor assertion before saving, and the old asset stays)
rm -f $U/DanchiSlice/Content/Slice/GC/slice_gc_*.uasset $U/DanchiSlice/Content/Slice/HDA/slice_gc.uasset $A
powershell -ExecutionPolicy Bypass -File $U/scripts/run_ue.ps1 -Tag import_$2 -Cmd -TimeoutMin 20 -UeArgs "-run=pythonscript -script=\"D:/HocusPocus-work/ue/scripts/import_slice.py $SRC/$1_pieces.bgeo.sc $2 0 $3 ${5:-decayed}\"" | tail -1
rm -f $U/DanchiSlice/Content/Slice/GC/slice_gc_*.uasset
if [ ! -f $A ]; then echo "IMPORT FAILED: no $A"; exit 1; fi
powershell -ExecutionPolicy Bypass -File $U/scripts/run_ue.ps1 -Tag fixgc -Cmd -UeArgs "-run=pythonscript -script=\"D:/HocusPocus-work/ue/scripts/fix_gc.py /Game/Slice/GC/$2\"" | tail -1
grep "FIXGC" $(ls -t $U/logs/fixgc-*.log | head -1) | cut -c58-260
ls -la --time-style=+%H:%M:%S $A | cut -c24-
