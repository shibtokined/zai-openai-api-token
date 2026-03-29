#!/usr/bin/env python3
"""
Z.ai OpenAI Compatible API
将 z.ai (智谱AI/GLM) 封装为 OpenAI 兼容的 API 服务

支持模型:
- glm-5
- glm-5-turbo ⭐
- glm-4.7

作者: shibtokin
版本: 1.2.0
"""

import os
import sys
import json
import subprocess
import re
from http.server import HTTPServer, BaseHTTPRequestHandler

class APIHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_json({"status": "ok", "service": "z.ai-api"})
        elif self.path == '/v1/models':
            self.send_json({
                "object": "list",
                "data": [
                    {"id": "glm-5", "object": "model", "owned_by": "z.ai"},
                    {"id": "glm-5-turbo", "object": "model", "owned_by": "z.ai"},
                    {"id": "glm-4.7", "object": "model", "owned_by": "z.ai"}
                ]
            })
        else:
            self.send_json({
                "name": "z.ai OpenAI Compatible API",
                "version": "1.2.0",
                "description": "OpenAI-compatible API wrapper for z.ai (GLM)",
                "models": ["glm-5", "glm-5-turbo", "glm-4.7"],
                "endpoints": ["/health", "/v1/models", "/v1/chat/completions"]
            })
    
    def do_POST(self):
        if self.path == '/v1/chat/completions':
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data)
                messages = data.get('messages', [])
                model = data.get('model', 'glm-5')
                
                # 提取用户消息
                user_msg = ""
                for msg in reversed(messages):
                    if msg.get('role') == 'user':
                        user_msg = msg.get('content', '')
                        break
                
                if not user_msg:
                    self.send_json({"error": "No user message"}, 400)
                    return
                
                # 调用 zai_chat.py
                reply = "服务暂时不可用"
                try:
                    result = subprocess.run(
                        ['python3', 'zai_chat.py', user_msg],
                        capture_output=True,
                        text=True,
                        timeout=180,
                        cwd=os.path.dirname(os.path.abspath(__file__))
                    )
                    
                    # 从 stdout 解析 JSON
                    output_lines = result.stdout.strip().split('\n')
                    reply = "解析失败"
                    
                    for line in output_lines:
                        line = line.strip()
                        if '"success"' in line and line.startswith('{'):
                            try:
                                parsed = json.loads(line)
                                reply = parsed.get('reply', '无回复')
                                break
                            except:
                                continue
                    
                    if reply == "解析失败":
                        try:
                            parsed = json.loads(result.stdout.strip())
                            reply = parsed.get('reply', '无回复')
                        except:
                            reply = result.stdout.strip()[-500:]
                    
                    # 清理回复
                    reply = self.clean_reply(reply)
                    
                except subprocess.TimeoutExpired:
                    reply = "请求超时"
                except Exception as e:
                    reply = f"错误: {str(e)}"
                
                self.send_json({
                    "id": "chatcmpl-" + os.urandom(6).hex(),
                    "object": "chat.completion",
                    "created": int(__import__('time').time()),
                    "model": model,
                    "choices": [{
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            "content": reply
                        },
                        "finish_reason": "stop"
                    }],
                    "usage": {
                        "prompt_tokens": len(user_msg.split()),
                        "completion_tokens": len(reply.split()),
                        "total_tokens": len(user_msg.split()) + len(reply.split())
                    }
                })
                
            except Exception as e:
                self.send_json({"error": str(e)}, 500)
        else:
            self.send_json({"error": "Not found"}, 404)
    
    def clean_reply(self, text):
        """清理回复内容，移除思考过程"""
        if not text:
            return "无回复"
        
        # 移除 </think> 标签及之前的内容
        if '</think>' in text:
            text = text.split('</think>')[-1].strip()
        
        # 移除 Thinking... 到正文开始前的内容
        lines = text.split('\n')
        filtered = []
        in_thinking = False
        
        # 思考过程的标记
        thinking_markers = [
            'Thinking...', 'Skip', '分析请求：', '问题：', '目标：',
            '隐含背景：', '解构', '语境1：', '语境2：', '构建回复结构：',
            '起草内容', '审查与完善', '**问题：**', '**分析**',
            '**目标：**', '**隐含背景：**', '**解构**', '**语境',
            'Thought Process', 'Thought:', '思考过程'
        ]
        
        # 正文开始的标记
        content_markers = [
            '首先需要', '答案是', '简单来说', '实际上', '正确答案是',
            '回复：', '最终回复：', 'Output:', 'Final Output:'
        ]
        
        for line in lines:
            stripped = line.strip()
            
            # 检测思考过程开始
            if any(marker in stripped for marker in thinking_markers):
                in_thinking = True
                continue
            
            # 检测正文开始（如果之前在思考中）
            if in_thinking and any(marker in stripped for marker in content_markers):
                in_thinking = False
            
            # 如果行很长且不像思考过程，也认为是正文
            if in_thinking and len(stripped) > 50 and not stripped.startswith('**') and not stripped.startswith('*'):
                in_thinking = False
            
            if not in_thinking:
                filtered.append(line)
        
        text = '\n'.join(filtered)
        
        # 移除页脚
        text = re.sub(r'Z\.ai - Free AI Chatbot.*?$', '', text, flags=re.MULTILINE).strip()
        
        # 移除开头的空行
        lines = text.split('\n')
        while lines and not lines[0].strip():
            lines.pop(0)
        
        return '\n'.join(lines).strip() or "无回复"
    
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())
    
    def log_message(self, format, *args):
        print(f"[{self.address_string()}] {format % args}")

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    server = HTTPServer(('0.0.0.0', port), APIHandler)
    print(f"🚀 Z.ai OpenAI Compatible API")
    print(f"版本: 1.2.0")
    print(f"服务地址: http://0.0.0.0:{port}")
    print(f"健康检查: curl http://localhost:{port}/health")
    print(f"模型列表: curl http://localhost:{port}/v1/models")
    print(f"聊天完成: curl -X POST http://localhost:{port}/v1/chat/completions \\")
    print(f"          -H 'Content-Type: application/json' \\")
    print(f"          -d '{{\"model\": \"glm-5-turbo\", \"messages\": [{{\"role\": \"user\", \"content\": \"你好\"}}]}}'")
    print("-" * 50)
    server.serve_forever()
