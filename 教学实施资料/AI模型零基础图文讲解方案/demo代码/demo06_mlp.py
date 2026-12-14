# -*- coding: utf-8 -*-
"""多层感知机 MLP 入门+过拟合演示：设备频谱故障分类（对应05课M2-3a过拟合三药方）。
药方是否起效以实测为准：正则α起效（测试提升），早停在本组数据上没占到便宜——两种结果都如实展示。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                                    # 数值计算库
from sklearn.datasets import make_classification      # 造模拟频谱数据
from sklearn.model_selection import train_test_split  # 划分训练集/测试集
from sklearn.neural_network import MLPClassifier      # 多层感知机（sklearn版神经网络）
from sklearn.preprocessing import StandardScaler      # 标准化：神经网络对量纲很敏感

# ---------- 第1步 造数据：180台设备×20个频谱特征（故意造成"样本少、特征多"） ----------
X, y = make_classification(               # 20特征里8个有用、4个冗余——小数据喂大网络易背题
    n_samples=180, n_features=20, n_informative=8, n_redundant=4,
    weights=[0.7, 0.3], class_sep=1.3, flip_y=0.04, random_state=42)
X_tr, X_te, y_tr, y_te = train_test_split(  # 33%当考试（60台），比前几章比例更大
    X, y, test_size=0.33, random_state=42, stratify=y)
scaler = StandardScaler().fit(X_tr)      # μσ只从训练集学——和demo01同款纪律
X_tr_s, X_te_s = scaler.transform(X_tr), scaler.transform(X_te)

# ---------- 第2步 四种配置依次上场：小网络→大网络→两副过拟合药方 ----------
print("== MLP：设备频谱故障分类（180样本×20个频谱特征, 测试集60样本）==")
configs = [                              # (展示名, 参数字典)：一组实验一条记录
    ("小网络 (32,)          ", dict(hidden_layer_sizes=(32,), max_iter=400)),
    ("大网络 (256,128)      ", dict(hidden_layer_sizes=(256, 128), max_iter=400)),
    ("大网络+正则(α=0.2)    ", dict(hidden_layer_sizes=(256, 128), alpha=0.2,
                                    max_iter=400)),
    ("大网络+早停(val=20%)  ", dict(hidden_layer_sizes=(256, 128),
                                    early_stopping=True, validation_fraction=0.2,
                                    n_iter_no_change=25, max_iter=800)),
]
# ↑ 逐条含义：①单隐层32神经元 ②两层256/128容量大
# ③α=权重惩罚压制死记硬背 ④留20%当验证集、25轮无进步就停
base_gap = base_te = None                # 记录第一组的差距和测试成绩，当评语基准
for name, kw in configs:                 # 依次训练四种配置
    m = MLPClassifier(random_state=42, **kw)  # **kw=把参数字典展开成关键字参数
    m.fit(X_tr_s, y_tr)                  # 训练
    a_tr, a_te = m.score(X_tr_s, y_tr), m.score(X_te_s, y_te)  # 训练/测试准确率
    gap = a_tr - a_te                    # 差距=背题程度
    if base_gap is None:                 # 第一组（小网络）：先记基准，不加评语
        base_gap, base_te = gap, a_te
        note = ""
    elif kw.get("alpha") or kw.get("early_stopping"):  # 两副药方：评语跟着实测走
        if a_te >= base_te + 0.02:       # 测试比基准高0.02以上才算真起效
            note = f" ← 药方起效：测试提升{a_te - base_te:+.3f}"
        elif gap < base_gap - 0.02:      # 差距明显缩小也算改善
            note = " ← 差距缩小，测试持平"
        else:                            # 两样都不占：如实承认
            note = " ← 这组数据上没占到便宜（药方不是每次都灵）"
    else:                                # 大网络裸跑：过拟合评语
        note = " ← 训练满分但测试低一截：过拟合（背题了）"
    print(f"{name}: 训练={a_tr:.3f} 测试={a_te:.3f} 差距={gap:+.3f}{note}")
print("过拟合三药方：①加大正则α ②早停(留验证集) ③加数据/换小网络")
print("提醒: 药方都要边调边看测试集——正则太强、早停太急会连好成绩一起压掉")
