# 火山云流式语音识别服务

基于火山云大模型的实时语音识别服务，提供FastAPI接口和命令行工具。

## 功能特性

- ✅ 实时流式语音识别
- ✅ 支持多种语音模型（doubao-lite, doubao-pro）
- ✅ FastAPI Web接口
- ✅ 命令行工具
- ✅ 自动生成API文档
- ✅ 支持PCM和WAV音频格式

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制并编辑环境变量配置文件：

```bash
cp .env.example .env
```

在`.env`文件中填入您的火山云API密钥：

```env
VOLC_ACCESS_KEY=your_access_key
VOLC_SECRET_KEY=your_secret_key
VOLC_REGION=cn-north-1
```

### 3. 运行FastAPI服务

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

访问API文档：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口

### WebSocket实时识别

**端点：** `ws://localhost:8000/ws`

**使用方法：**

1. 建立WebSocket连接
2. 发送配置JSON（可选）
3. 发送音频字节流
4. 接收识别结果

**示例配置：**

```json
{
    "model": "doubao-lite",
    "language": "zh-CN",
    "sample_rate": 16000,
    "enable_punctuation": true
}
```

### 同步识别接口

**端点：** `POST /asr/sync`

**请求体：** 音频字节流

**响应：**

```json
{
    "results": ["你好", "世界"],
    "full_text": "你好世界"
}
```

## 命令行工具

### 识别音频文件

```bash
python cli.py recognize audio.pcm
```

**参数：**

- `--model`: 选择模型（doubao-lite/doubao-pro）
- `--language`: 语言代码（默认zh-CN）
- `--sample-rate`: 采样率（默认16000）
- `--no-punctuation`: 禁用标点符号
- `--no-itn`: 禁用逆文本规范化

### 列出支持的模型

```bash
python cli.py list-models
```

## 支持的音频格式

- PCM（16位，单声道，16kHz采样率）
- WAV（单声道，16位，16kHz采样率）

## 技术栈

- FastAPI: Web框架
- Uvicorn: ASGI服务器
- WebSockets: 实时通信
- 火山云ASR API: 语音识别引擎

## 注意事项

1. 请确保您的火山云账户已开通语音识别服务
2. 音频格式必须为16位PCM单声道，采样率16kHz
3. 流式识别建议分块发送，每块约100ms

## 开发

### 项目结构

```
.
├── main.py              # FastAPI主文件
├── cli.py               # 命令行工具
├── requirements.txt     # 依赖列表
├── .env.example        # 环境变量模板
├── README.md           # 项目文档
└── volc_asr/
    └── client.py       # 火山云ASR客户端
```

### 测试

```bash
python -m pytest
```

## 许可证

MIT License