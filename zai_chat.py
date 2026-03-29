#!/usr/bin/env python3
"""
Z.ai 聊天客户端 - Playwright 版本
用于与 z.ai/GLM 进行自动化对话
"""

import asyncio
import json
import os
import sys
from playwright.async_api import async_playwright

# 配置
COOKIE_FILE = os.environ.get('ZAI_COOKIE_FILE', 'cookie.txt')

async def chat_with_zai(message: str, wait_time: int = 60):
    """
    自动与 z.ai/GLM 对话，返回回复文本
    
    Args:
        message: 要发送的消息
        wait_time: 最大等待时间（秒）
    
    Returns:
        dict: {'success': bool, 'message': str, 'reply': str}
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,  # 无头模式，不显示浏览器窗口
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        
        context = await browser.new_context(viewport={'width': 1280, 'height': 720})
        
        # 加载 cookie
        try:
            with open(COOKIE_FILE, 'r') as f:
                cookie_str = f.read().strip()
        except FileNotFoundError:
            print(f"错误: 找不到 cookie 文件 {COOKIE_FILE}", file=sys.stderr)
            await browser.close()
            return {'success': False, 'message': message, 'reply': 'Cookie 文件不存在'}
        
        cookies = []
        for item in cookie_str.split('; '):
            if '=' in item:
                name, value = item.split('=', 1)
                cookies.append({'name': name, 'value': value, 'domain': '.z.ai', 'path': '/'})
        
        await context.add_cookies(cookies)
        
        page = await context.new_page()
        await page.goto('https://chat.z.ai/', wait_until='domcontentloaded')
        await asyncio.sleep(3)
        
        # 尝试切换到 GLM-5-Turbo
        try:
            print("尝试选择 GLM-5-Turbo 模型...", file=sys.stderr)
            model_btn = await page.query_selector('[class*="model"], button:has-text("GLM")')
            if model_btn:
                await model_btn.click()
                await asyncio.sleep(1)
                all_buttons = await page.query_selector_all('button, [role="option"]')
                for btn in all_buttons:
                    text = await btn.inner_text()
                    if 'GLM-5-Turbo' in text:
                        print(f"找到 GLM-5-Turbo: {text}", file=sys.stderr)
                        await btn.click()
                        await asyncio.sleep(2)
                        break
        except Exception as e:
            print(f"切换模型失败: {e}", file=sys.stderr)
        
        # 关闭弹窗
        try:
            await page.click('button[aria-label="Close"], .close-btn, [class*="close"]', timeout=2000)
            await asyncio.sleep(0.5)
        except:
            pass
        
        # 发送消息
        input_selector = '[contenteditable="true"], textarea, .input-area'
        await page.click(input_selector)
        await asyncio.sleep(0.5)
        await page.keyboard.type(message)
        await asyncio.sleep(0.5)
        await page.keyboard.press('Enter')
        
        # 等待回复生成
        print("等待回复生成...", file=sys.stderr)
        await asyncio.sleep(5)
        
        # 检测回复完成
        last_text = ""
        stable_count = 0
        
        for i in range(wait_time):
            await asyncio.sleep(1)
            
            try:
                current_text = await page.evaluate('''() => {
                    const main = document.querySelector('main') || document.body;
                    return main.innerText || '';
                }''')
                
                if current_text == last_text:
                    stable_count += 1
                    if stable_count >= 3:
                        print(f"内容已稳定，共等待 {i+1} 秒", file=sys.stderr)
                        break
                else:
                    stable_count = 0
                    last_text = current_text
                    
            except Exception as e:
                print(f"获取文本出错: {e}", file=sys.stderr)
        
        # 提取回复
        reply_text = ""
        try:
            all_text = await page.evaluate('''() => {
                const main = document.querySelector('main') || document.body;
                return main.innerText;
            }''')
            
            lines = all_text.split('\n')
            user_msg_found = False
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                if message in line:
                    user_msg_found = True
                    continue
                if not user_msg_found:
                    continue
                if 'Send a Message' in line or ('Message' in line and len(line) < 20):
                    continue
                if 'Thought Process' in line:
                    reply_lines = []
                    for j in range(lines.index(line) + 1, len(lines)):
                        next_line = lines[j].strip()
                        if not next_line:
                            continue
                        if 'Z.ai' in next_line and 'Chatbot' in next_line:
                            break
                        if next_line in ['Thinking...', 'Skip', 'Thought Process']:
                            continue
                        reply_lines.append(next_line)
                    
                    if reply_lines:
                        filtered = []
                        for rl in reply_lines:
                            if any(kw in rl for kw in ['Option', 'Select', 'Refine', 'Formulate', 'Draft', 'Analysis']):
                                continue
                            filtered.append(rl)
                        reply_text = filtered[-1] if filtered else reply_lines[-1]
                    break
            
        except Exception as e:
            print(f"提取文本失败: {e}", file=sys.stderr)
        
        await browser.close()
        
        return {
            'success': bool(reply_text),
            'message': message,
            'reply': reply_text or '无法提取文本'
        }

if __name__ == '__main__':
    msg = sys.argv[1] if len(sys.argv) > 1 else "你好"
    result = asyncio.run(chat_with_zai(msg))
    print(json.dumps(result, ensure_ascii=False))
