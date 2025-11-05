import os

from loguru import logger
from openai import OpenAI


async def chat_with_ollama(messages: list[dict], callback=None):
    base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434/v1')
    model = os.getenv('OLLAMA_MODEL', 'qwen2:7b')
    logger.info(f"开始调用 Ollama: {base_url}, 模型: {model}")
    logger.info(f"消息内容: {messages}")

    client = OpenAI(
        base_url=base_url,
        api_key=os.getenv('OLLAMA_API_KEY', 'ollama')
    )

    try:
        response = client.chat.completions.create(
            model=model,
            stream=True,
            temperature=0.1,
            messages=messages
        )
        full_content = ""
        chunk_count = 0
        for chunk in response:
            if chunk.choices[0].delta.content is not None:
                content = chunk.choices[0].delta.content
                if callback:
                    await callback(content)
                full_content += content
                chunk_count += 1
        
        logger.info(f"Ollama 响应完成，总共接收 {chunk_count} 个片段，内容长度: {len(full_content)}")
        
        if not full_content:
            logger.warning("Ollama 返回内容为空！")
            error_msg = "\n\n⚠️ **大模型未返回内容，可能的原因：**\n" \
                       "1. Ollama 服务未启动（运行 `ollama serve`）\n" \
                       "2. 模型未安装（运行 `ollama pull qwen2:7b`）\n" \
                       "3. 模型名称配置错误（检查 .env 中的 OLLAMA_MODEL）\n"
            if callback:
                await callback(error_msg)
            return error_msg
        
        return full_content
    
    except Exception as e:
        logger.error(f"调用 Ollama 失败: {str(e)}")
        error_msg = f"\n\n❌ **调用大模型失败**: {str(e)}\n" \
                   f"请检查：\n" \
                   f"1. Ollama 服务是否运行: `ollama serve`\n" \
                   f"2. 模型是否已安装: `ollama list`\n" \
                   f"3. 配置是否正确: {base_url}\n"
        if callback:
            await callback(error_msg)
        return error_msg
