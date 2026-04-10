from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import Optional, AsyncGenerator
import asyncio
import os
from dotenv import load_dotenv
from volc_asr.client import VolcASRClient, ASRConfig, ASRModel

# 加载环境变量
load_dotenv()

app = FastAPI(
    title="火山云流式语音识别API",
    description="基于火山云大模型的实时语音识别服务",
    version="1.0.0"
)

# 初始化ASR客户端
access_key = os.getenv("VOLC_ACCESS_KEY")
secret_key = os.getenv("VOLC_SECRET_KEY")
region = os.getenv("VOLC_REGION", "cn-north-1")

asr_client = None
if access_key and secret_key:
    asr_client = VolcASRClient(access_key, secret_key, region)
else:
    print("警告：未配置VOLC_ACCESS_KEY和VOLC_SECRET_KEY环境变量，语音识别功能将不可用")

class ASRRequest(BaseModel):
    model: ASRModel = Field(ASRModel.DOUBAO_LITE, description="语音识别模型")
    language: str = Field("zh-CN", description="语言代码")
    format: str = Field("pcm", description="音频格式")
    sample_rate: int = Field(16000, description="采样率")
    enable_punctuation: bool = Field(True, description="是否启用标点符号")
    enable_itn: bool = Field(True, description="是否启用逆文本规范化")

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
        <head>
            <title>火山云流式语音识别</title>
        </head>
        <body>
            <h1>火山云流式语音识别API</h1>
            <p>请使用WebSocket连接到/ws进行实时语音识别</p>
            <p>API文档: <a href="/docs">/docs</a> | <a href="/redoc">/redoc</a></p>
        </body>
    </html>
    """)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # 检查ASR客户端是否初始化
    if not asr_client:
        await websocket.send_json({"error": "未配置VOLC_ACCESS_KEY和VOLC_SECRET_KEY环境变量"})
        await websocket.close()
        return
    
    # 接收配置
    try:
        config_data = await websocket.receive_json()
        config = ASRRequest(**config_data)
    except:
        config = ASRRequest()
    
    asr_config = ASRConfig(
        model=config.model,
        language=config.language,
        format=config.format,
        sample_rate=config.sample_rate,
        enable_punctuation=config.enable_punctuation,
        enable_itn=config.enable_itn
    )
    
    # 创建音频流生成器
    async def audio_stream() -> AsyncGenerator[bytes, None]:
        while True:
            try:
                data = await websocket.receive_bytes()
                yield data
            except WebSocketDisconnect:
                break
    
    try:
        # 开始语音识别
        async for result in asr_client.recognize_stream(audio_stream(), asr_config):
            await websocket.send_json({"result": result})
    except Exception as e:
        await websocket.send_json({"error": str(e)})

@app.post("/asr/sync", summary="同步语音识别")
async def sync_asr(audio_data: bytes, config: Optional[ASRRequest] = None):
    """
    同步语音识别接口，适用于短音频
    """
    if not asr_client:
        raise HTTPException(status_code=500, detail="未配置VOLC_ACCESS_KEY和VOLC_SECRET_KEY环境变量")
    
    if config is None:
        config = ASRRequest()
    
    asr_config = ASRConfig(
        model=config.model,
        language=config.language,
        format=config.format,
        sample_rate=config.sample_rate,
        enable_punctuation=config.enable_punctuation,
        enable_itn=config.enable_itn
    )
    
    async def audio_stream() -> AsyncGenerator[bytes, None]:
        yield audio_data
    
    results = []
    async for result in asr_client.recognize_stream(audio_stream(), asr_config):
        results.append(result)
    
    return {"results": results, "full_text": "".join(results)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)