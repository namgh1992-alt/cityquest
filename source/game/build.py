import pathlib
src=pathlib.Path('/home/claude/game/src')
js='\n'.join((src/f).read_text() for f in ['icons_pos.js','data.js','ext_lmanim.js','world.js','game.js','ext_render.js','ext_transit.js','ext_ships.js','ext_systems.js','ext_village.js','ext_city.js','ui.js','ui2.js','ext_touch.js'])
html=(src/'shell.html').read_text().replace('/*__JS__*/',js)
pathlib.Path('/home/claude/game/game.html').write_text(html)
import base64, io
from PIL import Image
def b64(path, w):
    im=Image.open(path); im=im.resize((w, round(im.height*w/im.width)), Image.LANCZOS); buf=io.BytesIO(); im.save(buf,'PNG',optimize=True); return 'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
login=(src/'login.html').read_text().replace('__ICON__',b64('/home/claude/game/brand/icon.png',96)).replace('__FULL__',b64('/home/claude/game/brand/full.png',200)).replace('__SKIN1__','skin_start.webp').replace('__SKIN2__','skin_login.webp').replace('__SHOT__','data:image/jpeg;base64,'+__import__('base64').b64encode(open('/home/claude/game/brand/shot.jpg','rb').read()).decode())
pathlib.Path('/home/claude/game/index.html').write_text(login)
print(len(html))
