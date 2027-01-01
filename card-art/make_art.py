#!/usr/bin/env python3
"""Makes drafts and placeholders for card pictures with the local ComfyUI, and keeps a record of how each one was made.
The finished pictures come from Nano Banana (Gemini), made by Amon.

  python3 card-art/make_art.py show wetboots                    print the prompt, make nothing
  python3 card-art/make_art.py make wetboots [-n 2] [--seed 7] [--style painted] [--ref]
  python3 card-art/make_art.py placeholder wetboots <try number>  put a try into the game until the finished picture is there
  python3 card-art/make_art.py approve wetboots <try number>    only after Amon said yes
  python3 card-art/make_art.py export wetboots --focus "50% 55%"   write art/<id>.webp and the close-up

cards.json   description, tries and chosen picture of every card, by the card's id in index.html
setup.json   framing for each kind of card, one line for each world, sizes, the fixed style and reference
styles/      shared style texts. Style stands only here, never in a description
After 10 pictures the script waits until the laptop has cooled down, also when they were made in several runs.
Approved originals are kept in ~/Guildfall-art/approved and are never replaced.
"""
import argparse, datetime, hashlib, json, os, pathlib, random, shutil, subprocess, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
ART = HERE.parent / 'art'
COMFY = pathlib.Path(os.environ.get('COMFY_DIR', '~/ComfyUI')).expanduser()
KEEP = pathlib.Path('~/Guildfall-art/approved').expanduser()
SERVER = 'http://127.0.0.1:8188'

