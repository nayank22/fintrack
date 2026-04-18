from playwright.async_api import async_playwright
import time
import logging

logger = logging.getLogger(__name__)

async def audit_live_app(url: str) -> dict:
    if not url or not url.startswith('http'):
        return {"error": "Invalid URL provided for audit"}

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context()
            page = await context.new_page()

            start_time = time.time()
            response = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            load_time = time.time() - start_time

            metrics = {
                "url": url,
                "status_code": response.status if response else None,
                "load_time_seconds": round(load_time, 2),
                "title": await page.title(),
            }

            # Basic Accessibility / Semantic checks
            images = await page.locator("img").count()
            images_with_alt = await page.locator("img[alt]").count()

            buttons = await page.locator("button").count()
            links = await page.locator("a").count()

            metrics["accessibility"] = {
                "total_images": images,
                "images_with_alt": images_with_alt,
                "buttons": buttons,
                "links": links
            }

            await browser.close()
            return metrics

    except Exception as e:
        logger.error(f"Error auditing live app: {e}")
        return {"error": str(e)}
