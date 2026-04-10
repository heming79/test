import asyncio
import websockets
import json
import hmac
import hashlib
import base64
import time
from typing import Optional, AsyncGenerator
from dataclasses import dataclass
from enum import Enum

class ASRModel(str, Enum):
    DOUBAO_LITE = "doubao-lite"
    DOUBAO_PRO = "doubao-pro"

@dataclass
class ASRConfig:
    model: ASRModel = ASRModel.DOUBAO_LITE
    language: str = "zh-CN"
    format: str = "pcm"
    sample_rate: int = 16000
    enable_punctuation: bool = True
    enable_itn: bool = True

class VolcASRClient:
    def __init__(self, access_key: str, secret_key: str, region: str = "cn-north-1"):
        self.access_key = access_key
        self.secret_key = secret_key
        self.region = region
        self.ws_url = "wss://openspeech.bytedance.com/api/v2/asr"
        
    def generate_auth_token(self) -> str:
        timestamp = str(int(time.time()))
        signature = hmac.new(
            self.secret_key.encode(),
            timestamp.encode(),
            digestmod=hashlib.sha256
        ).digest()
        signature_b64 = base64.b64encode(signature).decode()
        return f"{self.access_key}:{timestamp}:{signature_b64}"
    
    async def recognize_stream(
        self,
        audio_stream: AsyncGenerator[bytes, None],
        config: Optional[ASRConfig] = None
    ) -> AsyncGenerator[str, None]:
        if config is None:
            config = ASRConfig()
            
        auth_token = self.generate_auth_token()
        
        async with websockets.connect(
            self.ws_url,
            extra_headers={"Authorization": auth_token}
        ) as websocket:
            # 发送初始化请求
            init_request = {
                "header": {
                    "app_id": self.access_key,
                    "uid": "test_user"
                },
                "parameter": {
                    "asr": {
                        "model": config.model.value,
                        "language": config.language,
                        "format": config.format,
                        "sample_rate": config.sample_rate,
                        "enable_punctuation": config.enable_punctuation,
                        "enable_itn": config.enable_itn
                    }
                },
                "payload": {"message": "start"}
            }
            await websocket.send(json.dumps(init_request))
            
            # 启动音频发送任务
            async def send_audio():
                async for chunk in audio_stream:
                    await websocket.send(json.dumps({
                        "payload": {
                            "message": "audio",
                            "data": base64.b64encode(chunk).decode()
                        }
                    }))
                    await asyncio.sleep(0.01)  # 控制发送速率
                
                # 发送结束信号
                await websocket.send(json.dumps({
                    "payload": {"message": "end"}
                }))
            
            send_task = asyncio.create_task(send_audio())
            
            # 接收识别结果
            while True:
                try:
                    response = await websocket.recv()
                    result = json.loads(response)
                    
                    if "payload" in result and "result" in result["payload"]:
                        yield result["payload"]["result"]
                    
                    if result.get("payload", {}).get("message") == "finish":
                        break
                except websockets.exceptions.ConnectionClosed:
                    break
            
            await send_task