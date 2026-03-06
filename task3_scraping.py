import asyncio
import base64
import json
import os
from playwright.async_api import async_playwright

async def scrape_images_and_text():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        url = "https://egypt.blsspainglobal.com/Global/CaptchaPublic/GenerateCaptcha?data=4CDiA9odF2%2b%2bsWCkAU8htqZkgDyUa5SR6waINtJfg1ThGb6rPIIpxNjefP9UkAaSp%2fGsNNuJJi5Zt1nbVACkDRusgqfb418%2bScFkcoa1F0I%3d"
        print(f"Navigating to {url}...")
        try:
            await page.goto(url, timeout=90000, wait_until="domcontentloaded")
            await asyncio.sleep(5) # Wait for images to load after DOM is ready
        except Exception as e:
            print(f"Navigation error: {e}")
            # Try to proceed anyway if some content is loaded
            pass
        
        # Scrape all images
        all_images = []
        img_elements = await page.query_selector_all('img')
        print(f"Found {len(img_elements)} total images.")
        
        for idx, img in enumerate(img_elements):
            try:
                # Get base64 by evaluating canvas or fetching src
                src = await img.get_attribute('src')
                if src and src.startswith('data:image'):
                    base64_data = src.split(',')[1]
                else:
                    # Fetch image and convert to base64
                    base64_data = await page.evaluate(f'''async () => {{
                        const img = document.querySelectorAll("img")[{idx}];
                        const response = await fetch(img.src);
                        const blob = await response.blob();
                        return new Promise((resolve) => {{
                            const reader = new FileReader();
                            reader.onloadend = () => resolve(reader.result.split(',')[1]);
                            reader.readAsDataURL(blob);
                        }});
                    }}''')
                
                all_images.append({
                    "id": idx,
                    "src": src,
                    "base64": base64_data
                })
            except Exception as e:
                print(f"Error scraping image {idx}: {e}")
        
        with open("allimages.json", "w") as f:
            json.dump(all_images, f, indent=2)
        print(f"Saved {len(all_images)} images to allimages.json")
        
        # Scrape only 9 human-visible images
        # Usually, captcha images are in a grid and are visible.
        # We check for visibility and maybe specific size/class.
        visible_images = []
        for idx, img in enumerate(img_elements):
            if await img.is_visible():
                # Check bounding box to ensure it's truly "on screen" and has size
                box = await img.bounding_box()
                if box and box['width'] > 0 and box['height'] > 0:
                    # In a typical 3x3 captcha, we want those 9.
                    # We can filter by location or just take the first 9 visible ones if they match the captcha pattern.
                    # For now, let's take all visible and see if we can identify the 9.
                    
                    # Fetch base64 (already have it in all_images or fetch again)
                    # For simplicity, reuse from all_images if found
                    base64_data = next((item['base64'] for item in all_images if item['id'] == idx), None)
                    
                    visible_images.append({
                        "id": idx,
                        "base64": base64_data,
                        "x": box['x'],
                        "y": box['y']
                    })
        
        # Sort by position and take top 9 if more than 9 visible
        # (Captcha images are usually grouped)
        visible_images.sort(key=lambda img: (img['y'], img['x']))
        # Usually the captcha images are 9. If there are exactly 9, it's easy.
        # If there are more (e.g. logos), we might need to be smarter.
        # Requirement: "Scrap only the 9 Images as base64 encoded visible to you as a human"
        captcha_images = visible_images[:9]
        
        with open("visible_images_only.json", "w") as f:
            json.dump(captcha_images, f, indent=2)
        print(f"Saved {len(captcha_images)} visible images to visible_images_only.json")
        
        # Scrape visible text instructions
        # Looking for instructions like "Please select all boxes with..."
        instructions = await page.evaluate('''() => {
            const elements = Array.from(document.querySelectorAll('font, p, div, span, h1, h2, h3'));
            return elements
                .filter(el => {
                    const style = window.getComputedStyle(el);
                    return style.display !== 'none' && style.visibility !== 'hidden' && el.innerText.trim().length > 0;
                })
                .map(el => el.innerText.trim())
                .filter(text => text.includes("select") || text.includes("number") || text.includes("boxes"));
        }''')
        
        print("\nVisible Instructions:")
        print("\n".join(instructions))
        
        with open("instructions.txt", "w") as f:
            f.write("\n".join(instructions))
            
        await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_images_and_text())
