import sys, asyncio, pathlib, shutil, subprocess
from playwright.async_api import async_playwright
ICI = pathlib.Path(__file__).parent
async def passe(pw, source, vue):
    shutil.copy(source, ICI / 'theme.js')
    b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    p = await b.new_page(viewport={'width': vue[0], 'height': vue[1]})
    await p.goto((ICI / 'page.html').as_uri())
    await p.wait_for_timeout(400)
    etat = lambda: p.evaluate("Object.fromEntries([...document.querySelectorAll('.apparition')].map(e=>[e.id,e.classList.contains('est-visible')]))")
    r = {'chargement': await etat()}
    # juste au-dessus du bloc géant : seul son premier bord entre dans l'écran
    await p.evaluate("window.scrollTo(0, document.getElementById('geant').offsetTop - innerHeight*0.5)")
    await p.wait_for_timeout(500); r['geant_bord'] = (await etat())['geant']
    await p.evaluate("window.scrollTo(0, document.getElementById('geant').offsetTop + 300)")
    await p.wait_for_timeout(500); r['geant_plein_ecran'] = (await etat())['geant']
    h = await p.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y < h:
        await p.evaluate(f"window.scrollTo(0,{y})"); await p.wait_for_timeout(120); y += int(vue[1]*0.6)
    await p.wait_for_timeout(400); r['fin'] = await etat()
    await b.close(); return r
async def main():
    avant, apres = sys.argv[1], sys.argv[2]
    async with async_playwright() as pw:
        for vue in ((1024, 768), (375, 667), (1440, 900)):
            a = await passe(pw, avant, vue); n = await passe(pw, apres, vue)
            print(vue); print('  avant :', a); print('  après :', n)
asyncio.run(main())
