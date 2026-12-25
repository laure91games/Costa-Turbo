cd /home/claude/microsoft/microsoft-rocketbox; O=/home/claude/pc/playa/src
g(){ [ -s "$O/$2" ] || git show "HEAD:$1" > "$O/$2"; }
git ls-tree -r --name-only HEAD Assets/Avatars/Adults Assets/Avatars/Professions > /tmp/lista.txt
for a in Female_Adult_01 Female_Adult_13 Female_Adult_14 Female_Party_02 Male_Adult_03 Male_Adult_05 Male_Adult_12 Male_Adult_13 Sports_Male_03; do
 grep "/$a/Export/$a.fbx\$" /tmp/lista.txt | while read p; do g "$p" "$a.fbx"; done
 grep "/$a/Textures/.*_\(body\|head\|opacity\)_color.tga" /tmp/lista.txt | while read p; do g "$p" "$a--$(basename $p)"; done
done
S=Assets/Animations/all_animations_max_motextr_static; X=Assets/Animations/all_animations_max_motextr_xy
for s in f m; do for c in idle_neutral_01 idle_neutral_03 idle_look_around_01 idle_look_around_02 idle_touch_hair_01 gestic_talk_neutral_02 gestic_talk_relaxed_01 gestic_listen_neutral_01 gestic_laugh_low wave_01 wave_02 drink_idle cell_phone_textmessage crouch_idle claphands_01 cheer_01 take_picture sit_chair_idle_relaxed_01; do g "$S/${s}_$c.max.fbx" "${s}_$c.fbx"; done
for c in walk_neutral walk_stroll_01 run_slow_01; do g "$X/${s}_$c.max.fbx" "${s}_$c.fbx"; done; done
echo LISTO
