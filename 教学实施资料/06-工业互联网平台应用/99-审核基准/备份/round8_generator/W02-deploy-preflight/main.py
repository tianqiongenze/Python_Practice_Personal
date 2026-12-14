# -*- coding: utf-8 -*-
# W02 平台部署预检 —— 工程入口（与 07-每周Python代码 单文件版逻辑同源）
# 关键参数已抽离至 config.json 并由本文件 json.load 加载（工程化要求：参数与代码分离）

# ---- 配置加载（工程化：关键参数抽离 config.json 并由 main.py 加载，第五轮 B1）----
import json
import os
import socket
import yaml

with open(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json"),
    encoding="utf-8",
) as _cfg_f:
    CFG = json.load(_cfg_f)
PARAMS = CFG["params"]

# -*- coding: utf-8 -*-
"""实训2：平台部署预检 —— compose 校验 + 磁盘/端口自检"""
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(
    os.path.join(HERE, "..", "..", "01-贯穿项目工程-数控机加车间预测性维护")
)

# %% [markdown]
# ## 任务背景
# 部署失败的 80% 原因是"环境没预检"。本实训在执行 docker compose up 之前，
# 先完成三项预检：compose 文件合法性、磁盘容量、端口占用。
# 验收标准：三项检查全部输出 PASS（或给出明确整改建议）。

# %%
compose_path = os.path.join(ROOT, "docker-compose.yml")
print("=== ① docker-compose.yml 静态校验 ===")
results = []
try:
    with open(compose_path, encoding="utf-8") as f:
        # @ANS 用 yaml.safe_load 解析 compose 配置
        cfg = yaml.safe_load(f)
    # @END
    svcs = cfg.get("services", {})
    must = set(PARAMS["services"])
    ok1 = must <= set(svcs)
    print(
        f"服务定义：{sorted(svcs)} -> {'PASS' if ok1 else 'FAIL（缺少 ' + str(must - set(svcs)) + '）'}"
    )
    results.append(("compose 服务定义", ok1))
    tb_ports = {
        str(p).rsplit(":", 2)[-2] if ":" in str(p) else str(p)
        for p in svcs.get("thingsboard", {}).get("ports", [])
    }
    ok2 = {"8080", "1883"} <= tb_ports
    print(
        f"ThingsBoard 端口映射（8080/1883）：{sorted(tb_ports)} -> {'PASS' if ok2 else 'FAIL'}"
    )
    results.append(("端口映射", ok2))
    vols = svcs.get("thingsboard", {}).get("volumes", [])
    ok3 = any("thingsboard-data" in str(v) for v in vols)
    print(f"数据卷持久化：{'PASS' if ok3 else 'FAIL（容器可毁数据不丢是底线）'}")
    results.append(("数据卷", ok3))
except Exception as e:
    print("compose 解析失败：", e)
    results.append(("compose 解析", False))

# %%
print("\n=== ② 磁盘容量预检（要求 ≥ 20GB 空闲） ===")
# @ANS 用 shutil.disk_usage 统计根分区空闲容量
free_gb = __import__("shutil").disk_usage("/").free / 1024**3
# @END
disk_verdict = (
    "PASS" if free_gb >= PARAMS["min_free_gb"] else "FAIL（请清理磁盘或改用降配方案）"
)
print(f"根分区空闲：{free_gb:.1f} GB -> {disk_verdict}")
results.append(("磁盘容量", free_gb >= PARAMS["min_free_gb"]))

# %%
print("\n=== ③ 端口占用预检（8080/1883/6041 应可用） ===")
for port in PARAMS["ports"]:
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        verdict = "PASS（可绑定）"
        ok = True
    except OSError:
        verdict = "WARN（已被占用：若为本方案容器则正常，否则需改映射）"
        ok = None
    finally:
        s.close()
    print(f"port {port}: {verdict}")
    results.append((f"端口 {port}", ok is not False))

# %%
print("\n=== 预检汇总 ===")
hard = [name for name, ok in results if ok is False]
print("硬性 FAIL 项：", hard or "无 —— 可以执行 docker compose up -d")
