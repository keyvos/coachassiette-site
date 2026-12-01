import sys, asyncio, subprocess, time, os
from playwright.async_api import async_playwright
ROOT = sys.argv[1]; OUTD = sys.argv[2]; pages = sys.argv[3].split(',')
modes = sys.argv[4].split(',') if len(sys.argv) > 4 else ['m','d']
srv = subprocess.Popen(['python3','-m','http.server','8765','--bind','127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for mode in modes:
            if mode == 'm':
                ctx = await b.new_context(viewport={'width':390,'height':844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            else:
                ctx = await b.new_context(viewport={'width':1440,'height':900}, device_scale_factor=1)
            pg = await ctx.new_page()
            errs = []
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            for name in pages:
                await pg.goto('http://127.0.0.1:8765/' + name, wait_until='networkidle')
                await pg.wait_for_timeout(2600)
                base = name.replace('.html','') or 'index'
                await pg.screenshot(path=f'{OUTD}/{base}-{mode}-top.png')
                await pg.screenshot(path=f'{OUTD}/{base}-{mode}-full.png', full_page=True)
            print(mode, 'errors:', errs)
            await ctx.close()
        await b.close()
asyncio.run(main())
srv.terminate()