load = lambda name: json.loads((HERE / name).read_text(encoding='utf-8'))
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def save(cards):
    new = HERE / 'cards.json.new'
    new.write_text(json.dumps(cards, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    new.replace(HERE / 'cards.json')


def call(path, data=None):
    req = urllib.request.Request(SERVER + path, json.dumps(data).encode() if data else None, {'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'ComfyUI refused the workflow:\n{e.read().decode()}')
    except OSError as e:
        sys.exit(f'ComfyUI does not answer at {SERVER}. Start it in {COMFY} with  .venv/bin/python main.py  ({e})')


def prompt_for(card, setup, style, refs):
    kind = setup['kinds'][card['kind']]
    parts = [setup['ref_text'] if len(refs) == 1 else setup['refs_text'].replace('REFS', ', '.join(f'<ref_image_{i}>' for i in range(len(refs))))] if refs else []
    parts += [kind['lead'], card['what']]
    if card.get('world'):
        parts.append('World: ' + setup['worlds'][card['world']])
    parts += [kind['framing'], ' '.join((HERE / 'styles' / f'{style}.txt').read_text(encoding='utf-8').split()), setup['no']]
    return '\n\n'.join(parts)


def workflow(name, prompt, size, seed, prefix, images=()):
    text = (HERE / f'workflow_{name}.json').read_text(encoding='utf-8')
    flow = json.loads(text)
    for node in flow.values():
        for k, v in node['inputs'].items():
            if v == 'CARD_PROMPT': node['inputs'][k] = prompt
            elif k == 'width': node['inputs'][k] = size[0]
            elif k == 'height': node['inputs'][k] = size[1]
            elif k == 'seed': node['inputs'][k] = seed
            elif k == 'filename_prefix': node['inputs'][k] = prefix
    if images:  # node 10 loads the first reference, more of them get nodes of their own
        for i, image in enumerate(images):
            flow[f'{10 if not i else 100 + i}'] = {'class_type': 'LoadImage', 'inputs': {'image': image}}
            flow['11']['inputs'][f'images.image{i}'] = [f'{10 if not i else 100 + i}', 0]
    return flow


def model_of(flow):
    name = next(n['inputs']['unet_name'] for n in flow.values() if 'unet_name' in n['inputs'])
    f = COMFY / 'models/diffusion_models' / name
    cache = HERE / '.model-sha.json'
    known = json.loads(cache.read_text()) if cache.exists() else {}
    key = f'{name}:{f.stat().st_size}:{int(f.stat().st_mtime)}'
    if key not in known:
        h = hashlib.sha256()
        with open(f, 'rb') as s:
            while b := s.read(1 << 24): h.update(b)
        known[key] = h.hexdigest(); cache.write_text(json.dumps(known))
    return {'file': name, 'sha256': known[key]}


def heat():
    try:
        out = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu', '--format=csv,noheader'], capture_output=True, text=True, check=True).stdout
        return float(out.split()[0])
    except (OSError, subprocess.CalledProcessError, ValueError, IndexError):
        return None


def cool(setup):
    """Called before every picture. Amon's laptop gets very hot, so this must not be skipped or shortened."""
    c, f = setup['cooling'], HERE / '.heat.json'
    made, last = json.loads(f.read_text()) if f.exists() else (0, 0)
    if time.time() - last >= c['break_seconds'] and (heat() or 0) <= c['cool_enough']: made = 0  # it has rested anyway
    now = heat()
    if made >= c['pictures'] or (now or 0) >= c['too_hot']:
        print(f'Break to cool down: {made} pictures since the last one, {now} degrees', flush=True)
        end = time.time() + c['break_seconds']
        while time.time() < end or (heat() or 0) > c['cool_enough']: time.sleep(min(5, c['break_seconds']))
        print(f'Going on at {heat()} degrees', flush=True)
        made = 0
    return lambda: f.write_text(json.dumps([made + 1, time.time()]))


def make(a, cards, setup):
    style = a.style or setup['style'] or sys.exit('No style is fixed yet, so say which one with --style.')
    refs, images = [], []
    if a.ref is not None:
        refs = [pathlib.Path(r) for r in a.ref] or [HERE / r for r in setup['reference'] or sys.exit('No style reference is fixed yet.')]
        for ref in refs:
            images.append(f'guildfall-ref-{sha(ref)[:12]}{ref.suffix}')
            if not (COMFY / 'input' / images[-1]).exists(): shutil.copy(ref, COMFY / 'input' / images[-1])
    comfy = call('/system_stats')['system']['comfyui_version']
    for id in a.ids:
        card = cards[id]
        if card.get('chosen') and not a.again:
            sys.exit(f'{id} has an approved picture. --again makes new tries next to it, and never touches it.')
        for _ in range(a.n):
            seed = a.seed if a.seed is not None else random.randrange(2**32)
            size = setup['kinds'][card['kind']]['size']
            prompt = prompt_for(card, setup, style, refs)
            name = 'edit' if refs else 't2i'
            flow = workflow(name, prompt, size, seed, f'guildfall/{id}/{style}{a.tag or ("-ref" if refs else "")}', images)
            count = cool(setup)
            begun = time.time()
            job = call('/prompt', {'prompt': flow})['prompt_id']
            while job not in (h := call(f'/history/{job}')): time.sleep(1)
            count()
            if h[job]['status']['status_str'] != 'success':
                sys.exit(json.dumps(h[job]['status'], indent=1))
            o = next(i for n in h[job]['outputs'].values() for i in n.get('images', []))
            file = COMFY / 'output' / o['subfolder'] / o['filename']
            tries = card.setdefault('tries', [])
            tries.append({'try': len(tries) + 1, 'date': f'{datetime.date.today()}', 'seed': seed, 'size': size, 'style': style,
                          'workflow': name, 'workflow_sha256': sha(HERE / f'workflow_{name}.json'), 'model': model_of(flow), 'comfyui': comfy,
                          **({'references': [{'name': r.stem, 'sha256': sha(r)} for r in refs]} if refs else {}), 'file': str(file.relative_to(COMFY)), 'sha256': sha(file),
                          'prompt': prompt, 'verdict': ''})
            save(cards)
            print(f'{id} try {len(tries)}: {time.time() - begun:.0f} s, seed {seed}, {file}', flush=True)


def approve(a, cards, setup):
    card = cards[a.id]; t = card['tries'][a.number - 1]; src = COMFY / t['file']
    if sha(src) != t['sha256']: sys.exit('This file is not the one that was made in that try.')
    KEEP.mkdir(parents=True, exist_ok=True)
    n = 1
    while (KEEP / f'{a.id}-{n}.png').exists(): n += 1
    dst = KEEP / f'{a.id}-{n}.png'
    with open(dst, 'xb') as f: f.write(src.read_bytes())  # x: fails sooner than replacing a file
    dst.chmod(0o444)
    if card.get('chosen'): card.setdefault('earlier', []).append(card['chosen'])
    card['chosen'] = {**t, 'original': dst.name, 'approved': f'{datetime.date.today()}'}
    save(cards); print(dst)


def write(a, card, src):
    """Writes the files of the game. A picture that is not a placeholder is never replaced without --replace."""
    from PIL import Image
    im = Image.open(src).convert('RGB'); wide = card['kind'] in ('dungeon', 'hall')
    name = ('hall-' if card['kind'] == 'hall' else '') + a.id.removeprefix('hall-')
    if (ART / f'{name}.webp').exists() and not card.get('placeholder') and not getattr(a, 'replace', False):
        sys.exit(f'art/{name}.webp is a finished picture. Nothing was changed.')
    im.resize((960, 540 if wide else 720), Image.LANCZOS).save(ART / f'{name}.webp', quality=82, method=6)
    if not wide:  # the close-up: 8:5, around the focus
        fx, fy = (float(x.strip('%')) / 100 for x in a.focus.split())
        w = im.width * a.zoom; h = w * 5 / 8; x = (im.width - w) * fx; y = (im.height - h) * fy
        im.crop((round(x), round(y), round(x + w), round(y + h))).resize((320, 200), Image.LANCZOS).save(ART / f'{name}-card.webp', quality=82, method=6)
    print(f"Now add to PICS in index.html:  {name}:'{a.focus}'   and for a card its full art cut to TALL")


def placeholder(a, cards, setup):
    card = cards[a.id]; t = card['tries'][a.number - 1]; src = COMFY / t['file']
    if sha(src) != t['sha256']: sys.exit('This file is not the one that was made in that try.')
    write(a, card, src)
    card['placeholder'] = {'try': a.number, 'date': f'{datetime.date.today()}'}; save(cards)


def export(a, cards, setup):
    card = cards[a.id]; c = card.get('chosen') or sys.exit('Only approved pictures go into the game. For a draft use placeholder.')
    src = KEEP / c['original']
    if sha(src) != c['sha256']: sys.exit('The original has changed.')
    write(a, card, src)
    card.pop('placeholder', None); save(cards)


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='do', required=True)
q = s.add_parser('show'); q.add_argument('ids', nargs='+'); q.add_argument('--style'); q.add_argument('--ref', nargs='*')
q = s.add_parser('make'); q.add_argument('ids', nargs='+'); q.add_argument('-n', type=int, default=1); q.add_argument('--seed', type=int); q.add_argument('--style')
q.add_argument('--ref', nargs='*', help='use the fixed style references, or for a style test the files you name'); q.add_argument('--tag', default='', help='added to the file names of a test'); q.add_argument('--again', action='store_true')
q = s.add_parser('approve'); q.add_argument('id'); q.add_argument('number', type=int)
for n in ('placeholder', 'export'):
    q = s.add_parser(n); q.add_argument('id'); q.add_argument('--focus', default='50% 40%'); q.add_argument('--zoom', type=float, default=.7)
    if n == 'placeholder': q.add_argument('number', type=int)
    else: q.add_argument('--replace', action='store_true', help='only when Amon wants a finished picture replaced')
a = p.parse_args(); cards, setup = load('cards.json'), load('setup.json')
if a.do == 'show':
    for id in a.ids: print(f'== {id}\n' + prompt_for(cards[id], setup, a.style or setup['style'] or 'painted', [] if a.ref is None else a.ref or setup['reference'] or ['?']) + '\n')
else:
    {'make': make, 'approve': approve, 'placeholder': placeholder, 'export': export}[a.do](a, cards, setup)
