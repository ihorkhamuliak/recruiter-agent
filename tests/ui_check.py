import os, sys
from playwright.sync_api import sync_playwright
U = "https://agent.khamuliak-automation.uk/"
out = sys.argv[1]
errors = []
with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    page = b.new_page()
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.goto(U)
    page.fill("#password", "definitely-wrong")
    page.click("button[type=submit]")
    page.wait_for_selector("#error:not(:empty)")
    print("wrong password ->", page.text_content("#error"))
    page.fill("#password", os.environ["PW"])
    page.click("button[type=submit]")
    page.wait_for_selector("#question")
    page.fill("#question", "W jednym zdaniu: czym się zajmuje Ihor?")
    page.keyboard.press("Enter")
    import time
    last = page.locator(".msg.assistant").last
    for _ in range(80):
        if last.text_content() != "...": break
        time.sleep(0.5)
    print("answer ->", page.locator(".msg.assistant").last.text_content()[:200])
    page.screenshot(path=out + "/chat.png")
    print("console errors:", errors or "none")
    b.close()
