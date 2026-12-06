"""通道条半写演示：半截通道条 → 拉起回滚 → 禁假抬代。

用法: python3 scripts/通道条半写.py
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("数据目录", tempfile.mkdtemp(prefix="通道条半写"))

from app import seed  # noqa: E402
from app.modules.发布通道钉版 import chan_pin_gate as 闸  # noqa: E402


def 亮(标题: str) -> None:
    核 = 闸.通道钉核对()
    print(f"[{标题}] 核对位={核['核对位']} 灯={核['灯']['灯']}")
    for r in 核["行"]:
        print(
            f"  {r['通道号']} 道钉号={r['道钉号']} 钉态={r['钉态']} "
            f"钉世代={r['钉世代']} 册世代={r['册世代']} 通道条={r['通道条有无']} "
            f"{r['核对位']} {r['注']}"
        )


def main() -> int:
    seed.初始化库()
    闸.复位通道钉("chan_pin_ban")
    闸.钉通道("stable", 钉态="放开")

    h = 闸.半写通道条("beta")
    assert h["ok"] and h["半"], h
    print(f"半写落条 {h['条号']}：册世代被抬到 {h['册世代']}，通道条只有半截")
    亮("半写后")
    assert 闸.通道钉核对()["核对位"] == "未齐"

    r = 闸.抬代("beta")
    assert not r["ok"] and r["错码"] == 闸.道钉半条未收, r
    print(f"半条在窗，抬代失败闭：{r['错码']}")

    拉 = 闸.拉起()
    assert 拉["ok"] and 拉["收"] == 1 and 拉["册世代"] == 1, 拉
    print(f"拉起收半 {拉['收']} 条，册世代回 {拉['册世代']}，楔号 {拉['楔号']}")
    亮("拉起后")
    assert 闸.通道钉核对()["核对位"] == "通过"
    assert 闸.通道灯()["册世代"] == 1, "半写的假抬代必须被收回"

    t = 闸.抬代("beta")
    assert t["ok"] and t["册世代"] == 2, t
    亮("真抬代后")
    print("通道条半写演示通过：半写回滚，禁假抬代。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
