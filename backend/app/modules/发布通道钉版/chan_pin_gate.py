"""通道钉版闸：钉通道上的抬代必须失败闭。

权威只留一轴：通道钉簿按通道号持钉（钉世代为基准），装册本侧不另立通道列，
钉世代与册世代只此一轴可核，双写即漂。册代本主写册世代，通道条作证世代上涨，
回滚楔旁听，装情笺通道灯同源读本模块，求解簿只旁听不入闸。

错码前缀：道钉。钉态仍抬的败方错码钉死为「道钉-通道钉拒」。
"""
from __future__ import annotations

import json
import os
import sqlite3
import time
from pathlib import Path

from app.db import connect, rows

FIX = Path(os.environ.get("预置目录", str(Path(__file__).resolve().parents[4] / "fixtures")))

道钉通道钉拒 = "道钉-通道钉拒"
道钉半条未收 = "道钉-半条未收"
道钉世代漂 = "道钉-世代漂"
道钉对撞 = "道钉-对撞"
道钉无条回翻 = "道钉-无条回翻"
道钉无条可抽 = "道钉-无条可抽"
道钉钉态非法 = "道钉-钉态非法"

DDL = """
CREATE TABLE IF NOT EXISTS 元(
  键 TEXT PRIMARY KEY,
  值 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS 通道钉簿(
  道钉号 TEXT PRIMARY KEY,
  通道号 TEXT NOT NULL UNIQUE,
  钉世代 INTEGER NOT NULL,
  钉态 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS 通道条(
  条号 TEXT PRIMARY KEY,
  通道号 TEXT NOT NULL,
  钉世代 INTEGER NOT NULL,
  态 TEXT NOT NULL,
  时 TEXT NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS 通道条立证 ON 通道条(通道号,钉世代) WHERE 态='立';
CREATE TABLE IF NOT EXISTS 册代本(
  行号 INTEGER PRIMARY KEY CHECK(行号=1),
  通道号 TEXT NOT NULL,
  册世代 INTEGER NOT NULL
);
"""


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S")


def _ensure(con: sqlite3.Connection) -> None:
    con.executescript(DDL)
    con.execute("INSERT OR IGNORE INTO 元(键,值) VALUES('通道钉序号','0')")
    con.commit()


def _次号(con: sqlite3.Connection, 键: str, 前缀: str) -> str:
    con.execute("INSERT OR IGNORE INTO 元(键,值) VALUES(?, '0')", (键,))
    n = int(con.execute("SELECT 值 FROM 元 WHERE 键=?", (键,)).fetchone()["值"]) + 1
    con.execute("UPDATE 元 SET 值=? WHERE 键=?", (str(n), 键))
    return f"{前缀}-{n:04d}"


def _册(con: sqlite3.Connection) -> dict | None:
    r = con.execute("SELECT * FROM 册代本 WHERE 行号=1").fetchone()
    return dict(r) if r else None


def _钉(con: sqlite3.Connection, 通道号: str) -> dict | None:
    r = con.execute("SELECT * FROM 通道钉簿 WHERE 通道号=?", (通道号,)).fetchone()
    return dict(r) if r else None


def _基准世代(con: sqlite3.Connection, 通道号: str, 钉: dict | None) -> int:
    """最近立证水位；无立条则退回钉世代（钉即基准），皆无则 0。"""
    r = con.execute(
        "SELECT MAX(钉世代) g FROM 通道条 WHERE 通道号=? AND 态='立'", (通道号,)
    ).fetchone()
    if r and r["g"] is not None:
        return int(r["g"])
    return int(钉["钉世代"]) if 钉 else 0


