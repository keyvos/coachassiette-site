import asyncio, subprocess, time, os
from playwright.async_api import async_playwright
ROOT='/home/claude/site-work/site'
srv = subprocess.Popen(['python3','-m','http.server','8768','--bind','127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
def lum(h):
    h=h.lstrip('#'); r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def cr(a,b):
    la,lb=sorted([lum(a),lum(b)],reverse=True); return round((la+.05)/(lb+.05),2)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True)
        pg = await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        for f in sorted(os.listdir(ROOT)):
            if f.endswith('.html'):
                await pg.goto('http://127.0.0.1:8768/'+f, wait_until='networkidle')
        print('Erreurs JS sur toutes les pages :', errs or 'aucune')
        await pg.goto('http://127.0.0.1:8768/index.html', wait_until='networkidle')
        await pg.click('.menu-btn'); print('Menu ouvert :', await pg.is_visible('#nav a[href="coachs.html"]'))
        await pg.keyboard.press('Escape'); print('Menu fermé (Échap) :', not await pg.is_visible('#nav a[href="coachs.html"]'))
        await pg.click('button[data-tone="strict"]'); print('Strict :', (await pg.text_content('#tone-text'))[:60])
        await pg.eval_on_selector('#sim-home-r', 'e => { e.value = 10; e.dispatchEvent(new Event("input")); }')
        print('10 clients :', [t.strip() for t in await pg.locator('[data-sim] .now').all_text_contents()])
        await pg.eval_on_selector('#sim-home-r', 'e => { e.value = 18; e.dispatchEvent(new Event("input")); }')
        print('18 clients :', [t.strip() for t in await pg.locator('[data-sim] .now').all_text_contents()])
        print('Barre collante en haut de page :', await pg.get_attribute('.sticky-cta','class'))
        await pg.evaluate('window.scrollTo(0, 2200)'); await pg.wait_for_timeout(400)
        print('Barre collante après défilement :', await pg.get_attribute('.sticky-cta','class'))
        await b.close()
    pairs={'texte encre / fond menthe':('#24403A','#F3F8F6'),'gris / menthe':('#52695F','#F3F8F6'),'bouton miel':('#24403A','#E0A43A'),'blanc / sapin':('#FFFFFF','#2C7868'),'texte clair / sapin':('#F0F8F5','#2C7868'),'pêche':('#7A3B1E','#FFE7D8'),'lavande':('#3F3487','#ECE8FF'),'ciel':('#22486E','#E1EEFA'),'miel clair':('#6b4a0a','#FBEFD5'),'pied de page':('#CFE0DA','#24403A'),'légal pied':('#AFC5BE','#24403A'),'gris / blanc':('#52695F','#FFFFFF'),'lien sapin / menthe':('#2C7868','#F3F8F6')}
    for k,(a,c) in pairs.items(): print(f'Contraste {k}: {cr(a,c)}')
asyncio.run(main()); srv.terminate()
