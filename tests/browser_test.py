"""Chromium smoke test for the dependency-free standalone build."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
import os

root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'), headless=True,
        args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
    page = browser.new_page(viewport={'width': 1360, 'height': 850})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((root / 'dist/ixi-lang-web.html').read_text(encoding='utf-8'))
    page.click('#start')
    page.wait_for_function('window.ixi && ixi.engine.started', timeout=20000)
    results = page.evaluate('''() => ({samples:Object.keys(ixi.audio.buffers),keys:Object.keys(ixi.audio.mapping).length,ctx:ixi.audio.ctx.state})''')
    assert len(results['samples']) == 13 and results['keys'] == 52, results
    page.click('#runAll')
    page.wait_for_timeout(2400)
    print('initial', page.evaluate('''() => ({agents:[...ixi.engine.agents.keys()],errors:ixi.engine.errors,voices:ixi.audio.voices.size,meter:document.querySelector('#meter').value})'''))
    page.evaluate('ixi.engine.removeAll()')
    report = page.evaluate('''() => {let bad=[];for(let s of IXI_ASSETS.demo.split('\\n')){if(!s.trim()||s.startsWith('//'))continue;if(!ixi.execute(s))bad.push(s)}return {bad,errors:ixi.engine.errors,agents:[...ixi.engine.agents.keys()]}}''')
    print('demo', json.dumps(report, indent=2))
    assert not report['bad'], report
    page.wait_for_timeout(700)
    page.evaluate('ixi.engine.kill()')
    page.evaluate('''() => { if(document.querySelector('dialog').open)document.querySelector('dialog').close(); ixi.engine.removeAll(); ixi.execute('dr -> |o   x   o   x   |');ixi.execute('mel -> wood[1   5   3   2   ]');ixi.execute('con -> snow{0 2 8 4 1 0}');ixi.execute('mel >> delay >> reverb'); }''')
    page.wait_for_timeout(2300)
    print('sound', page.evaluate('''() => {let a=new Float32Array(ixi.audio.analyser.fftSize);ixi.audio.analyser.getFloatTimeDomainData(a);return {rms:Math.sqrt(a.reduce((s,x)=>s+x*x,0)/a.length),voices:ixi.audio.voices.size,concrete:!!ixi.audio.channels.get('con')?.concrete,errors:ixi.engine.errors}}'''))
    page.evaluate('ixi.engine.kill()')
    page.wait_for_timeout(250)
    (root / 'test-results').mkdir(exist_ok=True)
    page.screenshot(path=str(root / 'test-results/screenshot.png'))
    print('browser errors', errors)
    assert not errors, errors
    browser.close()