def _装夹具(con: sqlite3.Connection, 夹具: str) -> None:
    data = json.loads((FIX / f"{夹具}.json").read_text(encoding="utf-8"))
    for p in data.get("钉簿", []):
        con.execute(
            "INSERT INTO 通道钉簿(道钉号,通道号,钉世代,钉态) VALUES(?,?,?,?)",
            (p["道钉号"], p["通道号"], p["钉世代"], p["钉态"]),
        )
    册 = data.get("册代")
    if 册:
        con.execute(
            "INSERT INTO 册代本(行号,通道号,册世代) VALUES(1,?,?)",
            (册["通道号"], 册["册世代"]),
        )
    for e in data.get("通道条", []):
        con.execute(
            "INSERT INTO 通道条(条号,通道号,钉世代,态,时) VALUES(?,?,?,?,?)",
            (e["条号"], e["通道号"], e["钉世代"], e.get("态", "立"), e.get("时", _now())),
        )


def 初始化通道钉(夹具: str = "chan_pin_ban") -> None:
    """建表；空库则播种（默认钉 stable 且待抬 beta）。"""
    con = connect()
    _ensure(con)
    if not con.execute("SELECT 1 FROM 册代本 WHERE 行号=1").fetchone():
        _装夹具(con, 夹具)
        con.commit()
    con.close()


def 复位通道钉(夹具: str = "chan_pin_ban") -> dict:
    """清本模块三表并按夹具重播，返回复位后的核对。"""
    con = connect()
    _ensure(con)
    con.execute("BEGIN IMMEDIATE")
    for t in ("通道钉簿", "通道条", "册代本"):
        con.execute(f"DELETE FROM {t}")
    _装夹具(con, 夹具)
    con.commit()
    con.close()
    return 通道钉核对()


