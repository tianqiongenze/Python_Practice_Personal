# -*- coding: utf-8 -*-
"""K近邻（KNeighborsClassifier）入门演示：泵类设备故障分类（与demo01同数据）。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                                    # 数值计算库
from sklearn.datasets import make_classification      # 与demo01同一份造数据函数
from sklearn.metrics import accuracy_score            # 评估指标（本例改用knn.score简写）
from sklearn.model_selection import train_test_split  # 划分训练集/测试集
from sklearn.neighbors import KNeighborsClassifier    # K近邻模型本体
from sklearn.preprocessing import StandardScaler      # 标准化——KNN必须做，见第2步

# ---------- 第1步 造数据：与demo01完全相同（同题对比） ----------
X, y = make_classification(
    n_samples=200, n_features=2, n_informative=2, n_redundant=0,
    n_clusters_per_class=1, weights=[0.7, 0.3], class_sep=1.6,
    flip_y=0.04, random_state=42)
X[:, 0] = X[:, 0] * 1.2 + 3.0   # 特征1：振动RMS（mm/s）
X[:, 1] = X[:, 1] * 6.0 + 55.0  # 特征2：轴承温度（℃）

# ---------- 第2步 划分+标准化：KNN靠"算距离"，量纲不齐会出大事故 ----------
X_tr, X_te, y_tr, y_te = train_test_split(  # 与demo01同划分
    X, y, test_size=0.25, random_state=42, stratify=y)
scaler = StandardScaler().fit(X_tr)      # 不标准化的话：温度55~100℃会把振动3~8mm/s彻底淹没
# 训练/测试都用同一组μ、σ缩放（与demo01同款写法）
X_tr_s, X_te_s = scaler.transform(X_tr), scaler.transform(X_te)

# ---------- 第3步 k取不同值对比：k=找几个邻居投票，KNN唯一超参数 ----------
print("== K近邻：泵类故障分类（k取不同值对比）==")
for k in (1, 3, 5, 11):                  # 从"只问1个邻居"到"11个邻居开会表决"
    knn = KNeighborsClassifier(n_neighbors=k)  # k太小→跟着个别噪声样本走；k太大→边界变糊
    knn.fit(X_tr_s, y_tr)                # KNN的"训练"只是把样本存起来（惰性学习）
    # 分别算训练/测试准确率——两者差距就是"背题程度"
    acc_tr, acc_te = knn.score(X_tr_s, y_tr), knn.score(X_te_s, y_te)
    gap = acc_tr - acc_te                # 差距越大=过拟合越严重
    # 差距超过0.05才亮黄牌（k=1时训练必满分，差0.1属正常现象）
    tag = " ← k太小，背题严重" if (k <= 1 and gap > 0.05) else ""
    print(f"k={k:>2}: 训练={acc_tr:.3f} 测试={acc_te:.3f} 差距={gap:+.3f}{tag}")

# ---------- 第4步 用k=5给一台新泵做判定（KNN的日常用法） ----------
knn = KNeighborsClassifier(n_neighbors=5).fit(X_tr_s, y_tr)  # 固定k=5再训一次
new_sample = scaler.transform([[6.2, 78.0]])  # 新泵读数：振动6.2mm/s、温度78℃——先标准化
prob = knn.predict_proba(new_sample)[0]  # 5个近邻里"正常/故障"的投票比例
print(f"新样本 [振动=6.2mm/s, 温度=78℃]: "
      f"P(正常)={prob[0]:.2f}, P(故障)={prob[1]:.2f} → "
      f"判定{'故障' if prob[1] >= 0.5 else '正常'}")
print("提醒: KNN预测要现场翻找训练样本（惰性学习），数据量大时推理慢——"
      "这是它与逻辑回归/决策树最大的不同")
