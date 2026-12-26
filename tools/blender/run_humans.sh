W="$(cygpath -m $TEMP)/cof"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; O="$(cygpath -m "$PWD/../../client/public/assets/humans")"
python make_atlases.py $W/atlas >/dev/null
for g in m_karim,m_tarek,m_hassan,m_basha,m_haj m_nubi,m_sayed,m_shady,m_police,f_nour f_mona,f_heba,f_tant,f_dina; do
 "$BL" -b -P make_humans.py -- $W/atlas $O $g 2>&1 | grep "^DONE\|FAIL\|Error" & done; wait
"$BL" -b -P preview.py -- $W/h1.png $O/m_{karim,tarek,hassan,basha,haj,nubi,sayed}.glb >/dev/null 2>&1 &
"$BL" -b -P preview.py -- $W/h2.png $O/m_{shady,police}.glb $O/f_{nour,mona,heba,tant,dina}.glb >/dev/null 2>&1 & wait; du -sh $O
