cd /home/claude/pc/hum
[ "$1" = cloth ] && (python3 beach.py male & python3 beach.py female; wait) | grep -c nivel
(python3 kit2.py male > /tmp/km.txt 2>&1 & python3 kit2.py female > /tmp/kf.txt 2>&1; wait); grep -hE "Error|vértices" /tmp/km.txt /tmp/kf.txt | grep -E "Error| hi " ; python3 final2.py 2>&1 | tail -1
