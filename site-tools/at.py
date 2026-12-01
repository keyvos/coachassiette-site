import sys, asyncio, subprocess, time
from playwright.async_api import async_playwright
ROOT, OUT, URL, SEL, MODE = sys.argv[1:6]
srv = subprocess.Popen(['python3','-m','http.server','8766','--bind','127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        if MODE == 'm': ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        else: ctx = await b.new_context(viewport={'width':1440,'height':900})
        pg = await ctx.new_page()
        await pg.goto('http://127.0.0.1:8766/' + URL, wait_until='networkidle')
        for i, sel in enumerate(SEL.split('|')):
            if sel.startswith('click:'):
                await pg.click(sel[6:]); await pg.wait_for_timeout(500); sel = sel[6:]
            else:
                await pg.eval_on_selector(sel, 'e => e.scrollIntoView({block:"start"})')
                await pg.wait_for_timeout(2400)
            await pg.screenshot(path=f'{OUT}-{i}.png')
        await b.close()
asyncio.run(main())
srv.terminate()
