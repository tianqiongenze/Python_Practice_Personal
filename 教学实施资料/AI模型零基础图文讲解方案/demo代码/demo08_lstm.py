# -*- coding: utf-8 -*-
"""循环神经网络 LSTM 入门演示：设备振动趋势预测（对应05课M2-3b LSTM路线）。
合成序列=缓升趋势+周期波动+噪声。关键工程步骤：先做标准化（z-score）再训练，
否则趋势被噪声淹没、模型学成"恒等于均值"。滚动外推演示误差累积。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import os                                # 路径工具
import tempfile                          # 系统临时目录（中间数据存这里）
import numpy as np                       # 数值计算库
import torch                             # PyTorch 主库
import torch.nn as nn                    # 神经网络模块

torch.manual_seed(42)                    # torch种子固定：LSTM权重初值可复现
rng = np.random.default_rng(42)          # numpy种子固定：噪声序列可复现

def tt(arr):
    """numpy→torch 安全转换（torch 2.2 与 numpy 2.x 兼容坑的通用解法）。"""
    return torch.tensor(np.asarray(arr).tolist()).float()  # 数组→列表→张量绕行

# ---------- 第1步 造序列：缓升趋势+24点周期+噪声（模拟振动监测曲线） ----------
t = np.arange(240, dtype=np.float64)     # 240个时间点（可理解为10天×每天24小时）
series = 0.04 * t + 2.0 * np.sin(2 * np.pi * t / 24) + rng.normal(0, 0.3, 240)
# ↑ 三件套：0.04*t=每天缓升的磨损趋势；sin项=24点一个周期的波动；末项=σ0.3的噪声

# ---------- 第2步 标准化：LSTM的"先修课"，不做就学成"恒等于均值" ----------
mu, sigma = series[:-10].mean(), series[:-10].std()  # μσ只从训练段算——不偷看未来10点
z = ((series - mu) / sigma).astype(np.float32)     # 标准化：均值0方差1

def windows(seq, w=12):
    """滑窗切片：过去12个点(x) → 第13个点(y)。"""
    xs, ys = [], []
    for i in range(len(seq) - w):        # 窗口每次右滑1格，切出一组样本
        xs.append(seq[i:i + w])          # 输入x：第i~i+11共12个点
        ys.append(seq[i + w])            # 答案y：紧跟着的第13个点
    return tt(np.stack(xs)[:, :, None]), tt(np.stack(ys)[:, None])  # 堆成张量并补"特征"维

x_all, y_all = windows(z)                # 全序列切出228组"历史→下一时刻"样本
x_tr, y_tr = x_all[:-10], y_all[:-10]    # 前218组训练
x_te, y_te = x_all[-10:], y_all[-10:]    # 最后10组考试——时间序列必须按时间切，不能随机切！

class TrendLSTM(nn.Module):              # LSTM网络：读12步历史，报下一时刻
    def __init__(self):
        super().__init__()               # 固定套路：先初始化父类
        self.lstm = nn.LSTM(input_size=1, hidden_size=32, batch_first=True)
        # 每步输入1个数(振动值)；hidden_size=32=记忆向量长度；batch_first=批次维在最前
        self.head = nn.Linear(32, 1)     # 全连接头：32维记忆压成1个预测值

    def forward(self, x):
        out, _ = self.lstm(x)            # out=每个时间步的隐状态（"_"是被丢弃的胞状态）
        return self.head(out[:, -1])     # 只取最后一步的隐状态→预测（12步历史都"记"在里面）

model = TrendLSTM()                      # 实例化
opt = torch.optim.Adam(model.parameters(), lr=0.01)  # Adam优化器，学习率0.01
lossf = nn.MSELoss()                     # 均方误差：回归任务的常用损失

print("== LSTM：振动趋势预测（240个时间点, 窗口12→预测下一个点, 已标准化）==")
for epoch in range(300):                 # 训练300轮（数据小，全批量一起喂）
    opt.zero_grad()                      # ①梯度清零
    loss = lossf(model(x_tr), y_tr)      # ②前向：218组训练样本一起算损失
    loss.backward()                      # ③反向传播
    opt.step()                           # ④更新参数
    if epoch in (0, 49, 99, 199, 299):   # 只在第1/50/100/200/300轮打印（防刷屏）
        with torch.no_grad():
            tr = lossf(model(x_tr), y_tr).item()  # 当前训练损失
        print(f"epoch {epoch + 1:>3}: 训练MSE(z空间)={tr:.4f}")  # 0.87→0.01，肉眼可见地学会

# ---------- 第3步 单步预测：换算回物理量纲再报误差 ----------
with torch.no_grad():
    pred_z = np.array([float(v) for v in model(x_te).squeeze(-1)])  # 10个测试点预测(z空间)
truth_z = np.array([float(v) for v in y_te.squeeze(-1)])  # 10个真实答案(z空间)
pred = pred_z * sigma + mu                 # 反标准化回mm/s量纲
truth = truth_z * sigma + mu               # 真实值同样换回来
mae = np.abs(pred - truth).mean()          # 平均绝对误差：平均偏了多少mm/s，最好懂
print(f"单步预测 测试MAE={mae:.3f} mm/s（本段序列噪声σ=0.3mm/s）")

# ---------- 第4步 滚动外推5步：亲眼见"误差滚雪球" ----------
window = list(z[-12:])                   # 从序列末尾取12个真实点当起点
roll = []                                # 收集外推结果
with torch.no_grad():
    for _ in range(5):                   # 连续外推5步
        cur = tt(window[-12:])[None, :, None]  # 最近12个点→(1,12,1)张量
        nxt = float(model(cur).item())   # 预测下一个点(z空间)
        roll.append(nxt * sigma + mu)    # 反标准化后记录
        window.append(nxt)               # 把预测值当历史喂回去——误差从这里滚雪球
truth_roll = [0.04 * (240 + i) + 2.0 * np.sin(2 * np.pi * (240 + i) / 24)
              for i in range(1, 6)]      # 未来5步理论真实值（公式直接算）
print("滚动外推5步（预测值 vs 真实趋势值）:")
for i, (p, tr) in enumerate(zip(roll, truth_roll), 1):
    print(f"  t+{i}: 预测={p:.2f}  真实={tr:.2f}  偏差={abs(p - tr):.2f}")
print("要点: LSTM靠'记忆门'记住'振动在缓升+每天有周期'这类长期规律，适合趋势预警")
print("两个工程关键: ①先标准化再训练 ②外推误差逐步累积——工程上只信前1-3步")
# 中间数据存临时目录（画图脚本用；交付文档不依赖它）
np.save(os.path.join(tempfile.gettempdir(), "_lstm_data.npy"),
        {"series": series, "pred": pred, "truth": truth,
         "roll": roll, "truth_roll": truth_roll}, allow_pickle=True)
