import asyncio, subprocess, time, sys
from playwright.async_api import async_playwright
srv = subprocess.Popen(['python3','-m','http.server','8770','--bind','127.0.0.1'], cwd='/home/claude/coach-assiette', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
OUT='/home/claude/site-work/appshots'
import os; os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=3, is_mobile=True, has_touch=True, locale='fr-FR')
        await ctx.route('**/*', lambda r: r.abort() if not r.request.url.startswith('http://127.0.0.1') else r.continue_())
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        await pg.goto('http://127.0.0.1:8770/index.html', wait_until='load'); await pg.wait_for_timeout(2500)
        await pg.screenshot(path=f'{OUT}/a0.png')
        acts = await pg.eval_on_selector_all('[data-act]', 'els => els.map(e => e.dataset.act + "|" + (e.textContent||"").trim().slice(0,40))')
        print(acts[:40]); print('errs', errs[:5])
        await b.close()
asyncio.run(main()); srv.terminate()
