import pathlib
PAGE=(pathlib.Path(__file__).parent.parent/'index.html').resolve().as_uri()
import asyncio, math
from playwright.async_api import async_playwright
def arc(cx,cy,rx,ry,a0,a1,n=24): return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
D={'7':[[(.2,.12),(.8,.12),(.42,.92)]],'1':[[(.5,.1),(.5,.9)]],'4':[[(.6,.1),(.2,.62),(.85,.62)],[(.62,.1),(.62,.92)]],'0':[arc(.5,.5,.28,.4,-90,270)],'3':[arc(.45,.3,.25,.2,-150,90)+arc(.45,.7,.28,.2,-90,150)]}
async def write(page,key,d,pause=0):
    b=await page.locator(f'[data-k="{key}"]').bounding_box()
    m=0.15
    for s in D[d]:
        pts=[(b['x']+b['width']*(m+x*(1-2*m)), b['y']+b['height']*(m+y*(1-2*m))) for x,y in s]
        await page.mouse.move(*pts[0]); await page.mouse.down()
        for p in pts[1:]: await page.mouse.move(*p)
        await page.mouse.up()
        if pause: await page.wait_for_timeout(pause)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); page=await b.new_page(viewport={'width':1180,'height':820})
        errs=[]; page.on('pageerror',lambda e:errs.append(str(e)))
        await page.goto(PAGE+'#add'); await page.wait_for_timeout(500)
        await page.click('#m-solo')
        for key,d in [('a0','7'),('a1','4'),('c1','1'),('a2','0')]:
            await write(page,key,d)
        await page.wait_for_timeout(1300)
        for key in ['a0','a1','c1','a2']:
            print(key, await page.locator(f'[data-k="{key}"] .rd').all_inner_texts())
        await page.click('#check'); await page.wait_for_timeout(200)
        print('solo:', await page.inner_text('#coach'))
        await page.click('#m-coach'); await page.wait_for_timeout(200)
        print('coach:', await page.inner_text('#coach'))
        await write(page,'a0','3'); await page.wait_for_timeout(1300)
        print('after 3:', await page.inner_text('#coach'), '| a0 class:', await page.get_attribute('[data-k="a0"]','class'))
        print('errors',errs); await b.close()
asyncio.run(main())
