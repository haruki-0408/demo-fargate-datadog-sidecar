import os
import time
from typing import Optional
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from datadog import initialize, statsd
import uvicorn

options = {
    'statsd_host': os.getenv('DD_AGENT_HOST', '127.0.0.1'),
    'statsd_port': int(os.getenv('DD_DOGSTATSD_PORT', '8125'))
}

initialize(**options)

# 共通タグ
COMMON_TAGS = [
    f"environment:{os.getenv('DD_ENV', 'demo')}",
    f"service:{os.getenv('DD_SERVICE', 'demo-api')}"
]

def track_api_request(
    endpoint: str,
    method: str,
    status_code: int,
    response_time: float,
    request_size: int,
    response_size: int,
    extra_tags: Optional[list] = None
):
    """APIリクエストの包括的なメトリクス送信"""
    tags = COMMON_TAGS + [
        f"endpoint:{endpoint}",
        f"method:{method}",
        f"status_code:{status_code}",
        f"status_family:{status_code // 100}xx"
    ]

    if extra_tags:
        tags.extend(extra_tags)

    # 1. COUNT: リクエスト総数
    statsd.increment('demo-api.requests.count', tags=tags)

    # 2. COUNT: エラー数
    if status_code >= 400:
        statsd.increment('demo-api.requests.errors', tags=tags)

    # 3. HISTOGRAM: レスポンスタイム
    statsd.histogram('demo-api.response.time_ms', response_time, tags=tags)

    # 4. DISTRIBUTION: リクエストサイズ
    statsd.distribution('demo-api.request.size_bytes', request_size, tags=tags)

    # 5. DISTRIBUTION: レスポンスサイズ
    statsd.distribution('demo-api.response.size_bytes', response_size, tags=tags)


app = FastAPI(
    title="Demo Fargate Datadog API",
    description="APIエンドポイント監視デモ（DogStatsDメトリクス送信）",
    version="1.0.0"
)

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    """全てのHTTPリクエストでメトリクスを自動送信するミドルウェア"""
    # リクエスト開始時刻
    start_time = time.time()

    # リクエストサイズを取得
    request_size = int(request.headers.get("content-length", 0))

    try:
        # 次のミドルウェアまたはエンドポイント処理を実行
        response: Response = await call_next(request)

        # レスポンスサイズを取得
        response_size = int(response.headers.get("content-length", 0))

        # レスポンスタイムを計算（ミリ秒）
        response_time = (time.time() - start_time) * 1000

        # メトリクス送信
        track_api_request(
            endpoint=request.url.path,
            method=request.method,
            status_code=response.status_code,
            response_time=response_time,
            request_size=request_size,
            response_size=response_size
        )

        return response

    except Exception as e:
        # エラー発生時もメトリクス送信
        response_time = (time.time() - start_time) * 1000

        track_api_request(
            endpoint=request.url.path,
            method=request.method,
            status_code=500,
            response_time=response_time,
            request_size=request_size,
            response_size=0
        )

        # エラーレスポンスを返す
        return JSONResponse(
            status_code=500,
            content={"error": "Internal Server Error", "detail": str(e)}
        )


# ヘルスチェック用
@app.get("/")
async def health_check():
    return {"status": "healthy"}


# ユーザー一覧取得
@app.get("/api/v1/users")
async def get_users():
    time.sleep(0.05)
    return {
        "users": [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
            {"id": 3, "name": "Charlie"}
        ]
    }

# エラーエンドポイント（エラー率テスト用）
@app.get("/api/v1/error")
async def error_endpoint():
    return JSONResponse(
        status_code=500,
        content={"error": "This is a test error"}
    )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=80)
