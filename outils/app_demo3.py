import asyncio, subprocess, time, os
from playwright.async_api import async_playwright
srv = subprocess.Popen(['python3','-m','http.server','8772','--bind','127.0.0.1'], cwd='/home/claude/coach-assiette', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
OUT='/home/claude/site-work/appshots'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3, is_mobile=True, has_touch=True, locale='fr-FR')
        await ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        await pg.goto('http://127.0.0.1:8772/index.html', wait_until='load'); await pg.wait_for_timeout(1200)
        await pg.click('[data-act="ap-open"]'); await pg.wait_for_timeout(700)
        await pg.click('[data-act="ap-go"]'); await pg.wait_for_timeout(2000)
        # Meal analysis: open the breakfast meal line
        ml = await pg.query_selector('[data-act="meal-toggle"]')
        if ml:
            await ml.scroll_into_view_if_needed(); await ml.click(); await pg.wait_for_timeout(900)
            await pg.screenshot(path=f'{OUT}/s-meal.png')
        for tab in ['cook','act','coach']:
            await pg.evaluate('window.scrollTo(0,0)'); await pg.wait_for_timeout(300)
            await pg.click(f'[data-act="ttab"][data-v="{tab}"]'); await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'{OUT}/s-{tab}.png')
            await pg.evaluate('window.scrollTo(0, 520)'); await pg.wait_for_timeout(600)
            await pg.screenshot(path=f'{OUT}/s-{tab}-2.png')
        await pg.evaluate('window.scrollTo(0,0)'); await pg.click('[data-act="ttab"][data-v="meals"]'); await pg.wait_for_timeout(1200)
        await pg.evaluate('window.scrollTo(0, 230)'); await pg.wait_for_timeout(600)
        await pg.screenshot(path=f'{OUT}/s-home.png')
        print('errs', errs[:5])
        await b.close()
asyncio.run(main()); srv.terminate()
