# Volcano Speech Recognition System

## Overview

This project provides a comprehensive speech recognition system using Volcano Engine's ASR (Automatic Speech Recognition) service. It includes both a FastAPI web API and a command-line interface for recognizing speech from audio files.

## Features

- **FastAPI Web API** with automatic documentation
- **Command-line interface** for easy usage
- **Support for WAV audio files**
- **Configurable through environment variables**

## Project Structure

```
├── main.py              # FastAPI application
├── cli.py               # Command-line interface
├── requirements.txt     # Project dependencies
├── .env                 # Configuration file
└── README.md            # This documentation
```

## Installation

1. **Clone the repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Edit the `.env` file with your Volcano Engine credentials:
   ```
   # Volcano Speech Recognition Configuration
   VOLCENGINE_ACCESS_KEY=your_access_key
   VOLCENGINE_SECRET_KEY=your_secret_key
   VOLCENGINE_REGION=cn-beijing

   # ASR Model Configuration
   ASR_MODEL=doubao-lite
   ```

## Usage

### Command-line Interface

```bash
python cli.py <audio_file.wav>
```

### FastAPI Web API

1. **Start the server**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

2. **Access the API documentation**
   Open your browser and navigate to `http://localhost:8000/docs` to view the interactive API documentation.

3. **Make a request**
   - Using curl:
     ```bash
     curl -X POST "http://localhost:8000/recognize" -F "file=@path/to/audio.wav"
     ```
   - Using Python:
     ```python
     import requests
     url = "http://localhost:8000/recognize"
     with open("path/to/audio.wav", "rb") as f:
         files = {"file": f}
         response = requests.post(url, files=files)
     print(response.json())
     ```

## API Endpoints

### POST /recognize

**Description**: Recognize speech from an audio file using Volcano ASR model.

**Request**: Multipart form data with a file field named `file` containing the audio file.

**Response**: JSON object with the recognized text:
```json
{
  "text": "Recognized speech text"
}
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| VOLCENGINE_ACCESS_KEY | Your Volcano Engine access key | - |
| VOLCENGINE_SECRET_KEY | Your Volcano Engine secret key | - |
| VOLCENGINE_REGION | Volcano Engine region | cn-beijing |
| ASR_MODEL | ASR model to use | doubao-lite |

## Troubleshooting

1. **API Key Issues**
   - Ensure your Volcano Engine access key and secret key are correct
   - Verify that your account has permission to use the ASR service

2. **Audio File Issues**
   - Ensure the audio file is in WAV format
   - Verify the audio sample rate is 16kHz (recommended)

3. **Network Issues**
   - Check your internet connection
   - Ensure the Volcano API endpoint is reachable

## Notes

- This implementation uses Volcano Engine's ASR service
- For more information about the Volcano ASR API, refer to the official documentation
- The signature generation method in this implementation is simplified. For production use, please refer to the official Volcano documentation for the exact signature method
