#!/bin/bash
# render_all.sh <kok> <yuzde> <spp> [cekimler...]  -- her cekim ayri Blender sureci, var olan kareler atlanir
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; R=$1; P=$2; S=$3; shift 3; cd "$(dirname "$0")"
for s in ${@:-home cosmos voxel ink abyss penrose montage final}; do "$B" -b --factory-startup -P render_cli.py -- $s all $P $S "$R" 2>&1 | grep -E "^(BITTI|Trace|.*Error)|kare" ; done; echo HEPSI_BITTI
