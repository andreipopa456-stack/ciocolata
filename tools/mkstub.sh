#!/bin/bash
# skia-python links libEGL/libGL but only CPU raster is used here; build no-op stubs locally.
set -e; D=$(cd "$(dirname "$0")/.." && pwd)/.libs; mkdir -p "$D"; cd "$D"
SO=$(python3 -c "import importlib.util;print(importlib.util.find_spec('skia').origin)")
nm -D --undefined-only "$SO" | awk '/ (egl|gl|GL)/{print $2}' | sed 's/@.*//' | sort -u | awk '{print "long " $1 "(void){return 0;}"}' > stub.c
gcc -shared -fPIC -o libEGL.so.1 stub.c && cp libEGL.so.1 libGL.so.1