def 钉通道(通道号: str, 钉态: str = "钉住", 钉世代: int | None = None) -> dict:
    """钉通道写入：与抬代同走 BEGIN IMMEDIATE，并发窗失败闭。"""
    if 钉态 not in ("钉住", "放开"):
        return {"ok": False, "错码": 道钉钉态非法, "钉态": 钉态}
    con = connect()
    _ensure(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        钉 = _钉(con, 通道号)
        if 钉世代 is None:
            if 钉:
                钉世代 = 钉["钉世代"]
            else:
                书 = _册(con)
                钉世代 = 书["册世代"] if 书 and 书["通道号"] == 通道号 else 0
        if 钉:
            道钉号 = 钉["道钉号"]
            con.execute(
                "UPDATE 通道钉簿 SET 钉态=?, 钉世代=? WHERE 通道号=?",
                (钉态, 钉世代, 通道号),
            )
        else:
            道钉号 = _次号(con, "通道钉序号", "钉")
            con.execute(
                "INSERT INTO 通道钉簿(道钉号,通道号,钉世代,钉态) VALUES(?,?,?,?)",
                (道钉号, 通道号, 钉世代, 钉态),
            )
        con.commit()
        return {"ok": True, "道钉号": 道钉号, "通道号": 通道号, "钉世代": 钉世代, "钉态": 钉态}
    except sqlite3.OperationalError as e:
        con.rollback()
        return {"ok": False, "错码": 道钉对撞, "因": str(e)}
    finally:
        con.close()


def 抬代(目标通道: str, 期望世代: int | None = None) -> dict:
    """抬一代：钉住拒、半条拒、无条却涨拒、同世代对撞拒，全失败闭。"""
    con = connect()
    _ensure(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        书 = _册(con)
        if not 书:
            con.rollback()
            return {"ok": False, "错码": 道钉世代漂, "注": "册代本未播种"}
        钉 = _钉(con, 书["通道号"])
        if 钉 and 钉["钉态"] == "钉住":
            con.rollback()
            return {
                "ok": False,
                "错码": 道钉通道钉拒,
                "道钉号": 钉["道钉号"],
                "通道号": 书["通道号"],
                "钉世代": 钉["钉世代"],
                "册世代": 书["册世代"],
            }
        if con.execute("SELECT 1 FROM 通道条 WHERE 态='半' LIMIT 1").fetchone():
            con.rollback()
            return {"ok": False, "错码": 道钉半条未收, "通道号": 书["通道号"], "册世代": 书["册世代"]}
        基准 = _基准世代(con, 书["通道号"], 钉)
        if 书["册世代"] != 基准:
            con.rollback()
            return {
                "ok": False,
                "错码": 道钉世代漂,
                "通道号": 书["通道号"],
                "钉世代": 钉["钉世代"] if 钉 else None,
                "册世代": 书["册世代"],
                "基准": 基准,
            }
        if 期望世代 is not None and 期望世代 != 书["册世代"]:
            con.rollback()
            return {"ok": False, "错码": 道钉对撞, "期望世代": 期望世代, "册世代": 书["册世代"]}
        新世代 = 书["册世代"] + 1
        cur = con.execute(
            "UPDATE 册代本 SET 通道号=?, 册世代=? WHERE 行号=1 AND 册世代=?",
            (目标通道, 新世代, 书["册世代"]),
        )
        if cur.rowcount != 1:
            con.rollback()
            return {"ok": False, "错码": 道钉对撞, "册世代": 书["册世代"]}
        时 = _now()
        条号 = _次号(con, "通道钉序号", "条")
        con.execute(
            "INSERT INTO 通道条(条号,通道号,钉世代,态,时) VALUES(?,?,?,?,?)",
            (条号, 目标通道, 新世代, "立", 时),
        )
        楔号 = _次号(con, "序号", "楔")
        con.execute(
            "INSERT INTO 回滚楔(楔号,求解号,结果,时) VALUES(?,?,?,?)",
            (楔号, "通道钉", f"抬代 {书['通道号']}@{书['册世代']}→{目标通道}@{新世代}", 时),
        )
        con.commit()
        return {"ok": True, "条号": 条号, "通道号": 目标通道, "钉世代": 新世代, "册世代": 新世代, "楔号": 楔号}
    except sqlite3.OperationalError as e:
        con.rollback()
        return {"ok": False, "错码": 道钉对撞, "因": str(e)}
    finally:
        con.close()


def 半写通道条(目标通道: str) -> dict:
    """模拟半截抬代：册世代已涨、通道条只写半截（态=半）即宕机。"""
    con = connect()
    _ensure(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        书 = _册(con)
        if not 书:
            con.rollback()
            return {"ok": False, "错码": 道钉世代漂, "注": "册代本未播种"}
        钉 = _钉(con, 书["通道号"])
        if 钉 and 钉["钉态"] == "钉住":
            con.rollback()
            return {"ok": False, "错码": 道钉通道钉拒, "道钉号": 钉["道钉号"], "通道号": 书["通道号"]}
        if con.execute("SELECT 1 FROM 通道条 WHERE 态='半' LIMIT 1").fetchone():
            con.rollback()
            return {"ok": False, "错码": 道钉半条未收, "通道号": 书["通道号"]}
        基准 = _基准世代(con, 书["通道号"], 钉)
        if 书["册世代"] != 基准:
            con.rollback()
            return {"ok": False, "错码": 道钉世代漂, "册世代": 书["册世代"], "基准": 基准}
        新世代 = 书["册世代"] + 1
        con.execute("UPDATE 册代本 SET 册世代=? WHERE 行号=1", (新世代,))
        条号 = _次号(con, "通道钉序号", "条")
        con.execute(
            "INSERT INTO 通道条(条号,通道号,钉世代,态,时) VALUES(?,?,?,?,?)",
            (条号, 目标通道, 新世代, "半", _now()),
        )
        con.commit()
        return {"ok": True, "半": True, "条号": 条号, "通道号": 目标通道, "册世代": 新世代}
    except sqlite3.OperationalError as e:
        con.rollback()
        return {"ok": False, "错码": 道钉对撞, "因": str(e)}
    finally:
        con.close()


def 拉起() -> dict:
    """宕机拉起：收掉半截通道条，册世代退回最近立证/钉世代，禁假抬代。"""
    con = connect()
    _ensure(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        半们 = rows(con, "SELECT * FROM 通道条 WHERE 态='半' ORDER BY 条号")
        书 = _册(con)
        楔号 = None
        if 半们 and 书:
            con.execute("DELETE FROM 通道条 WHERE 态='半'")
            钉 = _钉(con, 书["通道号"])
            基准 = _基准世代(con, 书["通道号"], 钉)
            if 书["册世代"] != 基准:
                con.execute("UPDATE 册代本 SET 册世代=? WHERE 行号=1", (基准,))
                书["册世代"] = 基准
            楔号 = _次号(con, "序号", "楔")
            con.execute(
                "INSERT INTO 回滚楔(楔号,求解号,结果,时) VALUES(?,?,?,?)",
                (楔号, "通道钉", f"半条回滚 收{len(半们)}条 册世代回{书['册世代']}", _now()),
            )
        con.commit()
        return {"ok": True, "收": len(半们), "册世代": 书["册世代"] if 书 else None, "楔号": 楔号}
    except sqlite3.OperationalError as e:
        con.rollback()
        return {"ok": False, "错码": 道钉对撞, "因": str(e)}
    finally:
        con.close()


def 抽通道条(通道号: str) -> dict:
    """模拟抽条：删掉该通道最近一张立条，事后核对应报世代漂。"""
    con = connect()
    _ensure(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        r = con.execute(
            "SELECT 条号 FROM 通道条 WHERE 通道号=? AND 态='立' ORDER BY 钉世代 DESC LIMIT 1",
            (通道号,),
        ).fetchone()
        if not r:
            con.rollback()
            return {"ok": False, "错码": 道钉无条可抽, "通道号": 通道号}
        con.execute("DELETE FROM 通道条 WHERE 条号=?", (r["条号"],))
        con.commit()
        return {"ok": True, "抽": r["条号"], "通道号": 通道号}
    except sqlite3.OperationalError as e:
        con.rollback()
        return {"ok": False, "错码": 道钉对撞, "因": str(e)}
    finally:
        con.close()


def 改册代(通道号: str, 册世代: int) -> dict:
    """模拟值班手改装册本：绕闸直写册世代（漏抬现场，核对须报漂）。"""
    con = connect()
    _ensure(con)
    con.execute("BEGIN IMMEDIATE")
    con.execute("UPDATE 册代本 SET 通道号=?, 册世代=? WHERE 行号=1", (通道号, 册世代))
    con.commit()
    con.close()
    return {"ok": True, "通道号": 通道号, "册世代": 册世代}


def 回翻(目标世代: int) -> dict:
    """回翻到已立证的水位；钉世代本身即基准水位，可回翻收口。点验十水位可回翻。"""
    con = connect()
    _ensure(con)
    try:
        con.execute("BEGIN IMMEDIATE")
        书 = _册(con)
        if not 书:
            con.rollback()
            return {"ok": False, "错码": 道钉世代漂, "注": "册代本未播种"}
        if con.execute("SELECT 1 FROM 通道条 WHERE 态='半' LIMIT 1").fetchone():
            con.rollback()
            return {"ok": False, "错码": 道钉半条未收}
        条 = con.execute(
            "SELECT * FROM 通道条 WHERE 钉世代=? AND 态='立' ORDER BY 条号 DESC LIMIT 1",
            (目标世代,),
        ).fetchone()
        if 条:
            目标通道 = 条["通道号"]
        else:
            钉 = con.execute("SELECT * FROM 通道钉簿 WHERE 钉世代=? LIMIT 1", (目标世代,)).fetchone()
            if not 钉:
                con.rollback()
                return {"ok": False, "错码": 道钉无条回翻, "目标世代": 目标世代}
            目标通道 = 钉["通道号"]
        con.execute(
            "UPDATE 册代本 SET 通道号=?, 册世代=? WHERE 行号=1", (目标通道, 目标世代)
        )
        con.execute("UPDATE 通道条 SET 态='翻' WHERE 态='立' AND 钉世代>?", (目标世代,))
        楔号 = _次号(con, "序号", "楔")
        con.execute(
            "INSERT INTO 回滚楔(楔号,求解号,结果,时) VALUES(?,?,?,?)",
            (楔号, "通道钉", f"回翻→{目标通道}@{目标世代}", _now()),
        )
        con.commit()
        return {"ok": True, "通道号": 目标通道, "册世代": 目标世代, "楔号": 楔号}
    except sqlite3.OperationalError as e:
        con.rollback()
        return {"ok": False, "错码": 道钉对撞, "因": str(e)}
    finally:
        con.close()


def _通道灯(con: sqlite3.Connection) -> dict:
    书 = _册(con)
    if not 书:
        return {"通道号": "—", "册世代": "—", "灯": "灭"}
    return {"通道号": 书["通道号"], "册世代": 书["册世代"], "灯": f"{书['通道号']}@{书['册世代']}"}


def 通道灯() -> dict:
    """装情笺通道灯：与装册本同源读册代本，不另立缓存。"""
    con = connect()
    _ensure(con)
    灯 = _通道灯(con)
    con.close()
    return 灯


def 通道钉核对() -> dict:
    """逐通道核：通道号、道钉号同屏，通道条有无、钉世代、册世代同列。"""
    con = connect()
    _ensure(con)
    书 = _册(con)
    钉行 = rows(con, "SELECT * FROM 通道钉簿 ORDER BY 通道号")
    条行 = rows(con, "SELECT * FROM 通道条 ORDER BY 条号")
    灯 = _通道灯(con)
    con.close()
    通道们 = sorted(
        {r["通道号"] for r in 钉行}
        | {r["通道号"] for r in 条行}
        | ({书["通道号"]} if 书 else set())
    )
    行 = []
    齐 = True
    for c in 通道们:
        钉 = next((r for r in 钉行 if r["通道号"] == c), None)
        立 = [r for r in 条行 if r["通道号"] == c and r["态"] == "立"]
        半 = [r for r in 条行 if r["通道号"] == c and r["态"] == "半"]
        在册 = bool(书) and 书["通道号"] == c
        行齐 = True
        注 = []
        if 半:
            行齐 = False
            注.append("半条未收")
        if 在册:
            基准 = max([r["钉世代"] for r in 立], default=None)
            if 基准 is None:
                基准 = 钉["钉世代"] if 钉 else 0
            if 钉 and 钉["钉态"] == "钉住" and 书["册世代"] != 钉["钉世代"]:
                行齐 = False
                注.append("钉态仍抬")
            elif 书["册世代"] != 基准:
                行齐 = False
                注.append("无条却涨")
        齐 = 齐 and 行齐
        行.append(
            {
                "通道号": c,
                "道钉号": 钉["道钉号"] if 钉 else "—",
                "钉态": 钉["钉态"] if 钉 else "—",
                "钉世代": 钉["钉世代"] if 钉 else "—",
                "册世代": 书["册世代"] if 在册 else "—",
                "在册": "在" if 在册 else "旁",
                "通道条有无": "半" if 半 else ("有" if 立 else "无"),
                "核对位": "齐" if 行齐 else "漂",
                "注": "、".join(注) if 注 else "—",
            }
        )
    return {"核对位": "通过" if 齐 else "未齐", "行": 行, "灯": 灯, "册": 书}


def 读通道条(通道号: str | None = None) -> list[dict]:
    con = connect()
    _ensure(con)
    if 通道号:
        out = rows(con, "SELECT * FROM 通道条 WHERE 通道号=? ORDER BY 条号", (通道号,))
    else:
        out = rows(con, "SELECT * FROM 通道条 ORDER BY 条号")
    con.close()
    return out


def 导出钉世代() -> dict:
    """导出钉簿与各水位立证，供点验回翻。"""
    con = connect()
    _ensure(con)
    out = {
        "钉簿": rows(con, "SELECT * FROM 通道钉簿 ORDER BY 通道号"),
        "水位": rows(con, "SELECT 条号,通道号,钉世代,态,时 FROM 通道条 ORDER BY 钉世代,条号"),
        "册": _册(con),
    }
    con.close()
    return out
