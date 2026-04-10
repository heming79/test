import click
import asyncio
import wave
import os
from dotenv import load_dotenv
from volc_asr.client import VolcASRClient, ASRConfig, ASRModel

load_dotenv()

@click.group()
def cli():
    """火山云流式语音识别命令行工具"""
    pass

@cli.command()
@click.argument('audio_file', type=click.Path(exists=True))
@click.option('--model', default='doubao-lite', type=click.Choice(['doubao-lite', 'doubao-pro']), help='语音识别模型')
@click.option('--language', default='zh-CN', help='语言代码')
@click.option('--sample-rate', default=16000, type=int, help='采样率')
@click.option('--format', default='pcm', help='音频格式')
@click.option('--no-punctuation', is_flag=True, help='禁用标点符号')
@click.option('--no-itn', is_flag=True, help='禁用逆文本规范化')
def recognize(audio_file, model, language, sample_rate, format, no_punctuation, no_itn):
    """识别音频文件"""
    access_key = os.getenv("VOLC_ACCESS_KEY")
    secret_key = os.getenv("VOLC_SECRET_KEY")
    
    if not access_key or not secret_key:
        click.echo("错误：请设置VOLC_ACCESS_KEY和VOLC_SECRET_KEY环境变量")
        return
    
    client = VolcASRClient(access_key, secret_key)
    
    config = ASRConfig(
        model=ASRModel(model),
        language=language,
        format=format,
        sample_rate=sample_rate,
        enable_punctuation=not no_punctuation,
        enable_itn=not no_itn
    )
    
    async def run_recognition():
        # 读取音频文件
        try:
            if audio_file.lower().endswith('.wav'):
                # 检查文件头是否为RIFF
                with open(audio_file, 'rb') as f:
                    header = f.read(4)
                    if header != b'RIFF':
                        click.echo("错误：文件不是有效的WAV格式")
                        click.echo("提示：文件可能是OGG格式，请使用ffmpeg转换")
                        return
                
                with wave.open(audio_file, 'rb') as wf:
                    if wf.getnchannels() != 1:
                        click.echo("错误：只支持单声道音频")
                        return
                    if wf.getsampwidth() != 2:
                        click.echo("错误：只支持16位PCM音频")
                        return
                    if wf.getframerate() != sample_rate:
                        click.echo(f"错误：采样率不匹配，需要{sample_rate}Hz")
                        return
                    
                    audio_data = wf.readframes(wf.getnframes())
            elif audio_file.lower().endswith('.ogg'):
                click.echo("警告：OGG格式需要先转换为PCM格式")
                click.echo("请使用ffmpeg转换：ffmpeg -i input.ogg -ac 1 -ar 16000 -f s16le output.pcm")
                return
            else:
                with open(audio_file, 'rb') as f:
                    audio_data = f.read()
            
            async def audio_stream():
                chunk_size = sample_rate * 2  # 1秒的音频数据
                for i in range(0, len(audio_data), chunk_size):
                    yield audio_data[i:i+chunk_size]
                    await asyncio.sleep(0.1)
            
            click.echo("正在识别...")
            results = []
            async for result in client.recognize_stream(audio_stream(), config):
                click.echo(f"识别结果：{result}")
                results.append(result)
            
            click.echo("\n最终结果：")
            click.echo("=" * 50)
            click.echo("".join(results))
        except Exception as e:
            click.echo(f"识别错误：{str(e)}")
    
    asyncio.run(run_recognition())

@cli.command()
def list_models():
    """列出支持的语音识别模型"""
    click.echo("支持的语音识别模型：")
    click.echo("  doubao-lite - 轻量级模型，低延迟")
    click.echo("  doubao-pro - 专业级模型，高精度")

if __name__ == '__main__':
    cli()