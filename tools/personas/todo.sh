cd /home/claude/pc/rb && python3 build.py 2>/dev/null | grep -E "mano|muñeca" && python3 ropa.py | grep -E "separ" && python3 final3.py 2>&1 | grep -E "Error|MB|oreja"
