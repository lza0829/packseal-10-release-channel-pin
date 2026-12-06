"""未钉抬代绿：放开钉后抬代成功，通道条立证，灯同源换通道；十水位可回翻。"""
from fastapi.testclient import TestClient

from app.main import app


def test_未钉抬代绿():
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        p = client.post("/api/钉通道", json={"通道号": "stable", "钉态": "放开"}).json()
        assert p["ok"] is True
        assert p["道钉号"] == "钉-0001"

        r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert r["ok"] is True
        assert r["通道号"] == "beta"
        assert r["钉世代"] == 2
        assert r["册世代"] == 2
        assert r["条号"].startswith("条-")

        灯 = client.get("/api/通道灯").json()
        assert 灯["通道号"] == "beta"
        assert 灯["册世代"] == 2

        条 = client.get("/api/通道条", params={"通道号": "beta"}).json()
        assert len(条) == 1
        assert 条[0]["条号"] == r["条号"]
        assert 条[0]["钉世代"] == 2
        assert 条[0]["态"] == "立"

        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "通过"
        beta = next(x for x in 核["行"] if x["通道号"] == "beta")
        assert beta["册世代"] == 2
        assert beta["通道条有无"] == "有"
        assert 核["灯"]["通道号"] == "beta"


def test_十水位可回翻():
    """连抬十代立十条，点验水位后可回翻到任意立证世代。"""
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        client.post("/api/钉通道", json={"通道号": "stable", "钉态": "放开"})
        for i in range(10):
            r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
            assert r["ok"] is True
            assert r["册世代"] == 2 + i

        导 = client.get("/api/导出钉世代").json()
        立 = [w for w in 导["水位"] if w["态"] == "立"]
        assert len(立) == 10
        assert [w["钉世代"] for w in 立] == list(range(2, 12))
        assert {p["道钉号"] for p in 导["钉簿"]} == {"钉-0001", "钉-0002"}

        回 = client.post("/api/回翻", json={"目标世代": 3}).json()
        assert 回["ok"] is True
        assert 回["册世代"] == 3
        灯 = client.get("/api/通道灯").json()
        assert 灯["通道号"] == "beta"
        assert 灯["册世代"] == 3
        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "通过"

        导2 = client.get("/api/导出钉世代").json()
        assert len([w for w in 导2["水位"] if w["态"] == "立"]) == 2
        assert len([w for w in 导2["水位"] if w["态"] == "翻"]) == 8

        再 = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert 再["ok"] is True
        assert 再["册世代"] == 4

        无 = client.post("/api/回翻", json={"目标世代": 99}).json()
        assert 无["ok"] is False
        assert 无["错码"] == "道钉-无条回翻"
