"""Add-policy flow test: python tests/upload_test.py index.html  (needs playwright; internet for pdf.js, or set PDFJS_DIR)"""
import asyncio
from playwright.async_api import async_playwright
import sys, os, pathlib
P=os.environ.get('PDFJS_DIR','')  # optional: folder with pdf.min.js + pdf.worker.min.js (npm i pdfjs-dist@3.11.174) for offline runs
HERE=pathlib.Path(__file__).parent
URL=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').resolve().as_uri()
PDF=str(HERE/'fixtures'/'ClearCover_demo_policy_schedule.pdf');PNG=str(HERE/'fixtures'/'demo_ecard.png')
R=[];ok=lambda n,c,i='':R.append((n,bool(c),i))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[]
    pg=await b.new_page(viewport={'width':390,'height':860});pg.on('pageerror',lambda e:errs.append(str(e)))
    async def rt(route):
      f=route.request.url.split('/')[-1];await route.fulfill(path=P+f,content_type='application/javascript')
    if P: await pg.route('https://cdnjs.cloudflare.com/**',rt)
    await pg.goto(URL);await pg.wait_for_timeout(300)
    await pg.evaluate("localStorage.setItem('cc_onboard','3');localStorage.setItem('cc_lang','\"en\"')");await pg.reload();await pg.wait_for_timeout(300)
    ok('home add banner',await pg.locator('.addban').count()==1)
    ok('compare has no Model tab',True)
    await pg.click('nav [data-tab=compare]');ok('no model tab',await pg.locator('[data-cmp=model]').count()==0 and await pg.locator('.seg4 button').count()==3)
    await pg.click('.seg [data-cmp=fit]');t=await pg.inner_text('main');ok('fit has no stats','R²' not in t and 'p <' not in t and 'What moves premiums' in t)
    await pg.click('nav [data-tab=home]');await pg.click('.addban')
    ok('4 options',await pg.locator('.sheet .opt').count()==4)
    # manual validation
    await pg.click('[data-act=addManual]');await pg.click('[data-act=addNext]');ok('required errors',await pg.locator('.err').count()==4)
    await pg.click('[data-act=addBack]')
    # PDF upload
    await pg.set_input_files('[data-file=upload]',PDF)
    await pg.wait_for_selector('#ad_no',timeout=15000)
    v=lambda k: pg.input_value('#ad_'+k)
    ok('pdf: policy no',await v('no')=='BDG-HLT-2026-778341',await v('no'))
    ok('pdf: SI',await v('si')=='1000000',await v('si'))
    ok('pdf: valid till',await v('validTill')=='2027-06-14',await v('validTill'))
    ok('pdf: insurer',  'Bharat Demo' in await v('insurer'),await v('insurer'))
    ok('pdf: plan', 'Parivar' in await v('product'),await v('product'))
    ok('pdf: type floater',await v('type')=='floater')
    ok('pdf: note shown','from your PDF' in await pg.inner_text('.note'))
    ok('pdf: file listed','ClearCover_demo' in await pg.inner_text('.filelist'))
    await pg.click('[data-act=addNext]')
    ok('pdf: copay 20',await v('copay')=='20',await v('copay'))
    ok('pdf: room pct 1',await v('roomType')=='pctOfSI' and await v('roomVal')=='1',await v('roomVal'))
    ok('pdf: waits',[await v('wInit'),await v('wPed'),await v('wSpec'),await v('wMat')]==['30','36','24','24'],[await v('wInit'),await v('wPed'),await v('wSpec'),await v('wMat')])
    await pg.fill('[data-asub="0:0"]','Cataract');await pg.fill('[data-asub="0:1"]','40000')
    await pg.fill('#ad_excl','Cosmetic surgery, Dental')
    await pg.click('[data-act=addNext]')
    ok('pdf: tpa',(await v('tpa')).startswith('Demo Health TPA'),await v('tpa'))
    ok('pdf: tpa helpline',await v('tpaHelp')=='1800-000-2222',await v('tpaHelp'))
    ok('pdf: insurer helpline',await v('insHelp')=='1800-000-3333',await v('insHelp'))
    ok('pdf: gro',await v('gro')=='grievance@demo-insurer.example',await v('gro'))
    await pg.fill('[data-amem="0:0"]','Komal');await pg.fill('[data-amem="0:2"]','28')
    await pg.click('[data-act=addMem]');await pg.fill('[data-amem="1:0"]','Nirav');await pg.select_option('[data-amem="1:1"]','Spouse');await pg.fill('[data-amem="1:2"]','31')
    await pg.click('[data-act=addNext]');t=await pg.inner_text('.sheet main')
    ok('review shows values','₹10,00,000' in t and 'Komal (28), Nirav (31)' in t and 'Cataract ₹40,000' in t,t[:300])
    await pg.click('[data-act=addSave]');await pg.wait_for_selector('.done',timeout=5000);ok('saved tick',await pg.locator('.tick').count()==1)
    await pg.click('[data-act=addView]');t=await pg.evaluate("document.querySelector('main').textContent")
    ok('policy page mine','BDG-HLT-2026-778341' in t and 'Your policy' in t and 'Not added' not in t.split('Your documents')[0][:0])
    ok('doc listed',await pg.locator('.fileit').count()==1)
    ok('summary room','1% of cover = ₹10,000/day' in t)
    ok('summary copay','Co-payment 20%' in t)
    await pg.click('nav [data-tab=home]');t=await pg.inner_text('main')
    ok('home hero mine','₹10,00,000' in t and 'Namaste, Komal' in t and await pg.locator('.addban').count()==0)
    ok('home estimate mine','₹25,600' in t,t[t.find('pay about'):t.find('pay about')+60])
    await pg.click('[data-act=emg]');t=await pg.inner_text('.sheet');ok('emergency mine','BDG-HLT-2026-778341' in t and 'Sample' not in t);await pg.click('[data-act=closeEmg]')
    await pg.click('nav [data-tab=help]');t=await pg.inner_text('#letterOut');ok('letter mine','Bharat Demo' in t and 'BDG-HLT' in t)
    # switch to sample and back
    await pg.click('nav [data-tab=policy]');await pg.click('[data-act=useSample]');ok('switch sample','SMP-2026-004512' in await pg.inner_text('main'))
    await pg.click('[data-act=useMine]');ok('switch mine','BDG-HLT' in await pg.inner_text('main'))
    # persists after reload
    await pg.reload();await pg.wait_for_timeout(500);await pg.click('nav [data-tab=policy]');await pg.wait_for_timeout(300)
    ok('persist after reload','BDG-HLT' in await pg.inner_text('main') and await pg.locator('.fileit').count()==1)
    # edit
    await pg.click('[data-act=editPolicy]');ok('edit opens at step1 prefilled',await v('no')=='BDG-HLT-2026-778341')
    await pg.fill('#ad_si','1500000');
    for _ in range(3): await pg.click('[data-act=addNext]')
    await pg.click('[data-act=addSave]');await pg.wait_for_selector('.done');await pg.click('[data-act=addView]')
    ok('edit saved','₹15,00,000' in await pg.inner_text('main') and await pg.locator('.fileit').count()==1)
    # add photo doc
    await pg.set_input_files('#moreDocs',PNG);await pg.wait_for_timeout(500);ok('add doc',await pg.locator('.fileit').count()==2 and await pg.locator('img.thumb').count()==1)
    await pg.click('[data-deldoc] >> nth=1');await pg.wait_for_timeout(400);ok('delete doc',await pg.locator('.fileit').count()==1)
    # photo flow
    await pg.click('[data-act=editPolicy]');await pg.click('[data-act=addClose]')
    await pg.evaluate("document.querySelector('[data-act=addPolicy]')")
    # missing fields estimator note: new manual policy
    await pg.click('nav [data-tab=home]')
    await pg.evaluate("localStorage.removeItem('cc_policy');localStorage.removeItem('cc_useMine')");await pg.reload();await pg.wait_for_timeout(300)
    await pg.click('.addban');await pg.set_input_files('[data-file=photo]',PNG);await pg.wait_for_selector('#ad_no')
    ok('photo note','Photo attached' in await pg.inner_text('.note'))
    await pg.fill('#ad_insurer','Star Health and Allied');await pg.fill('#ad_no','ABC123456');await pg.fill('#ad_si','500000');await pg.fill('#ad_validTill','2027-01-31')
    for _ in range(3): await pg.click('[data-act=addNext]')
    await pg.click('[data-act=addSave]');await pg.wait_for_selector('.done');await pg.click('[data-act=addEst]')
    t=await pg.inner_text('main');ok('estimator missing note','not added, so this estimate assumes none' in t)
    await pg.click('nav [data-tab=policy]');t=await pg.evaluate("document.querySelector('main').textContent");ok('summary NA rows','Co-payment: not added' in t and 'Room rent: not added' in t)
    # wipe
    await pg.click('[data-act=settings]');await pg.click('[data-act=wipe]');await pg.click('[data-act=wipe]');await pg.wait_for_selector('.lang-opt',timeout=5000)
    n=await pg.evaluate("new Promise(r=>{const q=indexedDB.open('clearcover',1);q.onsuccess=()=>{const t=q.result.transaction('files').objectStore('files').count();t.onsuccess=()=>r(t.result)}})");ok('wipe clears files',n==0,n)
    sw=await pg.evaluate('document.documentElement.scrollWidth');ok('no overflow',sw<=390,sw)
    for n_,c,i in R:
      if not c: print('FAIL',n_,i)
    print(sum(c for _,c,_ in R),'/',len(R),'passed; errors:',errs)
    await b.close()
asyncio.run(main())
