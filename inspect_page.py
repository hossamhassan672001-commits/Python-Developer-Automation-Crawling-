import asyncio
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto('https://cd.captchaaiplus.com/turnstile.html')
        content = await page.content()
        print(content)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())
