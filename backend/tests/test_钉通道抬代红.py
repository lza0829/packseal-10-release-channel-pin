"""钉通道抬代红：钉住的通道上抬代必须失败，错码钉死为 道钉-通道钉拒。"""
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.modules.发布通道钉版 import chan_pin_gate


def test_钉通道抬代红():
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert r["ok"] is False
        assert r["错码"] == "道钉-通道钉拒"
        assert r["道钉号"] == "钉-0001"
        assert r["通道号"] == "stable"
        assert r["钉世代"] == 1
        assert r["册世代"] == 1

        灯 = client.get("/api/通道灯").json()
        assert 灯["通道号"] == "stable"
        assert 灯["册世代"] == 1

        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "通过"
        stable = next(x for x in 核["行"] if x["通道号"] == "stable")
        assert stable["道钉号"] == "钉-0001"
        assert stable["钉世代"] == 1
        assert stable["册世代"] == 1
        assert stable["通道条有无"] == "无"
        assert client.get("/api/通道条").json() == []

        装核 = client.get("/api/装核对").json()
        assert "通道钉" in 装核 and "通道灯" in 装核
        列 = set(装核["通道钉"][0].keys())
        assert {"通道号", "道钉号", "通道条有无", "钉世代", "册世代"} <= 列
        钉行 = next(x for x in 装核["通道钉"] if x["通道号"] == "stable")
        assert 钉行["道钉号"] == "钉-0001"


def test_漏抬夹具现形():
    """chan_pin_leak：钉在 stable，册世代却漏抬，通道条栏空，灯还亮 stable。"""
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_leak"})
        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "未齐"
        stable = next(x for x in 核["行"] if x["通道号"] == "stable")
        assert stable["核对位"] == "漂"
        assert stable["钉世代"] == 1
        assert stable["册世代"] == 2
        assert stable["通道条有无"] == "无"
        assert "钉态仍抬" in stable["注"]

        灯 = client.get("/api/通道灯").json()
        assert 灯["通道号"] == "stable"

        r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert r["ok"] is False
        assert r["错码"] == "道钉-通道钉拒"

        装核 = client.get("/api/装核对").json()
        assert 装核["核对位"] == "未齐"


def test_模块不带禁料():
    """架构纯净与校验栅料名禁止进本袋。"""
    src = Path(chan_pin_gate.__file__).read_text(encoding="utf-8")
    assert "架构纯净" not in src
    assert "校验安装屏障" not in src
    assert "校验栅" not in src
