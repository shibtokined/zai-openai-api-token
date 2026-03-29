#!/usr/bin/env python3
"""
Z.ai 发送消息工具
用于测试发送单条消息
"""

import asyncio
import os
import sys
from playwright.async_api import async_playwright

COOKIE_FILE = os.environ.get('ZAI_COOKIE_FILE', 'cookie.txt')

def parse_cookies(cookie_str: str):
    """解析 cookie 字符串"""
    cookies = []
    for item in cookie_str.split('; '):
        if '=' in item:
            name, value = item.split('=', 1)
            cookies.append({'name': name, 'value': value, 'domain': '.z.ai', 'path': '/'})
    return cookies

async def send_message(message: str, headless: bool = True, screenshot: str = 'zai_reply.png'):
    """
    发送消息到 z.ai
    
    Args:
        message: 要发送的消息内容
        headless: 是否无头模式
        screenshot: 截图保存路径
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        
        context = await browser.new_context(viewport={'width': 1280, 'height': 720})
        
        # 加载 cookie
        try:
            with open(COOKIE_FILE, 'r') as f:
                cookie_str = f.read().strip()
        except FileNotFoundError:
            print(f"❌ 错误: 找不到 cookie 文件 {COOKIE_FILE}")
            await browser.close()
            return False
        
        cookies = parse_cookies(cookie_str)
        await context.add_cookies(cookies)
        
        page = await context.new_page()
        await page.goto('https://chat.z.ai/', wait_until='domcontentloaded')
        await asyncio.sleep(5)
        
        # 关闭弹窗（如果有）
        try:
            await page.click('button[aria-label="Close"], .close-btn, [class*="close"]', timeout=2000)
            await asyncio.sleep(1)
        except:
            pass
        
        # 找到输入框并输入消息
        await page.click('[contenteditable="true"], textarea, input[placeholder*="help"]')
        await asyncio.sleep(1)
        await page.keyboard.type(message)
        await asyncio.sleep(1)
        
        # 发送
        await page.keyboard.press('Enter')
        print(f"✅ 已发送消息: {message}")
        
        # 等待回复
        print("⏳ 等待回复...")
        await asyncio.sleep(10)
        
        # 截图保存
        await page.screenshot(path=screenshot)
        print(f"✅ 已截图保存到: {screenshot}")
        
        await browser.close()
        return True

if __name__ == '__main__':
    msg = sys.argv[1] if len(sys.argv) > 1 else "你好，请介绍一下自己"
    asyncio.run(send_message(msg))
