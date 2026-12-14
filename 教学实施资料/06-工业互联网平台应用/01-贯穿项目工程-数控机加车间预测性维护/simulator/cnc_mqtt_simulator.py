# -*- coding: utf-8 -*-
"""
启明智造·数控机加车间预测性维护 —— CNC 设备 MQTT 遥测模拟器（实训版）
=====================================================================
对应课程：第 3 周「MQTT 设备模拟上云联调」
用途：在机房电脑上模拟 3 台数控机床向 ThingsBoard 推送遥测数据，
      每台机床使用独立的 Access Token（在 ThingsBoard 设备详情页复制）。

安装依赖：pip install paho-mqtt
运行：
    python cnc_mqtt_simulator.py                          # 正常工况
    python cnc_mqtt_simulator.py --fault CNC-02           # 注入 CNC-02 轴承退化
    python cnc_mqtt_simulator.py --host 192.168.1.100     # 指定平台地址

ThingsBoard 接入三要素（务必先在平台建好设备并替换 Token）：
  1. Broker 主机名或IP：<平台IP>（不带 http:// 前缀），TCP端口 1883（MQTT）
  2. 用户名 = 设备 Access Token（密码留空）
  3. 遥测主题：v1/devices/me/telemetry，载荷为 JSON
"""
import argparse
import json
import time
import random
import math
from datetime import datetime

try:
    import paho.mqtt.client as mqtt
except ImportError:
    raise SystemExit("请先安装依赖：pip install paho-mqtt")

# ========== 配置区（学生按平台实际 Token 修改） ==========
THINGSBOARD_HOST = "127.0.0.1"          # ThingsBoard 服务器地址
THINGSBOARD_PORT = 1883                  # MQTT 端口
PUBLISH_INTERVAL = 5                     # 上报周期（秒），教学演示用 5s

DEVICES = {
    "CNC-01": {"token": "REPLACE_TOKEN_CNC01", "type": "VMC850立式加工中心"},
    "CNC-02": {"token": "REPLACE_TOKEN_CNC02", "type": "CK6150数控车床"},
    "CNC-03": {"token": "REPLACE_TOKEN_CNC03", "type": "VMC850立式加工中心"},
}
# =========================================================

FAULT_MACHINES = set()          # --fault 注入退化的机床
START_TS = time.time()


def read_point(device: str, t: float) -> dict:
    """按物理规律生成一个采样点（与离线数据集同源模型）"""
    now = datetime.now()
    hour = now.hour + now.minute / 60
    running = (8 <= hour < 20) or (random.random() < 0.4)   # 白班常开

    if not running:
        return {"spindle_speed": 0, "vibration": round(abs(random.gauss(0.12, 0.05)), 3),
                "bearing_temp": round(36 + 4 * math.sin(hour / 24 * 2 * math.pi), 1),
                "motor_current": 0.3, "feed_rate": 0, "status": "idle"}

    speed = 3000 + 3000 * abs(math.sin(hour / 3.8)) + random.gauss(0, 250)
    vib = 1.35 + 0.45 * speed / 8000 + random.gauss(0, 0.12)
    temp = 42 + 24 * speed / 8000 + random.gauss(0, 1.2)
    if device in FAULT_MACHINES:                     # 轴承退化：随运行时间缓变加重
        k = min((t - START_TS) / 600, 1.0)           # 10 分钟内爬满（课堂演示可观察）
        vib += 1.3 * k
        temp += 12 * k
    rated = 18.0 if device == "CNC-02" else 22.0
    return {"spindle_speed": round(speed, 1),
            "vibration": round(vib, 3),
            "bearing_temp": round(temp, 1),
            "motor_current": round(rated * (0.45 + 0.35 * speed / 8000)
                                   + random.gauss(0, 0.5), 2),
            "feed_rate": round(80 + random.gauss(0, 8), 1),
            "status": "running"}


def main():
    global FAULT_MACHINES
    ap = argparse.ArgumentParser(description="CNC 遥测模拟器")
    ap.add_argument("--host", default=THINGSBOARD_HOST)
    ap.add_argument("--fault", nargs="*", default=[], help="注入退化的机床编号，如 CNC-02")
    args = ap.parse_args()
    FAULT_MACHINES = set(args.fault)

    clients = {}
    for name, cfg in DEVICES.items():
        if cfg["token"].startswith("REPLACE_TOKEN_"):
            print(f"[WARN] {name} 仍使用占位 Token，请先在 ThingsBoard 设备详情页复制真实 Access Token")
        api_ver = getattr(mqtt, "CallbackAPIVersion", None)
        if api_ver is not None:
            cli = mqtt.Client(api_ver.VERSION2, client_id=f"sim-{name}", protocol=mqtt.MQTTv311)
        else:
            cli = mqtt.Client(client_id=f"sim-{name}", protocol=mqtt.MQTTv311)
        cli.username_pw_set(cfg["token"])            # ThingsBoard：Token 即用户名
        cli.connect(args.host, THINGSBOARD_PORT, keepalive=60)
        cli.loop_start()
        clients[name] = cli
        print(f"[OK] {name}({cfg['type']}) 已连接 ThingsBoard")

    print(f"开始上报，周期 {PUBLISH_INTERVAL}s，Ctrl+C 停止；注入退化：{FAULT_MACHINES or '无'}")
    try:
        while True:
            ts = time.time()
            for name, cli in clients.items():
                payload = read_point(name, ts)
                payload["ts"] = int(ts * 1000)       # 毫秒时间戳（可选）
                cli.publish("v1/devices/me/telemetry", json.dumps(payload), qos=0)
                flag = " ◆退化" if name in FAULT_MACHINES else ""
                print(f"{name}{flag} → {payload}")
            time.sleep(max(0, PUBLISH_INTERVAL - (time.time() - ts)))
    except KeyboardInterrupt:
        print("\n模拟器停止")
    finally:
        for cli in clients.values():
            cli.loop_stop()
            cli.disconnect()


if __name__ == "__main__":
    main()
