"""Collects the files of the site and gives them their version:  python3 .github/build.py <folder>

The version is 1.<number of commits>, so it goes up by itself with every push to main and nobody has to remember it.
A new file or folder of the site belongs into SITE.
"""
import datetime, hashlib, json, pathlib, shutil, subprocess, sys

SITE = ['index.html', 'manifest.webmanifest', 'sw.js', 'art', 'fonts', 'icons']
MAIN = 1  # the number before the dot, only changed by hand

root, out = pathlib.Path(__file__).resolve().parent.parent, pathlib.Path(sys.argv[1]).resolve()
git = lambda *a: subprocess.run(['git', *a], cwd=root, check=True, capture_output=True, text=True).stdout.strip()
if git('rev-parse', '--is-shallow-repository') == 'true':
    sys.exit('The history is cut off, so the version would be wrong. Get all commits first.')
version, day = f"{MAIN}.{git('rev-list', '--count', 'HEAD')}", datetime.date.fromisoformat(git('log', '-1', '--format=%cs'))

out.mkdir(parents=True)  # has to be a new folder, nothing is ever deleted
for s in SITE:
    (shutil.copytree if (root / s).is_dir() else shutil.copy)(root / s, out / s)


def fill(name, old, new):
    text = (out / name).read_text(encoding='utf-8')
    if text.count(old) != 1:
        sys.exit(f'{old} has to stand in {name} exactly once.')
    (out / name).write_text(text.replace(old, new), encoding='utf-8')


fill('index.html', "VERSION='dev', BUILT=''", f"VERSION='{version}', BUILT='{day.day} {day:%B %Y}'")
files = {f.relative_to(out).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()[:10]
         for f in sorted(out.rglob('*')) if f.is_file() and f.name not in ('index.html', 'sw.js')}
fill('sw.js', '{/*FILES*/}', json.dumps(files, separators=(',', ':')))
(out / 'version.json').write_text(json.dumps({'v': version}))
print('Version', version)
