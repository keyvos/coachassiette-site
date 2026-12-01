import asyncio, subprocess, time, os
from playwright.async_api import async_playwright
srv = subprocess.Popen(['python3','-m','http.server','8773','--bind','127.0.0.1'], cwd='/home/claude/coach-assiette', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
OUT='/home/claude/site-work/appshots'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale='fr-FR')
        await ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = await ctx.new_page()
        await pg.goto('http://127.0.0.1:8773/index.html', wait_until='load'); await pg.wait_for_timeout(1200)
        await pg.click('[data-act="ap-open"]'); await pg.wait_for_timeout(700)
        await pg.click('[data-act="ap-go"]'); await pg.wait_for_timeout(2000)
        async def past_tabs():
            await pg.evaluate('''(() => { const t = document.querySelector('[data-act="ttab"]').parentElement; const h = document.querySelector('header.top, .top, header'); const hb = h ? h.getBoundingClientRect().bottom : 60; const r = t.getBoundingClientRect(); window.scrollTo(0, window.scrollY + r.bottom - hb + 4); })()''')
            await pg.wait_for_timeout(700)
        async def scroll_to(sel, off=-70):
            await pg.evaluate(f'''(() => {{ const e = document.querySelector({sel!r}); const y = e.getBoundingClientRect().top + window.scrollY + ({off}); window.scrollTo(0, y); }})()''')
            await pg.wait_for_timeout(700)
        # 1. Accueil : mes repas du jour
        await past_tabs()
        await pg.screenshot(path=f'{OUT}/g-home.png')
        # 2. Analyse d'un repas
        ml = await pg.query_selector('[data-act="meal-toggle"]'); await ml.click(); await pg.wait_for_timeout(900)
        await scroll_to('[data-act="meal-toggle"]', -80)
        await pg.screenshot(path=f'{OUT}/g-meal.png')
        # 3. Cuisine
        await pg.evaluate('window.scrollTo(0,0)'); await pg.click('[data-act="ttab"][data-v="cook"]'); await pg.wait_for_timeout(1400)
        await past_tabs()
        await pg.screenshot(path=f'{OUT}/g-cook.png')
        # 4. Activité
        await pg.evaluate('window.scrollTo(0,0)'); await pg.click('[data-act="ttab"][data-v="act"]'); await pg.wait_for_timeout(1400)
        await past_tabs()
        await pg.screenshot(path=f'{OUT}/g-act.png')
        await b.close()
asyncio.run(main()); srv.terminate()
