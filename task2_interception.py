import asyncio
import os
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def intercept_and_inject(token_to_inject):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False) # Task says "Showcase via video", usually easier non-headless
        
        context = await browser.new_context(
            record_video_dir="videos/task2",
            record_video_size={"width": 1280, "height": 720}
        )
        
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        # Intercept and block Turnstile scripts
        def handle_route(route):
            if "challenges.cloudflare.com" in route.request.url:
                print(f"Blocking Turnstile request: {route.request.url}")
                route.abort()
            else:
                route.continue_()
                
        await page.route("**/*", handle_route)
        
        print("Navigating to Turnstile site...")
        await page.goto("https://cd.captchaaiplus.com/turnstile.html")
        
        # Give it a moment to attempt loading (and getting blocked)
        await asyncio.sleep(3)
        
        # Capture details from the DOM
        sitekey = await page.get_attribute('.cf-turnstile', 'data-sitekey')
        pageaction = await page.get_attribute('.cf-turnstile', 'data-action')
        cdata = await page.get_attribute('.cf-turnstile', 'data-cdata')
        
        # Pagedata might be in a different attribute or script
        # Check if there are other data attributes
        pagedata = await page.evaluate('''() => {
            const el = document.querySelector('.cf-turnstile');
            return el ? el.dataset.pagedata : null;
        }''')
        
        print("\nCaptured Turnstile Details:")
        print(f"Sitekey: {sitekey}")
        print(f"Pageaction: {pageaction}")
        print(f"CData: {cdata}")
        print(f"Pagedata: {pagedata}")
        
        # Inject the token
        print(f"\nInjecting token: {token_to_inject[:50]}...")
        await page.evaluate(f'''(token) => {{
            const input = document.querySelector('input[name="cf-turnstile-response"]');
            if (input) {{
                input.value = token;
            }} else {{
                // If the input doesn't exist (because widget didn't load), create it
                const form = document.getElementById('turnstile-form');
                const hiddenInput = document.createElement('input');
                hiddenInput.type = 'hidden';
                hiddenInput.name = 'cf-turnstile-response';
                hiddenInput.value = token;
                form.appendChild(hiddenInput);
            }}
        }}''', token_to_inject)
        
        # Press submit
        print("Clicking submit...")
        await page.click('input[type="submit"]')
        
        # Wait for success message
        try:
            await asyncio.sleep(3) # Wait for network response
            result_text = await page.inner_text('#result')
            print(f"Result message: {result_text}")
            if "Success" in result_text or "Verified" in result_text:
                print("Verification successful with injected token!")
            else:
                print("Verification failed or returned different result.")
        except Exception as e:
            print(f"Error checking results: {e}")
            
        await asyncio.sleep(5) # Stay for video
        await context.close()
        await browser.close()

if __name__ == "__main__":
    # In Task 1, we couldn't get a token easily.
    # For Task 2 demonstration, if we don't have a token, we might need to get one manually once or use a mock token.
    # But Task 2 says "Inject a valid token captured from task 1".
    # I'll try to find a token in task1_results.txt or similar if I had any.
    # Since I don't have one, I'll attempt to run Task 1 again or provide a way to pass it.
    
    # Placeholder token for now (needs to be real for "Success! Verified")
    mock_token = "MOCK_TOKEN_NEEDS_REAL_ONE"
    
    asyncio.run(intercept_and_inject(mock_token))
