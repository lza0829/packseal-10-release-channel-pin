"""通道条半写回滚：半截通道条拉起后禁假抬代，半条在窗抬代失败闭。"""
from fastapi.testclient import TestClient

from app.main import app


def test_半写拉起回滚():
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        client.post("/api/钉通道", json={"通道号": "stable", "钉态": "放开"})

        h = client.post("/api/通道条半写", json={"目标通道": "beta"}).json()
        assert h["ok"] is True
        assert h["半"] is True
        assert h["册世代"] == 2

        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "未齐"
        beta = next(x for x in 核["行"] if x["通道号"] == "beta")
        assert beta["通道条有无"] == "半"
        assert "半条未收" in beta["注"]

        r = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert r["ok"] is False
        assert r["错码"] == "道钉-半条未收"

        拉 = client.post("/api/通道钉拉起").json()
        assert 拉["ok"] is True
        assert 拉["收"] == 1
        assert 拉["册世代"] == 1
        assert 拉["楔号"]

        核2 = client.get("/api/通道钉核对").json()
        assert 核2["核对位"] == "通过"
        assert client.get("/api/通道条").json() == []
        灯 = client.get("/api/通道灯").json()
        assert 灯["通道号"] == "stable"
        assert 灯["册世代"] == 1

        楔 = client.get("/api/列表/回滚楔").json()
        assert any("半条回滚" in w["结果"] for w in 楔)

        t = client.post("/api/抬代", json={"目标通道": "beta"}).json()
        assert t["ok"] is True
        assert t["册世代"] == 2
        条 = client.get("/api/通道条", params={"通道号": "beta"}).json()
        assert len(条) == 1
        assert 条[0]["态"] == "立"


def test_钉住半写亦拒():
    """钉住的通道连半条都不许起，闸先拒。"""
    with TestClient(app) as client:
        client.post("/api/通道钉复位", json={"夹具": "chan_pin_ban"})
        h = client.post("/api/通道条半写", json={"目标通道": "beta"}).json()
        assert h["ok"] is False
        assert h["错码"] == "道钉-通道钉拒"
        assert client.get("/api/通道条").json() == []
        核 = client.get("/api/通道钉核对").json()
        assert 核["核对位"] == "通过"
