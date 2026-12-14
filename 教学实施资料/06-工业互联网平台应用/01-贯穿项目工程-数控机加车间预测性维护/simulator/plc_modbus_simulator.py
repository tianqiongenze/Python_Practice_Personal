# -*- coding: utf-8 -*-
"""
启明智造·数控机加车间预测性维护 —— PLC（Modbus TCP）从站模拟器（实训版）
=======================================================================
对应课程：第 4 周「工业现场总线与网关边缘协议接入」
用途：在本机模拟一台西门子 S7-1200 风格的 PLC（Modbus TCP 从站），
      保持寄存器（4x）中维护车间公共辅控点位，供 ThingsBoard IoT 网关
      或 pymodbus 客户端轮询采集——学生无需真实 PLC 即可完成南向采集链路。

安装依赖：pip install pymodbus==3.6.9
运行：python plc_modbus_simulator.py            # 监听 0.0.0.0:5020
验证：另开终端 python plc_modbus_simulator.py --client   # 内置读表客户端

寄存器地址表（对应《物模型设计表》车间公共辅控子系统）：
  40001  X轴位置        μm     Int16
  40002  主轴负载       %      Int16
  40003  气源压力       kPa    Int16（×10 编码）
  40004  冷却液液位     %      Int16
  40005  车间温度       ℃     Int16（×10 编码）
  40006  设备运行字     bit0=运行 bit1=报警
"""
import argparse
import random
import threading
import time

try:
    from pymodbus.server import StartTcpServer
    from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
    from pymodbus.client import ModbusTcpClient
except ImportError:
    raise SystemExit("请先安装依赖：pip install pymodbus==3.6.9")

PORT = 5020
reg_lock = threading.Lock()


def background_updater(context):
    """每 2 秒按工况刷新寄存器（模拟现场 PLC 扫描周期）"""
    while True:
        with reg_lock:
            vals = context[0].getValues(3, 0, count=8)
            vals[0] = max(0, min(32767, int(random.gauss(12000, 3000))))  # X轴位置 μm，Int16可表示
            vals[1] = max(0, int(random.gauss(62, 6)))            # 主轴负载 %
            vals[2] = int(max(0, random.gauss(640, 15)))          # 气压 kPa ×10
            vals[3] = max(0, min(100, int(random.gauss(78, 4))))  # 冷却液液位 %
            vals[4] = int(max(0, random.gauss(245, 8)))           # 车间温度 ℃ ×10
            vals[5] = 0b01 if random.random() > 0.02 else 0b11    # 运行字（2% 概率报警）
            context[0].setValues(3, 0, vals)
        time.sleep(2)


def run_client():
    """内置读表客户端：演示网关轮询 PLC 的过程"""
    cli = ModbusTcpClient("127.0.0.1", port=PORT)
    cli.connect()
    names = ["X轴位置μm", "主轴负载%", "气压kPa×10", "冷却液液位%", "车间温度℃×10", "设备运行字"]
    for i in range(5):
        rr = cli.read_holding_registers(address=0, count=6, slave=1)
        print(f"第{i + 1}次轮询：", {n: v for n, v in zip(names, rr.registers)})
        time.sleep(2)
    cli.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client", action="store_true", help="以客户端模式轮询验证")
    args = ap.parse_args()
    if args.client:
        time.sleep(1)
        run_client()
        return

    store = ModbusSlaveContext(zero_mode=True,
                               hr=ModbusSequentialDataBlock(0, [0] * 100))
    context = ModbusServerContext(slaves=store, single=True)
    threading.Thread(target=background_updater, args=(context,), daemon=True).start()
    print(f"PLC 从站模拟器已启动：0.0.0.0:{PORT}（Modbus TCP，从站地址 1）")
    print("寄存器表：40001 X轴位置 | 40002 主轴负载 | 40003 气压×10 | 40004 液位 | 40005 温度×10 | 40006 运行字")
    StartTcpServer(context, address=("0.0.0.0", PORT))


if __name__ == "__main__":
    main()
