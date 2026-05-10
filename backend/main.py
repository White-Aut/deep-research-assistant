from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json
from backend.graph.workflow import run_research

app = FastAPI()

# 允许前端跨域访问（file:// 或 localhost）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/research")
async def research_endpoint(request: Request):
    body = await request.json()
    topic = body.get("topic", "").strip()
    if not topic:
        return StreamingResponse(
            iter([json.dumps({"type": "error", "message": "课题不能为空"})]),
            media_type="text/event-stream"
        )

    async def event_generator():
        queue: asyncio.Queue = asyncio.Queue()
        # 提取用户自定义 LLM 配置
        llm_config = {
            "api_key": body.get("api_key", "").strip(),
            "model": body.get("model", "").strip(),
            "base_url": body.get("base_url", "").strip(),
        }
        # 启动研究任务
        task = asyncio.create_task(run_research(topic, queue, llm_config))
        # 持续从队列读取事件并发送
        while True:
            event = await queue.get()
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            if event.get("type") == "done" or event.get("type") == "error":
                break
        await task  # 确保任务结束

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)