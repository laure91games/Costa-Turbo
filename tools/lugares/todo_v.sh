cd /home/claude/geo; python3 funde.py vig && python3 empaca_costa.py vig .03 && python3 rehaz.py vig && python3 empaca.py vig && cp ../pc/site/data/vigo.json ../pc/site/data/vigo_t.json ../pc/site/data/suelo_vigo.webp ../costa-turbo/data/ && python3 fotoV.py && python3 -c "
import cv2
D='/home/claude/costa-turbo/data/'
im=cv2.imread(D+'foto_vigo.webp',-1);cv2.imwrite(D+'m/foto_vigo.webp',cv2.resize(im,(2048,1846),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,78]);im=cv2.imread(D+'suelo_vigo.webp');cv2.imwrite(D+'m/suelo_vigo.webp',cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88])" && echo LISTO vigo
