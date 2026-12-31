B=/tmp/claude-0/s/085304137031/scratchpad/bpy52/bin/python
D=/tmp/claude-0/s/085304137031/scratchpad/v52/herobrine2
cd $D
SHOT=full $B hb2.py -- $D/hb_full.png 1920 1080 48 > f_full.log 2>&1
SHOT=close $B hb2.py -- $D/hb_close.png 1920 1080 48 > f_close.log 2>&1
SHOT=pair $B hb2.py -- $D/steve_hb.png 1920 1080 48 > f_pair.log 2>&1
cd ../thumb
V2=1 HERO=steve PX=0.9 PY=4.0 PYAW=22 HX=-0.8 HY=4.55 LX=1.0 LY=9.8 KEY=40 EXPR=scared FR=2 TZ=1.95 AFWD=50 AELB=60 AABD=34 $B thumb.py -- /tmp/claude-0/s/085304137031/scratchpad/v52/thumb/thumb_clean_v2.png 1920 1080 64 > v2final.log 2>&1
echo ALLDONE > $D/final_done
