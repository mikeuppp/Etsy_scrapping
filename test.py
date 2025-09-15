from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    # page.goto("https://www.etsy.com/search?q=handmade+mug")
    page.goto("https://www.etsy.com/listing/1817668422/dachshund-french-toile-de-jouy-mug-blue?click_key=0ae00e0caebeacc9169be319f6da10273f7cd3f4%3A1817668422&click_sum=4b2cf548&ls=a&ga_order=most_relevant&ga_search_type=all&ga_view_type=gallery&ga_search_query=handmade+mug&ref=search_grid-825044-1-1&pop=1&sts=1")

    # Wait and intercept iframe
    page.wait_for_selector("iframe[src*='captcha']")
    frame = page.query_selector("iframe[src*='captcha']")
    captcha_url = frame.get_attribute("src")

    print("CAPTCHA URL:", captcha_url)

    browser.close()



# from playwright.sync_api import sync_playwright

# with sync_playwright() as p:
#     browser = p.chromium.launch(headless=False)
#     page = browser.new_page()
#     page.goto("https://www.etsy.com/search?q=handmade+mug")
#     page.screenshot(path="etsy.png")
#     browser.close()



