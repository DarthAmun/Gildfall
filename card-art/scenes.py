"""The paintings behind the menus:  python3 card-art/scenes.py <folder with the finished pictures>

Every world has two, named in REALM in index.html (`from`): one for its banner, one for its campaign map. Run it again when one of
these pictures changes. The finished pictures are larger than the ones in art/, so take them from there and not from the game.
A picture that is still missing in the folder is skipped, and its old painting stays.
"""
import pathlib, re, sys
from PIL import Image

root = pathlib.Path(__file__).resolve().parent.parent
realm = re.search(r'const REALM=\{.*?\n(?=const )', (root / 'index.html').read_text(encoding='utf-8'), re.S)[0]
for land, hero, road in re.findall(r"(\w+):\{from:\['([\w-]+)','([\w-]+)'\]", realm):
    for kind, name in (('hero', hero), ('map', road)):
        source = next(pathlib.Path(sys.argv[1]).glob(name + '.[jpw]*'), None)
        if not source:
            print('no finished picture yet:', name)
            continue
        Image.open(source).convert('RGB').save(root / 'art' / f'scene-{land}-{kind}.webp', quality=80, method=6)
        print(land, kind, name)
