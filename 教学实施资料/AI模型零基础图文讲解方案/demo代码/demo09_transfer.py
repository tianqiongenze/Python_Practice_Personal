# -*- coding: utf-8 -*-
"""迁移学习入门演示：源域直线裂纹 → 目标域曲线裂纹（冻结 vs 从零 vs 全微调）。
对应05课M3-1 ResNet思想；目标域只给40张训练图，在200张独立测试图上评估——三种路线的真实差距。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                       # 数值计算库
import torch                             # PyTorch 主库
import torch.nn as nn                    # 神经网络模块
from torch.utils.data import DataLoader, TensorDataset  # 小批数据流

torch.manual_seed(42)                    # 固定torch种子：权重初值可复现
rng = np.random.default_rng(42)          # 固定numpy种子：造图可复现

def tt(arr):
    """numpy→torch 安全转换（torch 2.2 与 numpy 2.x 兼容坑的通用解法）。"""
    return torch.tensor(np.asarray(arr).tolist()).float()  # 数组→列表→张量绕行

def make_img(label, curve=False):
    """造32×32图：curve=False画直线裂纹(源域)；True在旁边多画一钩=曲线裂纹(目标域)。"""
    img = np.full((32, 32), 0.25, dtype=np.float32)  # 灰底
    img += rng.normal(0, 0.08, (32, 32)).astype(np.float32)  # 撒噪声
    if label == 1:                       # 有缺陷：先画主裂纹（近直线）
        c = rng.integers(8, 24)          # 起点行随机
        c2 = c + rng.integers(-3, 4)     # 末端行随机（轻微倾斜）
        cc = np.linspace(c, c2, 16).astype(int)  # 16个行号
        cols = rng.integers(4, 12)       # 起始列随机
        img[cc, np.clip(cols + np.arange(16), 0, 31)] = 0.95  # 涂亮16像素=主裂纹
        if curve:                        # 目标域特有：右侧再补一钩，裂纹形状变了
            img[np.clip(cc[:6] + 3, 0, 31),
                np.clip(cols + 5 + np.arange(6), 0, 31)] = 0.8
    return img

def batch(n, curve):
    """造n张图并打乱，返回(图张量, 标签张量)。"""
    ys = np.array([0] * (n // 2) + [1] * (n - n // 2))  # 一半无缺陷一半有缺陷
    xs = np.stack([make_img(l, curve) for l in ys])  # 逐张生成
    idx = rng.permutation(n)             # 打乱顺序（否则前半张全是0类）
    return tt(xs[idx][:, None]), tt(ys[idx]).long()  # (n,1,32,32)图 + 整数标签

X_src, y_src = batch(240, curve=False)        # 源域：旧产线直线裂纹，240张管够
X_tgt, y_tgt = batch(40, curve=True)          # 目标域：新产线曲线裂纹，仅40张（现实困境）
X_test, y_test = batch(200, curve=True)       # 目标域独立测试集200张——与训练图零重叠

class FeatNet(nn.Module):                # "特征提取器+分类头"结构（ResNet迁移的缩影）
    def __init__(self):
        super().__init__()               # 固定套路：先初始化父类
        self.features = nn.Sequential(   # 特征段：两轮"卷积-激活-池化"后摊平
            nn.Conv2d(1, 4, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(4, 8, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Flatten())
        self.head = nn.Linear(8 * 8 * 8, 2)  # 分类头：512维特征→2分类

    def forward(self, x):
        return self.head(self.features(x))   # 先提特征再分类

def test_acc(model):
    """在200张独立测试图上测准确率（三种路线共用同一张考卷）。"""
    with torch.no_grad():
        return (model(X_test).argmax(1) == y_test).float().mean().item()

def train(model, X, y, epochs=8, lr=0.005, freeze_features=False):
    """通用训练函数：freeze_features=True时冻结特征段、只训分类头。"""
    if freeze_features:                  # 冻结=特征段参数"不参加更新"
        for p in model.features.parameters():
            p.requires_grad = False      # 关梯度：反向传播时这些参数原地不动
    # 只把 requires_grad=True 的参数交给优化器（冻结的不喂）
    opt = torch.optim.Adam(filter(lambda p: p.requires_grad,
                                  model.parameters()), lr=lr)
    lossf = nn.CrossEntropyLoss()        # 分类损失
    loader = DataLoader(TensorDataset(X, y), batch_size=16, shuffle=True)  # 每批16张
    for _ in range(epochs):              # 完整过epochs遍
        for xb, yb in loader:
            opt.zero_grad()              # ①梯度清零
            lossf(model(xb), yb).backward()  # ②前向+③反向
            opt.step()                   # ④更新参数
    return test_acc(model)               # 训练完直接回测试成绩

print("== 迁移学习：直线裂纹(源域240张) → 曲线裂纹(目标域训练仅40张/测试200张) ==")

# ---------- 路线① 从零训练：40张数据硬啃 ----------
scratch = FeatNet()                      # 全新网络：啥也没学过
train(scratch, X_tgt, y_tgt)             # 只用目标域40张训练（默认8轮）
print(f"① 从零训练(40张):      目标域测试acc={test_acc(scratch):.3f}（数据太少）")

# ---------- 路线②③共用：先在源域上"预训练"出底子 ----------
base = FeatNet()                         # 又一个全新网络
train(base, X_src, y_src, epochs=4)      # 源域240张直线裂纹练4轮——先学会"什么是裂纹"
print(f"   先在源域240张上预训练完成 ← '带艺投师'的底子")

# ---------- 路线② 冻结特征段，只训分类头 ----------
frozen = FeatNet()
# 把预训练好的特征段权重整个"抄"过来
frozen.features.load_state_dict(base.features.state_dict())
# 特征段冻住，目标域40张只训分类头
acc_frozen = train(frozen, X_tgt, y_tgt, freeze_features=True)
print(f"② 冻结特征+只训分类头: 目标域测试acc={acc_frozen:.3f}（ResNet小样本教学路线）")

# ---------- 路线③ 全网微调：整网继承+小学习率 ----------
ft = FeatNet()
ft.load_state_dict(base.state_dict())    # 特征段+分类头全部继承预训练权重
# 小学习率0.001=轻拿轻放，别把底子改坏
acc_ft = train(ft, X_tgt, y_tgt, epochs=4, lr=0.001)
print(f"③ 全网微调(小学习率):  目标域测试acc={acc_ft:.3f}（课程'冻结vs微调'决策点）")
print("结论: 预训练把'什么是裂纹纹路'教会了，目标域少量数据只需教'这条产线的裂纹长啥样'")
print("决策规则: 目标域数据极少→冻结; 稍多且域差异大→小学习率全微调")
