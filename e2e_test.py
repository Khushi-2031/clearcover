"""End-to-end test: python tests/e2e_test.py index.html  (needs: pip install playwright && playwright install chromium)"""
import asyncio, re, sys, pathlib
URL=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').resolve().as_uri()
from playwright.async_api import async_playwright
R=[]
def ok(name,cond,info=''): R.append((name,bool(cond),info))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();errs=[]
    for lang in ['en','gu','hi']:
      for w in [390,1280]:
        pg=await b.new_page(viewport={'width':w,'height':860})
        pg.on('pageerror',lambda e:errs.append(f'{lang}{w}:'+str(e)))
        await pg.goto(URL);await pg.wait_for_timeout(300)
        T=f'[{lang} {w}] '
        await pg.click(f'[data-lang={lang}]');await pg.click('[data-act=toTrust]')
        ok(T+'trust shows anti-fraud', 'OTP' in await pg.inner_text('main'))
        await pg.click('[data-act=toMyth]')
        for v in '0101':
          await pg.click(f'[data-myth="{v}"]');await pg.click('[data-act=mythNext]')
        ok(T+'myth score 4/4','4/4' in await pg.inner_text('main'))
        await pg.click('[data-act=finishOnboard]')
        ok(T+'add-policy banner',await pg.locator('.addban').count()==1);ok(T+'home pay 42,300','₹42,300' in await pg.inner_text('main'))
        # emergency
        await pg.click('[data-act=emg]');ok(T+'emergency policy no','SMP-2026-004512' in await pg.inner_text('.sheet'));await pg.click('[data-act=closeEmg]')
        # policy
        await pg.click('nav [data-tab=policy]');await pg.click('[data-act=flip]');ok(T+'flip',await pg.locator('.flip.on').count()==1)
        await pg.click('details.sec >> nth=3');await pg.click('[data-term=copay]');ok(T+'term modal',await pg.locator('.modal').count()==1);await pg.click('.modal .icon-btn');ok(T+'modal closed',await pg.locator('.modal').count()==0)
        # hospital estimator
        await pg.click('nav [data-tab=hospital]')
        o=await pg.inner_text('#estOut');ok(T+'estimator T1 42,300','₹42,300' in o and '₹65,700' in o,o[:80])
        await pg.fill('#rpd','5000');await pg.dispatch_event('#rpd','input');await pg.wait_for_timeout(100);o=await pg.inner_text('#estOut');ok(T+'estimator T2 14,400','₹14,400' in o and '₹84,600' in o)
        await pg.click('[data-est=waiting]');o=await pg.inner_text('#estOut');ok(T+'waiting -> not payable','Likely not payable' in o)
        await pg.click('[data-est=waiting]')
        await pg.click('[data-etype=delivery]');o=await pg.inner_text('#estOut');ok(T+'delivery sublimit','Sub-limit' in o)
        await pg.click('[data-act=resetEst]') if await pg.locator('[data-act=resetEst]').is_visible() else None
        await pg.click('[data-hosp=chk]');await pg.click('[data-cki="0"]');ok(T+'checklist tick','1/11' in await pg.inner_text('main'))
        await pg.click('[data-ck=discharge]');ok(T+'discharge list','itemised' in await pg.inner_text('main'))
        # compare
        await pg.click('nav [data-tab=compare]');ok(T+'31 insurers',await pg.locator('.card.ins').count()==31)
        await pg.click('[data-insf=Public]');ok(T+'public filter 4',await pg.locator('.card.ins').count()==4)
        await pg.click('.seg [data-cmp=plans]');ok(T+'15 plans',await pg.locator('.card.plan').count()==15)
        await pg.click('.seg [data-cmp=fit]');await pg.fill('#fit_members','2');await pg.select_option('#fit_city','small');await pg.fill('#fit_eldest','40');await pg.click('[data-fit=ped]')
        o=await pg.inner_text('#fitOut');ok(T+'fit recompute','₹5,00,000' in o and 'One family floater' in o,o[:120])
        ok(T+'no model tab',await pg.locator('[data-cmp=model]').count()==0);ok(T+'fit plain words','What moves premiums' in await pg.inner_text('main'))
        # help
        await pg.click('nav [data-tab=help]');await pg.fill('#l_name','Test User');ok(T+'letter live','Test User' in await pg.inner_text('#letterOut'))
        await pg.click('[data-act=climb]');await pg.click('[data-act=climb]');ok(T+'ladder 3 steps',await pg.locator('.rung.done').count()==2)
        await pg.click('[data-help=learn]')
        for q in ['ko pement','room bhadu','को-पेमेंट','કો-પેમેન્ટ','ombudsman']:
          await pg.fill('#q',q);t=await pg.inner_text('#qres');ok(T+'search '+q,'No match' not in t and len(t)>3,t[:40])
        await pg.click('[data-act=fcflip]');await pg.click('[data-act=fcnext]')
        await pg.click('[data-help=rules]');ok(T+'compliance 9 items',await pg.locator('.reg').count()==9)
        # settings
        await pg.click('[data-act=settings]');await pg.click('.modal [data-size=xl]');ok(T+'xl text',await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--fs').trim()")=='20px')
        await pg.click('.modal .icon-btn')
        sw=await pg.evaluate('document.documentElement.scrollWidth');ok(T+'no h-overflow',sw<=w,sw)
        # 200% zoom-ish: font xl check overflow already
        await pg.click('[data-act=settings]');await pg.click('[data-act=wipe]');await pg.click('[data-act=wipe]');await pg.wait_for_selector('.lang-opt',timeout=5000)
        ok(T+'delete -> back to language screen',await pg.locator('.lang-opt').count()==3)
        await pg.close()
    for n,c,i in R:
      if not c: print('FAIL',n,i)
    print(sum(c for _,c,_ in R),'/',len(R),'passed');print('page errors:',errs)
    await b.close()
asyncio.run(main())
