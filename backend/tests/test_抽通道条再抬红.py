"""抽通道条再抬红：无条却世代上涨即错；邻通道票禁串。"""
from fastapi.testclient import TestClient

from app.main import app


def test_抽条再抬红():
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        client.post("/api/钉通道", json={"通道号": "stable", "钉态": "放开"})
        r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert r["ok"] is True

        抽 = client.post("/api/抽通道条", json={"通道号": "beta"}).json()
        assert 抽["ok"] is True
        assert 抽["抽"] == r["条号"]
        assert client.get("/api/通道条").json() == []

        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "未齐"
        beta = next(x for x in 核["行"] if x["通道号"] == "beta")
        assert beta["核对位"] == "漂"
        assert beta["册世代"] == 2
        assert beta["通道条有无"] == "无"
        assert "无条却涨" in beta["注"]

        再 = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert 再["ok"] is False
        assert 再["错码"] == "道钉-世代漂"
        assert 再["册世代"] == 2
        assert 再["基准"] == 0


def test_邻通道票禁串():
    """beta 的立条不能替 stable 作证：手改回 stable 后仍报漂。"""
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        client.post("/api/钉通道", json={"通道号": "stable", "钉态": "放开"})
        r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert r["ok"] is True

        改 = client.post("/api/改册代", json={"通道号": "stable", "册世代": 2}).json()
        assert 改["ok"] is True

        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "未齐"
        stable = next(x for x in 核["行"] if x["通道号"] == "stable")
        beta = next(x for x in 核["行"] if x["通道号"] == "beta")
        assert beta["通道条有无"] == "有"
        assert stable["通道条有无"] == "无"
        assert stable["核对位"] == "漂"
        assert stable["册世代"] == 2
        assert stable["钉世代"] == 1

        再 = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert 再["ok"] is False
        assert 再["错码"] == "道钉-世代漂"
