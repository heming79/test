#!/usr/bin/env python3
"""
火山云流式语音识别示例
"""

import asyncio
import websockets
import json
import wave
import time

def read_audio_file(file_path):
    """读取音频文件"""
    with wave.open(file_path, 'rb') as wf:
        if wf.getnchannels() != 1:
            raise ValueError("只支持单声道音频")
        if wf.getsampwidth() != 2:
            raise ValueError("只支持16位PCM音频")
        if wf.getframerate() != 16000:
            raise ValueError("只支持16kHz采样率")
        
        return wf.readframes(wf.getnframes())

async def recognize_audio(audio_file):
    """使用WebSocket进行实时识别"""
    async with websockets.connect('ws://localhost:8000/ws') as websocket:
        # 发送配置
        config = {
            "model": "doubao-lite",
            "language": "zh-CN",
            "sample_rate": 16000
        }
        await websocket.send(json.dumps(config))
        
        # 读取音频文件
        audio_data = read_audio_file(audio_file)
        
        # 分块发送音频
        chunk_size = 16000 * 2  # 1秒的音频数据
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i:i+chunk_size]
            await websocket.send(chunk)
            await asyncio.sleep(0.1)
        
        # 接收识别结果
        results = []
        while True:
            try:
                response = await websocket.recv()
                result = json.loads(response)
                if 'result' in result:
                    print(f"识别结果：{result['result']}")
                    results.append(result['result'])
                elif 'error' in result:
                    print(f"错误：{result['error']}")
                    break
            except websockets.exceptions.ConnectionClosed:
                break
        
        print("\n最终识别结果：")
        print("".join(results))

if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("用法：python example.py <音频文件路径>")
        sys.exit(1)
    
    audio_file = sys.argv[1]
    asyncio.run(recognize_audio(audio_file))