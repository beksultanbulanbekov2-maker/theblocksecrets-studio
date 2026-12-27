#!/bin/bash
cd "$(dirname "$0")"
for s in $(cat prev/listA prev/listB) s11a s11b s11c s11d s11e s12a s12b s12c s12d s13a s13b s14a s14b s14c s14d s14e; do
  [ -f plan/$s.json ] || nice -n 15 ../bpy52/bin/python render_shot.py -- $s plan 10 10 1 plan > /dev/null 2>&1 || echo "FAIL $s"
done
ls plan/*.json | wc -l
