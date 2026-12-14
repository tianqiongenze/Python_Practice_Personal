"""贯穿项目工程端到端契约测试（离线可复现门禁）。"""

from __future__ import annotations

import ast
import importlib.util
from pathlib import Path
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_docker_compose_services_volumes_and_healthchecks():
    data = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    services = data.get("services", {})
    assert {"tdengine", "thingsboard"} <= set(services.keys())
    for svc in ("tdengine", "thingsboard"):
        assert services[svc].get("volumes"), f"{svc} 缺少持久化卷挂载"
        assert services[svc].get("healthcheck"), f"{svc} 缺少健康检查"
    assert (ROOT / ".env.example").is_file()


def test_tdengine_init_sql_schema_contracts():
    sql = (ROOT / "sql/tdengine_init.sql").read_text(encoding="utf-8")
    for token in (
        "CREATE DATABASE IF NOT EXISTS workshop",
        "CREATE STABLE IF NOT EXISTS cnc_telemetry",
        "CREATE STABLE IF NOT EXISTS workshop_aux",
        "cnc_01 USING cnc_telemetry",
        "cnc_02 USING cnc_telemetry",
        "cnc_03 USING cnc_telemetry",
        "spindle_speed",
        "vibration",
        "bearing_temp",
    ):
        assert token in sql, f"TDengine SQL 缺少关键定义: {token}"


def test_simulators_syntax_and_contracts():
    for rel in ("simulator/cnc_mqtt_simulator.py", "simulator/plc_modbus_simulator.py"):
        src = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=rel)
        assert tree.body, f"{rel} AST 为空"
    plc_src = (ROOT / "simulator/plc_modbus_simulator.py").read_text(encoding="utf-8")
    assert "40001" in plc_src and "Int16" in plc_src
    mqtt_src = (ROOT / "simulator/cnc_mqtt_simulator.py").read_text(encoding="utf-8")
    assert "v1/devices/me/telemetry" in mqtt_src


def test_analysis_baseline_outputs_reproducible():
    out = ROOT / "analysis/output"
    raw = pd.read_csv(out / "telemetry_7days.csv")
    assert len(raw) == 30240
    assert set(raw["device"].unique()) == {"CNC-01", "CNC-02", "CNC-03"}

    cleaned = pd.read_csv(out / "cleaned_5min.csv")
    assert len(cleaned) == 2016

    health = pd.read_csv(out / "health_1h.csv")
    assert not health.empty

    anomalies = pd.read_csv(out / "anomalies.csv")
    assert len(anomalies) == 1099
    assert int(anomalies["is_anomaly"].sum()) == 33
