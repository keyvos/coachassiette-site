import asyncio, subprocess, time, os
from playwright.async_api import async_playwright
srv = subprocess.Popen(['python3','-m','http.server','8771','--bind','127.0.0.1'], cwd='/home/claude/coach-assiette', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
OUT='/home/claude/site-work/appshots'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3, is_mobile=True, has_touch=True, locale='fr-FR')
        await ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        await pg.goto('http://127.0.0.1:8771/index.html', wait_until='load'); await pg.wait_for_timeout(1500)
        await pg.click('[data-act="ap-open"]'); await pg.wait_for_timeout(1200)
        for i in range(4):
            await pg.screenshot(path=f'{OUT}/ap{i}.png')
            nx = await pg.query_selector('[data-act="ap-next"]')
            if not nx: break
            await nx.click(); await pg.wait_for_timeout(900)
        go = await pg.query_selector('[data-act="ap-go"]')
        if go: await go.click(); await pg.wait_for_timeout(2500)
        await pg.screenshot(path=f'{OUT}/demo0.png')
        acts = await pg.eval_on_selector_all('[data-act]', 'els => [...new Set(els.map(e => e.dataset.act + "|" + (e.dataset.v||e.dataset.view||e.dataset.tab||"") + "|" + (e.textContent||"").trim().slice(0,30)))]')
        print(acts[:80]); print('errs', errs[:5])
        await b.close()
asyncio.run(main()); srv.terminate()
