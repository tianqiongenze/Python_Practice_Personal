# -*- coding: utf-8 -*-
"""Q-learning 强化学习入门演示（对应05课M5-1检修调度思想）。
4×3网格世界：机器人在设备车间里从起点走到"故障设备格"执行检修，
有油污滑倒区(-2)与配电柜禁区(-5)。ε-greedy探索，输出收敛过程与学到的最优路径。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import os                                # 路径工具
import tempfile                          # 系统临时目录（中间数据存这里）
import numpy as np                       # 数值计算库

rng = np.random.default_rng(42)          # 固定随机种子：探索过程可复现
H, W = 3, 4                              # 网格：3行×4列的车间地图
START, GOAL, PIT, WALL = (2, 0), (0, 3), (1, 3), (1, 1)  # 起点/故障设备/禁区/墙
ACTIONS = ["上", "下", "左", "右"]        # 机器人会走的四种动作
DELTA = {"上": (-1, 0), "下": (1, 0), "左": (0, -1), "右": (0, 1)}  # 动作→坐标变化量
Q = np.zeros((H, W, 4))                  # Q表：格子×动作的"长期回报预估"，从全0起步

def step(pos, a):
    """执行动作a：返回(新位置, 立即回报, 是否结束)——机器人眼中的"世界规则"。"""
    dr, dc = DELTA[ACTIONS[a]]           # 该动作对应的行列变化量
    nr, nc = pos[0] + dr, pos[1] + dc    # 计算新位置
    if not (0 <= nr < H and 0 <= nc < W) or (nr, nc) == WALL:
        nr, nc = pos                      # 撞墙原地不动
    if (nr, nc) == GOAL:
        return (nr, nc), +10, True        # 到达故障设备: 完成检修+10
    if (nr, nc) == PIT:
        return (nr, nc), -5, True         # 闯入配电柜禁区: 大罚-5
    return (nr, nc), -0.1, False          # 每走一步小罚: 鼓励走短路径

print("== Q-learning：车间巡检修路与调度（4×3网格, 500回合）==")
print("格子地图: S=起点 G=故障设备(奖励+10) X=禁区(-5) W=墙 其他=-0.1/步")
for r in range(H):                       # 逐行打印地图
    row = ""
    for c in range(W):                   # 逐格拼字符
        row += {"S": "S ", (0, 3): "G ", (1, 3): "X ", (1, 1): "W "
                }.get((r, c), ". ")      # 特殊格子给字母，其余画"."
    print("  " + row)

alpha, gamma, eps0 = 0.3, 0.95, 1.0      # 学习率0.3 / 折扣γ0.95(看得远) / 初始探索率100%
hist = []
ep_rewards = []                          # 每回合累计回报——收敛曲线的数据源
for ep in range(500):                    # 训练500回合（在车间里反复练习500次）
    pos = START                          # 每回合从起点出发
    total = 0.0                          # 本回合累计回报
    eps = max(0.05, eps0 * (0.99 ** ep)) # 探索率按0.99指数衰减，最低保底5%
    done = False
    while not done:                      # 一直走到回合结束（到终点或掉禁区）
        a = rng.integers(4) if rng.random() < eps else int(Q[pos].argmax())
        # ε-greedy决策：ε概率随机乱走(探索)，否则走Q表里当前最优(吃老本)
        npos, rew, done = step(pos, a)   # 执行动作，世界给反馈
        target = rew + (gamma * Q[npos].max() if not done else 0)
        # 目标=立即回报+γ×下一格最大预估——用"未来的预估"修正"现在的认知"
        Q[pos][a] += alpha * (target - Q[pos][a])  # 按学习率α把Q值朝目标挪一点
        pos = npos                       # 移动到新格子
        total += rew                     # 累计回报
    ep_rewards.append(total)             # 记录本回合总回报
    if (ep + 1) % 100 == 0:              # 每100回合汇报一次成绩
        hist.append(total)
        print(f"回合{ep + 1:>4}: 本回合累计回报={total:+.2f} (ε={eps:.2f})")

# ---------- 用学好的Q表走一遍：这就是"学到的最优路径" ----------
pos, path = START, [START]
while pos != GOAL and len(path) < 20:    # 每步只走Q表最优动作（不再探索）；20步保险丝
    a = int(Q[pos].argmax())             # 选当前格子Q值最大的动作
    pos, _, done = step(pos, a)          # 执行
    path.append(pos)                     # 记录足迹
    if done and pos != GOAL:             # 若掉进禁区提前收场
        break
print("学到的最优路径: " + " → ".join(f"({r},{c})" for r, c in path))
print("要点: 强化学习没有'标准答案标签'，靠试错+回报自己摸索——"
      "05课M5-1用它做检修任务排序，gym-industrial环境就是这套思路的工业版")
# 回报曲线与路径存临时目录（画图脚本用；交付文档不依赖它）
np.save(os.path.join(tempfile.gettempdir(), "_qlearn_data.npy"),
        {"rewards": ep_rewards, "path": path}, allow_pickle=True)
