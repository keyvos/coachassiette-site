import asyncio, subprocess, time
from playwright.async_api import async_playwright
srv = subprocess.Popen(['python3','-m','http.server','8767','--bind','127.0.0.1'], cwd='/home/claude/site-work/site', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':1200,'height':630})
        await pg.goto('http://127.0.0.1:8767/_og.html', wait_until='networkidle'); await pg.wait_for_timeout(600)
        await pg.screenshot(path='/home/claude/site-work/src/assets/img/partage.png')
        await b.close()
asyncio.run(main()); srv.terminate()
