#!/usr/bin/env python3
"""Build standalone HTML. No third-party dependencies."""
from pathlib import Path
import base64, json, re
root = Path(__file__).resolve().parent
html = (root / 'index.html').read_text(encoding='utf-8')
def encode(path):
    return base64.b64encode((root / path).read_bytes()).decode('ascii')
html = html.replace('src="images/ixi_logo.gif"', 'src="data:image/gif;base64,' + encode('images/ixi_logo.gif') + '"')
html = html.replace('<link rel="stylesheet" href="css/main.css">', '<style>\n' + (root / 'css/main.css').read_text(encoding='utf-8') + '\n</style>')
for name in ['assets', 'parser', 'spectral', 'audio', 'engine', 'ui']:
    js = (root / 'js' / f'{name}.js').read_text(encoding='utf-8')
    if name == 'assets':
        data = json.loads(js.split('=', 1)[1].strip().rstrip(';'))
        data['samples'] = {n: 'data:audio/wav;base64,' + encode(p) for n, p in data['samples'].items()}
        js = 'globalThis.IXI_ASSETS=' + json.dumps(data, ensure_ascii=False) + ';'
    js = re.sub(r'</script', r'<\\/script', js, flags=re.I)
    html = html.replace(f'<script src="js/{name}.js"></script>', f'<script>\n{js}\n</script>')
out = root / 'dist'
out.mkdir(exist_ok=True)
(out / 'ixi-lang-web.html').write_text(html, encoding='utf-8')
print(out / 'ixi-lang-web.html')
