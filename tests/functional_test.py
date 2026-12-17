"""Chromium functional tests for playback, sessions, replay and WAV export."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, wave, os
root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'), headless=True,
        args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    page=browser.new_page(viewport={'width':1360,'height':850},accept_downloads=True)
    errors=[]; requests=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r: requests.append(r.url))
    page.set_content((root/'dist/ixi-lang-web.html').read_text(encoding='utf-8'));page.click('#start');page.wait_for_function('window.ixi && ixi.engine.started')
    assert page.evaluate('Object.keys(ixi.audio.buffers).length')==13
    assert page.evaluate('Object.keys(ixi.audio.mapping).length')==52
    assert page.evaluate('Object.keys(ixi.parser.scales).length')>=107
    assert page.evaluate('Object.keys(ixi.parser.tunings).length')==32
    r=page.evaluate('''() => {let p=ixi.parser.parse('x -> wood[ 1  3 ]*2!2(14~2)^19^<19>');return ixi.parser.events(p)}''')
    assert r['cycle']==4 and r['events'][0]['beat']==.5 and r['events'][1]['sustain']==.5, r
    page.locator('#editor').fill('dr -> |o   x   o   x   |\nmel -> wood[1   5   3   2   ]\ncon -> snow{0 2 8 4 1 0}')
    page.click('#runAll');page.wait_for_timeout(2250)
    assert page.evaluate('ixi.engine.agents.size')==3
    assert page.evaluate('!!ixi.audio.channels.get("con").concrete')
    assert page.evaluate('''() => {let e=ixi.engine; e.execute('snapshot -> orig');e.execute('reverse mel');return e.agents.get('mel').score==='   2   3   5   1' && document.querySelector('#editor').value.includes('wood[   2   3   5   1]')}''')
    assert page.evaluate('''() => {let e=ixi.engine;e.execute('doze mel');if(e.get('mel').state!=='sleeping')return false;e.execute('perk mel');e.execute('mel >> delay >> reverb');e.execute('snapshot orig');return e.get('mel').score==='1   5   3   2   '&&e.get('mel').fx.length===0&&e.get('mel').state==='playing'}''')
    assert page.evaluate('''() => {ixi.execute('group band -> dr mel');ixi.execute('doze band');return ixi.engine.get('dr').state==='sleeping'&&ixi.engine.get('mel').state==='sleeping'}''')
    page.evaluate('''() => {ixi.execute('perk band');ixi.execute('future 0.1:2 >> )) mel')}''');page.wait_for_timeout(450)
    assert abs(page.evaluate('ixi.engine.get("mel").amp')-.6)<1e-8
    fft=page.evaluate('''() => {let a=ixi.audio.buffers.bellrip.getChannelData(0),b=ixi.audio.buffers.snow.getChannelData(0);return IXIParser.transitions.filter(x=>!['low','band'].includes(x)).map(mode=>{let v=IXISpectral.render(a,b,mode,.18,ixi.audio.ctx.sampleRate,1,true);return [mode,v.length,v.every(Number.isFinite),Math.sqrt(v.reduce((s,x)=>s+x*x,0)/v.length)]})}''')
    assert all(x[2] and x[3]>0 for x in fft),fft
    page.evaluate('''() => {let a=ixi.audio,t=a.ctx.currentTime+.05;for(let n of IXIAudio.instruments.filter(n=>n!=='midi'))a.play('test',n,60,t,.025,0,.08)}''')
    page.wait_for_timeout(250)
    page.click('#record');page.wait_for_timeout(1900)
    with page.expect_download() as di:page.click('#record')
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'recording.wav';di.value.save_as(f)
        with wave.open(str(f),'rb') as w:
            assert w.getnchannels()==2 and w.getsampwidth()==2 and w.getnframes()>20000
            raw=w.readframes(w.getnframes());assert any(raw)
            print('recording',w.getframerate(),len(raw),'PCM bytes')
    page.locator('#samplesInput').set_input_files(str(root/'samples/bee.wav'))
    page.wait_for_function('ixi.audio.raw.bee instanceof ArrayBuffer')
    page.click('#project');page.wait_for_selector('#exp')
    with page.expect_download() as di:page.click('#exp')
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'project.json';di.value.save_as(f);d=json.loads(f.read_text());assert d['samples']['bee'] and len(d['state']['agents'])==3
        page.evaluate('ixi.engine.removeAll()');page.locator('#sessionInput').set_input_files(str(f));page.wait_for_function('ixi.engine.agents.size===3')
    page.evaluate('''() => {let e=ixi.engine;e.removeAll();e.execute('newrec');e.execute('a1 -> sine[1   ]');e.execute('snapshot -> s');}''');page.wait_for_timeout(100)
    page.evaluate('ixi.execute("kill")');page.wait_for_timeout(150)
    page.evaluate('''() => {ixi.execute('a2 -> sine[3   ]');ixi.execute('snapshot s');ixi.execute('savescore replaytest');ixi.execute('playscore replaytest')}''')
    page.wait_for_timeout(650)
    assert page.evaluate('ixi.engine.agents.has("a1") && ixi.engine.agents.has("a2") && ixi.engine.get("a1").state==="playing" && ixi.engine.get("a2").state==="sleeping"')
    print('FFT modes',len(fft),'all finite/nonzero; session, future, WAV, replay OK')
    print('requests',requests);assert len(requests)==0,requests
    print('browser errors',errors);assert not errors,errors
    page.evaluate('ixi.engine.kill()');browser.close()
