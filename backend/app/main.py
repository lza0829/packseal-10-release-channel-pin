from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import seed
from app.modules.发布通道钉版 import chan_pin_gate
from app.routers import api

app = FastAPI(title="装封", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.on_event("startup")
def _启动():
    seed.初始化库()
    chan_pin_gate.初始化通道钉()


app.include_router(api)
