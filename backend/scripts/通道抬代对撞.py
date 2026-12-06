"""通道抬代对撞：真双线程同世代抬代必须失败闭（恰一成一败）；
钉通道写入与抬代并发窗同样失败闭，钉先则抬红，抬先则钉旁观，皆不得漂。

用法: python3 scripts/通道抬代对撞.py
"""
from __future__ import annotations

import os
import sys
import tempfile
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("数据目录", tempfile.mkdtemp(prefix="通道抬代对撞"))

from app import seed  # noqa: E402
from app.modules.发布通道钉版 import chan_pin_gate as 闸  # noqa: E402


def 双线(左, 右) -> list:
    栏 = threading.Barrier(3)
    果 = [None, None]

    def 跑(i, fn):
        栏.wait()
        果[i] = fn()

    ts = [threading.Thread(target=跑, args=(i, fn), daemon=True) for i, fn in enumerate((左, 右))]
    for t in ts:
        t.start()
    栏.wait()
    for t in ts:
        t.join()
    return 果


def main() -> int:
    seed.初始化库()

    # 一、真双线程抬代对撞：同期望世代，恰一成一败
    闸.复位通道钉("chan_pin_ban")
    闸.钉通道("stable", 钉态="放开")
    果 = 双线(lambda: 闸.抬代("beta", 期望世代=1), lambda: 闸.抬代("beta", 期望世代=1))
    成 = [r for r in 果 if r and r.get("ok")]
    败 = [r for r in 果 if r and not r.get("ok")]
    print(f"两路抬代对撞：成{len(成)} 败{len(败)} 败方错码={败[0]['错码'] if 败 else '—'}")
    assert len(成) == 1 and len(败) == 1, f"对撞未失败闭: {果}"
    assert 败[0]["错码"] == 闸.道钉对撞, 败
    核 = 闸.通道钉核对()
    assert 核["核对位"] == "通过" and 核["灯"]["册世代"] == 2, 核
    立 = [w for w in 闸.导出钉世代()["水位"] if w["态"] == "立"]
    assert len(立) == 1 and 立[0]["钉世代"] == 2, 立
    print(f"对撞后灯={核['灯']['灯']} 立条={立[0]['条号']}：世代只涨一代，失败闭成立")

    # 二、钉通道写入与抬代并发窗：钉先则抬红，抬先则钉旁观，皆不得漂
    闸.复位通道钉("chan_pin_ban")
    闸.钉通道("stable", 钉态="放开")
    钉果, 抬果 = 双线(lambda: 闸.钉通道("stable", 钉态="钉住"), lambda: 闸.抬代("beta"))
    assert 钉果["ok"], 钉果
    核2 = 闸.通道钉核对()
    if 抬果["ok"]:
        print(f"抬先落（{抬果['条号']}），钉后到旁观：灯={核2['灯']['灯']}")
    else:
        assert 抬果["错码"] == 闸.道钉通道钉拒, 抬果
        print(f"钉先落，抬代失败闭：{抬果['错码']} 灯={核2['灯']['灯']}")
    assert 核2["核对位"] == "通过", 核2
    print("钉通道写入与抬代并发窗失败闭成立")

    print("通道抬代对撞演示通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
