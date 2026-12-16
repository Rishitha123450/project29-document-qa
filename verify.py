import json, platform, threading, statistics, sys, subprocess
from pathlib import Path
from werkzeug.serving import make_server
from playwright.sync_api import sync_playwright
from app import create
from inference import load
from report import build

out=Path('evidence')
out.mkdir(exist_ok=True)
cases=json.loads(Path('cases.json').read_text())
ref=json.loads(Path('bundle/reference.json').read_text())
policy=json.loads(Path('bundle/policy.json').read_text())
assert len(ref)==len(cases)==6
app=create(load())
client=app.test_client()
def call(case):
    t,q,_=case
    res=client.post('/?format=json',data=dict(document=t,question=q))
    assert res.status_code==200
    return res.json['result']

call(cases[0])
times=[call(cases[0])['ms'] for _ in range(10)]
rows=[]
for (t,q,g),r in zip(cases,ref):
    assert (t,q)==(r['document'],r['question'])
    a=call((t,q,g))
    ok=(a['answer']==r['answer'] and
        format(a['confidence'],'.3f')==format(r['confidence'],'.3f'))
    rows.append(dict(**a,reference=r['confidence'],match=ok,correct=a['answer']==g))
    print(q,a,ok)
evidence=dict(rows=rows,times=times,median=statistics.median(times),
              cpu=platform.processor() or platform.machine(),policy=policy)
(out/'results.json').write_text(json.dumps(evidence,indent=2))
assert all(x['match'] for x in rows), 'Parity failed. Compare library versions and bundle. See evidence/results.json.'
server=make_server('127.0.0.1',0,app)
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':920,'height':470})
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.fill('#q',cases[0][1])
        page.click('button')
        assert page.locator('aside').inner_text()=='Enter both a document and a question.'
        page.screenshot(path=str(out/'invalid.png'),full_page=True)
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.fill('#q',cases[0][1])
        page.fill('#d',cases[0][0])
        page.screenshot(path=str(out/'input.png'),full_page=True)
        page.click('button')
        assert page.locator('strong').inner_text()==(rows[0]['answer'] or 'No answer found in this document')
        assert format(rows[0]['confidence'],'.3f') in page.locator('section').inner_text()
        page.locator('section').screenshot(path=str(out/'result.png'))
        browser.close()
finally:
    server.shutdown()
(out/'versions.txt').write_bytes(subprocess.check_output([sys.executable,'-m','pip','freeze']))
build(evidence)
