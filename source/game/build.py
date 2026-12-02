import pathlib, base64, io
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent     # source/game
ROOT = HERE.parent.parent                          # 저장소 루트(빌드 결과 위치)
src = HERE / 'src'
ORDER = ['icons_pos.js', 'data.js', 'ext_lmanim.js', 'world.js', 'game.js', 'ext_render.js', 'ext_transit.js', 'ext_ships.js',
         'ext_systems.js', 'ext_village.js', 'ext_city.js', 'ui.js', 'ui2.js', 'ext_touch.js']
js = '\n'.join((src / f).read_text() for f in ORDER)
html = (src / 'shell.html').read_text().replace('/*__JS__*/', js)
(ROOT / 'game.html').write_text(html)

def b64(path, w):
    im = Image.open(path); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()

B = HERE / 'brand'
login = ((src / 'login.html').read_text()
         .replace('__ICON__', b64(B / 'icon.png', 96)).replace('__FULL__', b64(B / 'full.png', 200))
         .replace('__SKIN1__', 'skin_start.webp').replace('__SKIN2__', 'skin_login.webp')
         .replace('__SHOT__', 'data:image/jpeg;base64,' + base64.b64encode((B / 'shot.jpg').read_bytes()).decode()))
(ROOT / 'index.html').write_text(login)
print(len(html))
