import asyncio
import os
import time
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def solve_turnstile(iteration, headless):
    async with async_playwright() as p:
        # Launch browser with specific arguments for better stealth
        try:
            browser = await p.chromium.launch(
                headless=headless,
                args=["--disable-blink-features=AutomationControlled"]
            )
        except Exception as e:
            print(f"Iteration {iteration+1}: FAILED to launch browser (headless={headless}): {e}")
            return False, ""
        
        # Create context with video recording
        context = await browser.new_context(
            record_video_dir="videos/task1",
            record_video_size={"width": 1280, "height": 720},
            viewport={"width": 1280, "height": 720}
        )
        
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        
        print(f"Iteration {iteration+1} (Headless: {headless}): Navigating to site...")
        await page.goto("https://cd.captchaaiplus.com/turnstile.html")
        
        success = False
        token = ""
        
        try:
            # Wait for any iframe to appear
            print(f"Iteration {iteration+1}: Waiting for Turnstile iframe...")
            
            # Sometimes Turnstile is fast. Let's wait for the input directly or poll for it.
            # The input name is stable.
            
            # Polling for token in the hidden input
            # CF Turnstile populates a hidden input with name 'cf-turnstile-response'
            # We wait for it to have a non-empty value
            for _ in range(60): # 60 seconds timeout
                try:
                    token = await page.eval_on_selector('input[name="cf-turnstile-response"]', 'el => el.value')
                    if token:
                        print(f"Iteration {iteration+1}: Token obtained natively: {token[:50]}...")
                        break
                    
                    # Try to click the widget center if it's there
                    iframe_handle = await page.query_selector('iframe[src*="challenges.cloudflare.com"]')
                    if iframe_handle:
                        box = await iframe_handle.bounding_box()
                        if box:
                            # Try clicking at the checkbox position (usually left side)
                            # Cloudflare widget is roughly 300x65
                            # The checkbox is around x + 30
                            click_x = box['x'] + 30
                            click_y = box['y'] + box['height'] / 2
                            print(f"Iteration {iteration+1}: Clicking Turnstile checkbox at {click_x}, {click_y}")
                            await page.mouse.click(click_x, click_y)
                            await asyncio.sleep(2)
                            
                            # Check again
                            token = await page.eval_on_selector('input[name="cf-turnstile-response"]', 'el => el.value')
                            if token:
                                print(f"Iteration {iteration+1}: Token obtained after click: {token[:50]}...")
                                break

                except Exception as e:
                    print(f"Iteration {iteration+1}: Error in polling/clicking: {e}")
                
                await asyncio.sleep(3)
            
            if token:
                # Click submit - selector updated based on page source
                await page.click('input[type="submit"]', timeout=10000)
                print(f"Iteration {iteration+1}: Submit clicked.")
                
                # Wait for success message in #result
                try:
                    # Give it some time to fetch turnstile-verify.php
                    await page.wait_for_function('document.getElementById("result").innerText.length > 0', timeout=10000)
                    result_text = await page.inner_text('#result')
                    print(f"Iteration {iteration+1}: Result: {result_text}")
                    if "Success" in result_text or "Verified" in result_text:
                        print(f"Iteration {iteration+1}: Successfully verified!")
                        success = True
                    else:
                        print(f"Iteration {iteration+1}: Verification outcome: {result_text}")
                        # If result_text looks like a success but different wording, we might count it
                        if "Verified" in result_text or "Success" in result_text:
                            success = True
                except Exception as e:
                    print(f"Iteration {iteration+1}: Error reading result: {e}")
            else:
                print(f"Iteration {iteration+1}: Failed to obtain token (timeout).")
                await page.screenshot(path=f"debug_iteration_{iteration+1}.png")
                
        except Exception as e:
            print(f"Iteration {iteration+1}: Error occurred during iteration: {e}")
            await page.screenshot(path=f"debug_iteration_{iteration+1}_error_main.png")
            
        await context.close()
        await browser.close()
        return success, token

async def main():
    if not os.path.exists("videos/task1"):
        os.makedirs("videos/task1")
        
    successes = 0
    total_attempts = 10
    
    # Requirement: "Do in playwright headless (true and false)"
    # We'll do 5 headless and 5 non-headless to reach 10 total.
    
    for i in range(total_attempts):
        headless = i < 5 # First 5 headless, next 5 non-headless
        # Note: Non-headless in this environment needs xvfb-run
        success, token = await solve_turnstile(i, headless)
        if success:
            successes += 1
            # Save a valid token for Task 2 if we got one and don't have one yet
            if token and not os.path.exists("valid_token.txt"):
                with open("valid_token.txt", "w") as f:
                    f.write(token)
            
    success_rate = (successes / total_attempts) * 100
    print(f"\nFinal Success Rate: {success_rate}% ({successes}/{total_attempts})")
    
    with open("task1_results.txt", "w") as f:
        f.write(f"Total Attempts: {total_attempts}\n")
        f.write(f"Successes: {successes}\n")
        f.write(f"Success Rate: {success_rate}%\n")
    
    with open("task1_results.txt", "w") as f:
        f.write(f"Total Attempts: {total_attempts}\n")
        f.write(f"Successes: {successes}\n")
        f.write(f"Success Rate: {success_rate}%\n")

if __name__ == "__main__":
    asyncio.run(main())
