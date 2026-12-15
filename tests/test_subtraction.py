import pathlib
PAGE=(pathlib.Path(__file__).parent.parent/'index.html').resolve().as_uri()
import asyncio, math
from playwright.async_api import async_playwright
def arc(cx,cy,rx,ry,a0,a1,n=24): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
D={'0':[arc(.5,.5,.28,.4,-90,270)],'1':[[(.5,.1),(.5,.9)]],'2':[arc(.5,.3,.25,.2,-170,40)+[(.25,.9),(.8,.9)]],'3':[arc(.45,.3,.25,.2,-150,90)+arc(.45,.7,.28,.2,-90,150)],
'4':[[(.6,.1),(.2,.62),(.85,.62)],[(.62,.1),(.62,.92)]],'5':[[(.75,.12),(.3,.12),(.28,.45)]+arc(.45,.65,.28,.23,-120,140)],'6':[arc(.55,.45,.3,.38,-60,-200)+arc(.5,.7,.22,.2,180,540)],
'7':[[(.2,.12),(.8,.12),(.42,.92)]],'8':[arc(.5,.3,.2,.2,90,-270)+arc(.5,.7,.24,.2,-90,270)],'9':[arc(.5,.3,.22,.2,0,-360)+[(.72,.3),(.68,.92)]],'X':[[(.25,.85),(.95,.15)]]}
async def write(page,key,d):
    b=await page.locator(f'[data-k="{key}"]').bounding_box(); m=0.0 if d=='X' else 0.15
    for s in D[d]:
        pts=[(b['x']+b['width']*(m+x*(1-2*m)), b['y']+b['height']*(m+y*(1-2*m))) for x,y in s]
        await page.mouse.move(*pts[0]); await page.mouse.down()
        for p in pts[1:]: await page.mouse.move(*p)
        await page.mouse.up()
    await page.wait_for_timeout(1000)
async def read(page):
    t=await page.locator('#sum > .cell').all_inner_texts(); n=2
    top=[int(x.strip()[0]) for x in t[3:6] if x.strip()]; bot=[int(x) for x in t[7:9]]
    return top,bot
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); page=await b.new_page(viewport={'width':1180,'height':820})
        errs=[]; page.on('pageerror',lambda e:errs.append(str(e)))
        await page.goto(PAGE+'#sub'); await page.wait_for_timeout(300)
        (a1,a0),(b1,b0)=await read(page); print('sum',a1,a0,'-',b1,b0,'|',await page.inner_text('#coach'))
        # wrong first: answer upside-down without crossing
        await write(page,'a0',str(b0-a0)); print(' flipped:',await page.inner_text('#coach'))
        await page.click('#rub'); bb=await page.locator('[data-k="a0"]').bounding_box(); await page.mouse.click(bb['x']+20,bb['y']+20)
        for key,d in [('x1','X'),('c1',str(a1-1)),('t0','1'),('a0',str(a0+10-b0)),('a1',str(a1-1-b1))]:
            await write(page,key,d); print(' ',key,d,'->',await page.inner_text('#coach'))
        # solo: answers only, no crossing -> should be reminded
        await page.click('#next'); await page.click('#m-solo'); await page.wait_for_timeout(200)
        (a1,a0),(b1,b0)=await read(page)
        await write(page,'a0',str(a0+10-b0)); await write(page,'a1',str(a1-1-b1)); await page.click('#check')
        print('solo no-cross:',await page.inner_text('#coach'))
        await page.click('#show')
        while await page.is_visible('#step'):
            print(' demo:',await page.inner_text('#coach')); print('   why:',(await page.inner_text('#why')).replace('\n',' / '))
            await page.click('#step')
        print(' end:',await page.inner_text('#coach'))
        # regression: addition coach via keyboard-free ink
        await page.goto(PAGE+'#add'); await page.reload(); await page.wait_for_timeout(300); await page.click('#m-coach')
        print('add:',await page.inner_text('#coach'))
        await page.goto(PAGE+'#home'); await page.wait_for_timeout(200)
        print('home stats:',await page.inner_text('#stat-sub'))
        print('errors',errs); await b.close()
asyncio.run(main())
