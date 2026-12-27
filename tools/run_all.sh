#!/bin/bash
# full 1080x1920 24fps server render of SH23, SH22, SH21 from the delivered kits (skips finished frames)
S=/tmp/claude-0/s/085304137031/scratchpad
for ID in SH23 SH22 SH21; do
  low=$(echo $ID | tr A-Z a-z); K=$S/$low/kit/${ID}_RTX_KIT; FR=$S/full/$ID/frames; mkdir -p $FR
  for sh in $(cat $K/engine/shots.txt | tr -d '\r'); do
    echo "== $ID $sh $(date +%H:%M)"
    $S/bpy52/bin/python $K/engine/render_shot.py -- $sh $FR 1080 1920 16 2>&1 | grep -E "^FRAME|Error|Traceback"
  done
  N=$(python3 -c "import json;print(json.load(open('$K/timeline.json'))['frames'])")
  C=$(ls $FR | grep -c png)
  echo "== $ID frames $C / $N"
  if [ "$C" -ge "$N" ] && [ ! -s $S/full/$ID/$ID.mp4 ]; then
    $S/bpy52/bin/python $K/assemble_ep.py -- $FR $S/full/$ID/$ID.mp4 1080 1920 2>&1 | tail -3
    echo "== $ID assembled $(date +%H:%M)"
  fi
done
echo ALLDONE
