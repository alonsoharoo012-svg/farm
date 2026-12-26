import asyncio, os, time, requests
from playwright.async_api import async_playwright
API, TOKEN, TABS = os.environ["API"], os.environ["BOT_TOKEN"], int(os.environ.get("TABS", 4))
H = {"X-Token": TOKEN}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36"
async def slot(browser):
    while True:
        try:
            j = (await asyncio.to_thread(requests.post, API + "/lease", headers=H, timeout=20)).json().get("job")
        except Exception:
            await asyncio.sleep(20); continue
        if not j:
            await asyncio.sleep(20); continue
        ctx = await browser.new_context(user_agent=UA, locale="en-US", timezone_id="America/Chicago", geolocation={"latitude": 41.88, "longitude": -87.63}, permissions=["geolocation"], extra_http_headers={"Accept-Language": "en-US,en;q=0.9"}, viewport={"width": 1920, "height": 1080})
        page = await ctx.new_page()
        ok = False
        try:
            await page.goto(j["url"], wait_until="domcontentloaded", timeout=45000)
            await page.wait_for_selector("#movie_player", timeout=20000)
            await page.mouse.click(960, 500)
            t = 0
            while await page.evaluate("!!document.querySelector('.ad-showing')"):
                await page.wait_for_timeout(1000); t += 1
                if t == 32:
                    try: await page.click(".ytp-skip-ad-button", timeout=800)
                    except Exception: pass
            await page.wait_for_timeout(j["dur"] * 1000); ok = True
        except Exception: pass
        finally: await ctx.close()
        try: await asyncio.to_thread(requests.post, API + "/report", headers=H, json={"ok": ok}, timeout=10)
        except Exception: pass
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(headless=True, args=["--no-sandbox", "--mute-audio", "--autoplay-policy=no-user-gesture-required"])
        await asyncio.gather(*[slot(b) for _ in range(TABS)])
asyncio.run(main())
