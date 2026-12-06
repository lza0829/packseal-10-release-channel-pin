from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app import service
from app.modules.发布通道钉版 import chan_pin_gate

api = APIRouter(prefix="/api")


class 求解体(BaseModel):
    目标包: str = Field(default="包甲")


class 钉通道体(BaseModel):
    通道号: str
    钉态: str = Field(default="钉住")
    钉世代: int | None = None


class 抬代体(BaseModel):
    目标通道: str = Field(default="beta")
    期望世代: int | None = None


class 半写体(BaseModel):
    目标通道: str = Field(default="beta")


class 抽条体(BaseModel):
    通道号: str


class 改册体(BaseModel):
    通道号: str
    册世代: int


class 回翻体(BaseModel):
    目标世代: int


class 复位体(BaseModel):
    夹具: str = Field(default="chan_pin_ban")


@api.get("/情概况")
def 情概况():
    return service.情概况()


@api.get("/列表/{name}")
def 列表(name: str):
    return service.列表(name)


@api.get("/装核对")
def 装核对():
    return service.装核对()


@api.post("/清场归零")
def 清场归零():
    return service.清场归零()


@api.post("/求解一撮")
def 求解一撮(body: 求解体):
    return service.求解一撮(body.目标包)


@api.post("/落入暂存")
def 落入暂存():
    return service.落入暂存()


@api.post("/推进解包")
def 推进解包():
    return service.推进解包()


@api.post("/提交装册")
def 提交装册():
    return service.提交装册()


@api.post("/半截提交")
def 半截提交():
    return service.半截提交()


@api.post("/钉通道")
def 钉通道(body: 钉通道体):
    return chan_pin_gate.钉通道(body.通道号, body.钉态, body.钉世代)


@api.post("/抬代")
def 抬代(body: 抬代体):
    return chan_pin_gate.抬代(body.目标通道, body.期望世代)


@api.post("/通道条半写")
def 通道条半写(body: 半写体):
    return chan_pin_gate.半写通道条(body.目标通道)


@api.post("/通道钉拉起")
def 通道钉拉起():
    return chan_pin_gate.拉起()


@api.post("/抽通道条")
def 抽通道条(body: 抽条体):
    return chan_pin_gate.抽通道条(body.通道号)


@api.post("/改册代")
def 改册代(body: 改册体):
    return chan_pin_gate.改册代(body.通道号, body.册世代)


@api.post("/回翻")
def 回翻(body: 回翻体):
    return chan_pin_gate.回翻(body.目标世代)


@api.post("/通道钉复位")
def 通道钉复位(body: 复位体):
    return chan_pin_gate.复位通道钉(body.夹具)


@api.get("/通道钉核对")
def 通道钉核对():
    return chan_pin_gate.通道钉核对()


@api.get("/通道灯")
def 通道灯():
    return chan_pin_gate.通道灯()


@api.get("/通道条")
def 通道条(通道号: str | None = None):
    return chan_pin_gate.读通道条(通道号)


@api.get("/导出钉世代")
def 导出钉世代():
    return chan_pin_gate.导出钉世代()
