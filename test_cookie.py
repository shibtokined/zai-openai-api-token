#!/usr/bin/env python3
"""
Z.ai Cookie 登录工具
演示如何使用保存的 Cookie 访问 z.ai
"""

import asyncio
import os
import sys
from playwright.async_api import async_playwright

COOKIE_FILE = os.environ.get('ZAI_COOKIE_FILE', 'cookie.txt')

def parse_cookies(cookie_str: str):
    """解析 cookie 字符串为列表格式"""
    cookies = []
    for item in cookie_str.split('; '):
        if '=' in item:
            name, value = item.split('=', 1)
            cookies.append({
                'name': name,
                'value': value,
                'domain': '.z.ai',
                'path': '/'
            })
    return cookies

async def test_cookie_login(headless: bool = False, screenshot: str = 'zai_login_test.png'):
    """
    使用 Cookie 登录 z.ai 并截图验证
    
    Args:
        headless: 是否无头模式
        screenshot: 截图保存路径
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=headless,
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        
        context = await browser.new_context(viewport={'width': 1280, 'height': 720})
        
        # 读取 cookie
        try:
            with open(COOKIE_FILE, 'r') as f:
                cookie_str = f.read().strip()
            print(f"✅ 已加载 Cookie 文件: {COOKIE_FILE}")
        except FileNotFoundError:
            print(f"❌ 错误: 找不到 cookie 文件 {COOKIE_FILE}")
            print("请创建 cookie.txt 文件并写入你的 z.ai cookie")
            await browser.close()
            return False
        
        # 解析并添加 cookies
        cookies = parse_cookies(cookie_str)
        await context.add_cookies(cookies)
        print(f"✅ 已添加 {len(cookies)} 个 Cookie")
        
        # 访问 Z.ai
        page = await context.new_page()
        await page.goto('https://chat.z.ai/')
        await page.wait_for_load_state('networkidle')
        await asyncio.sleep(3)
        
        # 截图验证
        await page.screenshot(path=screenshot)
        print(f"✅ 已截图保存到: {screenshot}")
        
        # 检查是否登录成功
        page_title = await page.title()
        print(f"📄 页面标题: {page_title}")
        
        # 检查是否有登录按钮
        login_btn = await page.query_selector('text=Log in')
        if login_btn:
            print("❌ 未登录成功，仍有登录按钮")
            success = False
        else:
            print("✅ 登录成功！")
            success = True
        
        await browser.close()
        return success

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Z.ai Cookie 登录测试')
    parser.add_argument('--headless', action='store_true', help='无头模式')
    parser.add_argument('--screenshot', default='zai_login_test.png', help='截图路径')
    args = parser.parse_args()
    
    result = asyncio.run(test_cookie_login(headless=args.headless, screenshot=args.screenshot))
    sys.exit(0 if result else 1)
