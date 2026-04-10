import click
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
    volcengine_access_key: str = os.getenv("VOLCENGINE_ACCESS_KEY","eNKwQil2oabxHcgBVdB1K7bpiFcS3V05")
    volcengine_secret_key: str = os.getenv("VOLCENGINE_SECRET_KEY","L-Gm3XDNYJtz-n_MS49zUNfRbGUEOTBH")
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

@click.command()
@click.argument('audio_file', type=click.Path(exists=True))
def recognize(audio_file):
    """
    Recognize speech from an audio file using Volcano ASR model.
    
    AUDIO_FILE: Path to the audio file to recognize (supports WAV format)
    """
    try:
        # Read the audio file
        with open(audio_file, 'rb') as f:
            audio_data = f.read()
        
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
        click.echo(f"Recognizing speech from {audio_file}...")
        resp = asr_service.recognize(req)
        
        # Extract recognized text
        if resp and "result" in resp:
            recognized_text = resp["result"].get("text", "")
            click.echo(f"Recognized text: {recognized_text}")
        else:
            click.echo("Error: Failed to get recognition result")
    except Exception as e:
        click.echo(f"Error: {str(e)}")

if __name__ == '__main__':
    recognize()
