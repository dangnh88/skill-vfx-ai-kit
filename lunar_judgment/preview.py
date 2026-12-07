"""Bundle the built lunar effect and the kit player for offline viewing."""
import base64
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
EFFECT = 'lunar_judgment'


def uri(mime, data):
    return 'data:' + mime + ';base64,' + base64.b64encode(data).decode('ascii')


def main():
    spec = json.loads((BUILD / 'effects.json').read_text())
    fx = spec['effects'][EFFECT]
    names = {layer.get('image') or layer['particles'] for layer in fx['layers']}
    spec['effects'] = {EFFECT: fx}
    spec['textures'] = {name: spec['textures'][name] for name in sorted(names)}
    assets = {name: uri('image/png', (BUILD / 'textures' / (name + '.png')).read_bytes())
              for name in sorted(names)}
    # Substitute only the three asset URLs. Keep the renderer, clock and query options intact.
    replacements = {
        "'build/effects.json'": json.dumps(uri('application/json', json.dumps(spec).encode())),
        "'build/textures/'+n+'.png'": '(' + json.dumps(assets) + ')[n]',
        "'build/background.jpg'": json.dumps(uri('image/jpeg', (BUILD / 'background.jpg').read_bytes())),
    }
    html = (ROOT / 'player.html').read_text()
    for src, target in replacements.items():
        if html.count(src) != 1:
            raise ValueError('Check player asset loading for ' + src)
        html = html.replace(src, target)
    output = BUILD / 'lunar-judgment.html'
    output.write_text(html)
    print(output)


if __name__ == '__main__':
    main()
