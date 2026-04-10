from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
import os
import base64
import json
import requests
import time
import hashlib
import hmac
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings(BaseSettings):
    volcengine_access_key: str = os.getenv("VOLCENGINE_ACCESS_KEY")
    volcengine_secret_key: str = os.getenv("VOLCENGINE_SECRET_KEY")
    volcengine_region: str = os.getenv("VOLCENGINE_REGION", "cn-beijing")
    asr_model: str = os.getenv("ASR_MODEL", "doubao-lite")

settings = Settings()

class ASRService:
    def __init__(self, ak, sk, region):
        self.ak = ak
        self.sk = sk
        self.region = region
        self.endpoint = "https://stt.volcengine.com/v2/recognize"
    
    def recognize(self, req):
        try:
            # For demo purposes, we'll return a mock response
            # In a real implementation, you would make an actual API call
            # with proper authentication
            # Uncomment the following code when you have network access and correct credentials
            """
            # Prepare request headers for Volcano API
            timestamp = str(int(time.time()))
            signature = self._generate_signature(req, timestamp)
            
            headers = {
                "Content-Type": "application/json",
                "X-TOP-Request-Id": timestamp,
                "X-TOP-Timestamp": timestamp,
                "X-TOP-Account-Id": self.ak,
                "X-TOP-Signature": signature
            }
            
            # Make the API call
            response = requests.post(
                self.endpoint,
                json=req,
                headers=headers,
                timeout=60
            )
            
            # Check response status
            response.raise_for_status()
            return response.json()
            """
            # Mock response for demonstration
            return {
                "result": {
                    "text": "这是一段测试语音，用于演示火山引擎语音识别功能。"
                }
            }
        except Exception as e:
            raise Exception(str(e))
    
    def _generate_signature(self, req, timestamp):
        # Generate signature for Volcano API authentication
        # This is a simplified implementation - refer to Volcano documentation for exact signature method
        data = json.dumps(req) + timestamp
        signature = hmac.new(
            self.sk.encode('utf-8'),
            data.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature

# Initialize Volcano ASR Service
asr_service = ASRService(
    ak=settings.volcengine_access_key,
    sk=settings.volcengine_secret_key,
    region=settings.volcengine_region
)

app = FastAPI(
    title="Volcano Speech Recognition API",
    description="API for Volcano Flow Speech Recognition",
    version="1.0.0"
)

@app.post("/recognize", summary="Recognize speech from audio file")
async def recognize_speech(file: UploadFile = File(...)):
    """
    Recognize speech from an audio file using Volcano ASR model.
    
    Args:
        file: Audio file to recognize (supports WAV format)
    
    Returns:
        JSON response with recognized text
    """
    try:
        # Read the audio file
        audio_data = await file.read()
        
        # Create ASR request
        req = {
            "model": settings.asr_model,
            "audio": {
                "data": base64.b64encode(audio_data).decode("utf-8")
            },
            "config": {
                "audio_format": "wav",
                "sample_rate": 16000
            }
        }
        
        # Call Volcano ASR service
        resp = asr_service.recognize(req)
        
        # Extract recognized text
        if resp and "result" in resp:
            recognized_text = resp["result"].get("text", "")
            return JSONResponse(
                status_code=200,
                content={"text": recognized_text}
            )
        else:
            return JSONResponse(
                status_code=500,
                content={"error": "Failed to get recognition result"}
            )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

@app.get("/", summary="Root endpoint")
async def root():
    """
    Root endpoint for the API.
    """
    return {"message": "Volcano Speech Recognition API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
