import pathlib
PAGE=(pathlib.Path(__file__).parent.parent/'index.html').resolve().as_uri()
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); page=await b.new_page(viewport={'width':1180,'height':820},color_scheme='dark')
        errs=[]; page.on('pageerror',lambda e:errs.append(str(e)))
        for h in ['add','mul']:
            await page.goto(PAGE+'#'+h); await page.reload(); await page.wait_for_timeout(300)
            await page.click('#show')
            while True:
                print(h,'|',(await page.inner_text('#why')).replace('\n',' / '))
                await page.click('#step')
                if not await page.is_visible('#why'): break
        print('errors',errs); await b.close()
asyncio.run(main())
