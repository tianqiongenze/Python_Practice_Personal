# -*- coding: utf-8 -*-
"""卷积神经网络 CNN 入门演示：焊缝图像缺陷分类（对应05课M2-3b、01课M2.1）。
torch CPU、合成图像、种子固定，全部数值为真实计算结果。
裂纹位置/长度/倾斜随机，含较强噪声——学习曲线有真实的"慢慢学会"过程。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import os                                # 路径工具（存盘用）
import tempfile                          # 系统临时目录（权重存这里，不留垃圾）
import torch                             # PyTorch 主库
import torch.nn as nn                    # 神经网络模块（层、损失函数都在这）
from torch.utils.data import DataLoader, TensorDataset  # 把数组打包成"小批数据流"

torch.manual_seed(42)                    # torch随机种子：权重初值、洗牌顺序全部固定
import numpy as np                       # 数值计算库
rng = np.random.default_rng(42)          # numpy随机数生成器，同样固定种子

def tt(arr):
    """numpy→torch 安全转换（torch 2.2 与 numpy 2.x 兼容坑的通用解法）。"""
    return torch.tensor(np.asarray(arr).tolist()).float()  # 绕行：数组→列表→张量

def make_img(label):
    """0=无缺陷灰底；1=有缺陷（随机位置的斜裂纹+噪点）。32×32灰度图。"""
    img = np.full((32, 32), 0.25, dtype=np.float32)  # 灰色底板：32行×32列，亮度0.25
    img += rng.normal(0, 0.08, (32, 32)).astype(np.float32)  # 撒噪声：每格叠加σ=0.08扰动
    if label == 1:                       # 故障图：再画一条随机斜裂纹
        c = rng.integers(8, 24)                # 裂纹起点行随机
        c2 = c + rng.integers(-3, 4)           # 末端行随机（裂纹会斜）
        cc = np.linspace(c, c2, 16).astype(int)  # 起点→终点均匀取16个行号
        cols = rng.integers(4, 12)             # 起始列随机
        img[cc, np.clip(cols + np.arange(16), 0, 31)] = 0.95  # 16个像素涂亮=裂纹（越界截断）
    return img

n = 300                                  # 共300张图
labels = np.array([0] * (n // 2) + [1] * (n // 2))  # 前150张无缺陷+后150张有缺陷
imgs = np.stack([make_img(l) for l in labels])  # 逐张生成→叠成(300,32,32)数组
idx = rng.permutation(n)                 # 随机打乱顺序（前150张全是0类，不能直接切）
imgs, labels = imgs[idx], labels[idx]    # 同一套索引同时重排图和标签
X_tr = tt(imgs[:240, None])              # 前240张训练；None=加"通道"维→(240,1,32,32)
y_tr = tt(labels[:240]).long()           # 训练标签转整数类型（CrossEntropyLoss要求long）
X_te = tt(imgs[240:, None])              # 后60张当考试题——网络没见过的图
y_te = tt(labels[240:]).long()           # 测试标签

class SmallCNN(nn.Module):               # 自定义网络：继承nn.Module是torch固定套路
    def __init__(self):                  # 构造函数：在这里"搭积木"
        super().__init__()               # 固定写法：先初始化父类
        self.features = nn.Sequential(   # 特征提取段：卷积→激活→池化 重复两轮
            nn.Conv2d(1, 4, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(4, 8, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2))
        # 卷积1：1通道→4张特征图，3×3"小手电"，padding=1保尺寸；ReLU砍负值；池化尺寸减半
        # 卷积2：4→8张特征图；两次池化后 32×32 缩到 8×8，裂纹位置信息浓缩成"纹路特征"
        self.classifier = nn.Sequential(  # 分类段：摊平后做普通全连接
            nn.Flatten(), nn.Linear(8 * 8 * 8, 16), nn.ReLU(), nn.Linear(16, 2))
        # 摊平成512维向量→16个神经元→2个输出分（无缺陷/有缺陷各打一分）

    def forward(self, x):                # 前向传播：数据怎么从输入流到输出
        return self.classifier(self.features(x))  # 先提特征，再分类

model = SmallCNN()                       # 实例化（参数随机初始化，种子已固定可复现）
opt = torch.optim.Adam(model.parameters(), lr=0.005)  # 优化器Adam：lr=0.005决定每步改多少
lossf = nn.CrossEntropyLoss()            # 损失函数：衡量"错得多离谱"的打分器
loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=32, shuffle=True)
# TensorDataset把(图,标签)配对；batch_size=32=每批32张；shuffle=每轮重新打乱

print("== 小型CNN：焊缝图像缺陷分类（300张32×32随机裂纹合成图, CPU）==")
for epoch in range(8):                   # 完整过8遍训练集（8个epoch）
    tot = cor = 0                        # 本轮累计：总张数 / 判对张数
    for xb, yb in loader:                # 一批一批喂（32张一批）
        opt.zero_grad()                  # ①清零上一步的梯度（torch不会自动清）
        out = model(xb)                  # ②前向：这批图打分
        loss = lossf(out, yb)            # ③算损失：与正确答案差多远
        loss.backward()                  # ④反向传播：算出每个参数该怎么调
        opt.step()                       # ⑤更新全部参数——①~⑤就是"训练一小步"
        cor += (out.argmax(1) == yb).sum().item()  # 取每行最大分下标当判定，累计判对数
        tot += len(yb)                   # 累计样本数
    with torch.no_grad():                # 测试不需要梯度（省内存省时间）
        acc_te = (model(X_te).argmax(1) == y_te).float().mean().item()  # 测试准确率
    # 打印学习曲线：从瞎猜0.5一路涨到1.0（真实的"慢慢学会"过程）
    print(f"epoch {epoch}: 训练acc={cor / tot:.3f} 测试acc={acc_te:.3f}")

with torch.no_grad():
    f1 = model.features[:2](X_te[:1])    # 只跑特征段前2层（卷积1+ReLU），打开黑箱看它看见了什么
print(f"第一层卷积输出: {tuple(f1.shape)} ← 1张图变4张'特征图'，每张看一种纹路")
n_params = sum(p.numel() for p in model.parameters())  # 数一遍全部可训练参数
print(f"参数量: {n_params}（若直接把1024个像素接16个神经元需16400参数，"
      f"卷积用更少参数抓局部纹路）")
print("CNN的核心思想：卷积核像小手电，在图上滑动找'裂纹这种局部花纹'，")
print("不管裂纹挪到图里哪个位置都能被抓到（平移不变性）")
# 权重写入系统临时目录（对应工程上"模型文件交付"；交付文档不携带此文件）
torch.save(model.state_dict(), os.path.join(tempfile.gettempdir(), "cnn_weights.pt"))
print("模型权重已存盘（等价于工程上的模型文件交付）")
