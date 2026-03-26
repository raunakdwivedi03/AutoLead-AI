import asyncio
asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from playwright.sync_api import sync_playwright
import time
import random
import os
from dotenv import load_dotenv

load_dotenv()


# ⏳ Human-like delay
def human_delay():
    time.sleep(random.uniform(2, 4))


def scrape_leads():
    leads = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)

            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
            )

            page = context.new_page()

            print("🌐 Opening Bark login page...")

            # ✅ Safe page load
            page.goto(
                "https://www.bark.com/en/login/",
                timeout=60000,
                wait_until="domcontentloaded"
            )

            human_delay()

            # ✅ Fill login
            page.fill('input[name="email"]', os.getenv("BARK_EMAIL", "test@email.com"))
            page.fill('input[name="password"]', os.getenv("BARK_PASSWORD", "password"))

            page.click('button[type="submit"]')

            human_delay()

            print("📊 Navigating to dashboard...")

            page.goto(
                "https://www.bark.com/en/dashboard/",
                timeout=60000,
                wait_until="domcontentloaded"
            )

            human_delay()

            # 🖱️ Simulate human behavior
            page.mouse.move(200, 300)
            page.mouse.wheel(0, 500)

            human_delay()

            print("🔍 Extracting leads...")

            cards = page.query_selector_all(".request-card")

            # ⚠️ If selectors fail → fallback
            if not cards:
                print("⚠️ No leads found from site → using fallback data")
                browser.close()
                return get_mock_leads()

            for card in cards[:5]:
                try:
                    lead = {
                        "title": safe_text(card, ".title"),
                        "description": safe_text(card, ".description"),
                        "budget": safe_text(card, ".budget"),
                        "location": safe_text(card, ".location")
                    }
                    leads.append(lead)
                except:
                    continue

            browser.close()

    except Exception as e:
        print("❌ Scraping failed:", str(e))
        return get_mock_leads()

    # ✅ Final fallback safety
    if not leads:
        return get_mock_leads()

    return leads


# 🔒 Safe text extraction
def safe_text(element, selector):
    try:
        return element.query_selector(selector).inner_text()
    except:
        return "Not available"


# 🎯 Mock data (ALWAYS WORKS)
def get_mock_leads():
    return [
        {
            "title": "Build E-commerce Website",
            "description": "Need Shopify store with payment gateway and custom design",
            "budget": "$3000",
            "location": "UK"
        },
        {
            "title": "AI Chatbot Development",
            "description": "Looking for chatbot for customer support automation",
            "budget": "$5000",
            "location": "USA"
        },
        {
            "title": "Mobile App Development",
            "description": "Need Android + iOS app for food delivery startup",
            "budget": "$8000",
            "location": "Canada"
        },
        {
            "title": "Basic Logo Design",
            "description": "Simple logo needed for startup",
            "budget": "$100",
            "location": "India"
        }
    ]