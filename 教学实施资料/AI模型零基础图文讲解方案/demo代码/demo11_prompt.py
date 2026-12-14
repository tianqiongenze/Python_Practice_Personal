# -*- coding: utf-8 -*-
"""Prompt工程与本地模拟LLM实测（对应05课M4-1、01课M4.1）。
启动课程自带 mock_llm_server.py（Litestar+Granian, OpenAI兼容接口），实测五件事：
① 零重合差Prompt → 知识库不命中，如实承认"没有依据"（grounded=False）
② 弱相关差Prompt → 只沾一点边也被塞进不相关引用（伪grounding风险，有引用≠答对）
③ 好Prompt（领域关键词+明确任务）→ 知识库命中并引用（grounded=True）
④ RAG通道（检索结果放进system的CONTEXT:前缀）→ 逐条引用生成
⑤ HALLUCINATE=1 幻觉模式 → 同一零重合问题得到"建议直接更换整套设备"——
   展示大模型输出会"飘"，说明生产环境必须加幻觉治理闸。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import os                                # 环境变量、路径
import subprocess                        # 启动子进程（跑本地LLM模拟服务）
import sys                               # 拿当前python解释器路径
import time                              # 轮询等待用
import requests                          # HTTP客户端：与服务对话

PORT = 8765                              # 本地服务端口（高位端口不易撞车）
BASE = f"http://127.0.0.1:{PORT}"        # 服务地址：本机回环，不出网
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# ↑ 从脚本位置向上三级=仓库根（课程资产相对定位）
SERVER = os.path.join(REPO, "05-AI应用基础48课时版", "工具", "mock_llm_server.py")

def start_server(hallucinate=False):
    """启动模拟LLM服务并等就绪；hallucinate=True时打开幻觉开关做对照实验。"""
    env = dict(os.environ)               # 复制当前环境变量
    if hallucinate:
        env["HALLUCINATE"] = "1"         # 幻觉模式：让服务故意"一本正经胡说"
    proc = subprocess.Popen([sys.executable, SERVER, str(PORT)], env=env,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    # 用当前python解释器启动服务进程，输出丢弃（避免刷屏）
    for _ in range(60):                  # 最多等30秒
        try:
            requests.get(BASE + "/health", timeout=1)  # 探活：健康检查接口
            return proc                  # 通了→返回进程句柄
        except Exception:
            time.sleep(0.5)              # 没就绪，半秒后再试
    proc.terminate()
    sys.exit("服务启动失败")              # 30秒起不来就报错退出

def chat(prompt, system="你是设备运维中心的值班助手。"):
    """按OpenAI兼容格式发一条对话，返回(回答文本, 是否有依据grounded)。"""
    r = requests.post(BASE + "/v1/chat/completions", json={
        "model": "mock-llm",
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": prompt}]}, timeout=10)
    # system=给AI的"岗位说明书"，user=用户提问——这就是Prompt的两段结构
    r.raise_for_status()                 # HTTP出错直接抛异常
    d = r.json()
    return d["choices"][0]["message"]["content"], d.get("grounded")
    # content=回答正文；grounded=服务标记的"有没有知识库依据"

Q_ZERO = "给我讲一个关于大海的笑话。"     # ①差Prompt：与设备知识库零重合
Q_VAGUE = "设备坏了，帮我处理一下。"      # ②差Prompt：弱相关——"设备"沾边但信息为零
Q_GOOD = ("泵类设备振动速度有效值6.8mm/s，轴承温度88℃，是否必须停机检查？"
          "请给出处置建议。")             # ③好Prompt：领域关键词+具体数值+明确任务

print("== Prompt质量实测（本地模拟LLM, 无外网无付费API）==")
proc = start_server()                    # 先起一个"诚实模式"的服务

print("\n--- ① 零重合差Prompt（与知识库完全不沾边）---")
ans, g = chat(Q_ZERO)                    # 发问题、收回答
print(f"grounded={g}")                   # False=服务承认没有依据
print(ans[:120])                         # 只打印前120字防刷屏

print("\n--- ② 弱相关差Prompt（只沾一点'设备'的边）---")
ans, g = chat(Q_VAGUE)
print(f"grounded={g}")
print(ans[:200])
print("⚠ 有引用≠答对：塞进来的是'模型劣化排查'这种答非所问的条目（伪grounding）")

print("\n--- ③ 好Prompt（'振动速度有效值''轴承温度'关键词+明确任务）---")
ans, g = chat(Q_GOOD)                    # 关键词与知识库条目重合→命中
print(f"grounded={g}")
print(ans[:200])

print("\n--- ④ RAG通道（检索结果放进system的CONTEXT:）---")
ctx = ("泵类设备振动速度有效值超过4.5mm/s应列入重点关注，超过7.1mm/s必须停机检查。\n"
       "轴承温度报警阈值设定为75℃，达到85℃应立即停机并检查润滑与冷却回路。")
# 先在"外部"查好资料，再作为system前缀塞给模型——RAG的核心动作
ans, g = chat(Q_ZERO, system="CONTEXT:" + ctx)  # 还是那个大海问题，但这次给了依据
print(f"grounded={g}")
print(ans[:220])
proc.terminate()                         # 关掉诚实模式服务
time.sleep(1)                            # 等端口释放

print("\n--- ⑤ HALLUCINATE=1 幻觉模式：同一零重合问题会得到什么？---")
proc = start_server(hallucinate=True)    # 重启一个"会胡说"的服务
ans, g = chat(Q_ZERO)                    # 同一个问题
print(f"grounded={g}")
print(ans)
print("\n教学结论: LLM可能如实承认不知道，也可能一本正经地胡说——")
print("生产环境必须有'幻觉治理三闸'：检索留痕带引用→规则校验→不达标转人工。")
proc.terminate()                         # 收尾关服务
print("服务已停止")
