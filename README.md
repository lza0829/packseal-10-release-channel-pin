# 装封 Packseal

依赖求解 → 下载暂存 → 解包分期 → 提交/回滚装册 → 文件账与装册对拍。

- 前端 http://127.0.0.1:7920
- 接口 http://127.0.0.1:12920

## 通道钉版闸（发布通道钉版）

通道钉簿按通道号持钉（权威只此一轴），钉住的通道上抬代失败闭，错码前缀 `道钉`
（钉态仍抬败方错码钉死为 `道钉-通道钉拒`）。抬代成功必立通道条（通道号、钉世代、
条号），无条却世代上涨即错；半截通道条拉起后禁假抬代；邻通道票禁串；同世代
双线程抬代对撞恰一成一败。装核对列通道号、通道条有无、钉世代、册世代，道钉号
与通道号同屏；装情笺通道灯与装册本同源。

- 模块：`backend/app/modules/发布通道钉版/chan_pin_gate.py`
- 夹具：`fixtures/chan_pin_ban.json`（钉 stable 待抬 beta）、`fixtures/chan_pin_leak.json`（漏抬现场）
- 测试：`cd backend && python3 -m pytest tests/ -q`
- 脚本：`python3 scripts/通道抬代对撞.py`、`python3 scripts/通道条半写.py`
