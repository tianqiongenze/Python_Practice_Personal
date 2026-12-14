# -*- coding: utf-8 -*-
"""随机森林（RandomForestClassifier）入门演示：与单棵决策树对比（与demo01同数据）。
随机森林是01课W04/W05与03课项目实战(model_v1.joblib)的主力模型。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                                    # 数值计算库
from sklearn.datasets import make_classification      # 与demo01同一份造数据函数
from sklearn.metrics import accuracy_score, recall_score  # 评估：准确率与查全率
from sklearn.model_selection import train_test_split  # 划分训练集/测试集
from sklearn.tree import DecisionTreeClassifier       # 单棵决策树（对照组）
from sklearn.ensemble import RandomForestClassifier   # 随机森林（100棵树投票）

# ---------- 第1步 造数据：与demo01/02/03完全相同（四兄弟同一张卷子） ----------
X, y = make_classification(
    n_samples=200, n_features=2, n_informative=2, n_redundant=0,
    n_clusters_per_class=1, weights=[0.7, 0.3], class_sep=1.6,
    flip_y=0.04, random_state=42)
X[:, 0] = X[:, 0] * 1.2 + 3.0   # 特征1：振动RMS（mm/s）
X[:, 1] = X[:, 1] * 6.0 + 55.0  # 特征2：轴承温度（℃）

# ---------- 第2步 划分训练/测试集（与前三章同划分） ----------
X_tr, X_te, y_tr, y_te = train_test_split(  # 25%考试+分层抽样，纪律同前
    X, y, test_size=0.25, random_state=42, stratify=y)

# ---------- 第3步 两个模型同场竞技：单棵树 vs 100棵树的森林 ----------
# 对照组：一棵深度5的单树
dt = DecisionTreeClassifier(max_depth=5, random_state=42).fit(X_tr, y_tr)
# n_estimators=100=森林里100棵树；n_jobs=1=单线程跑（教学可复现优先）
rf = RandomForestClassifier(n_estimators=100, random_state=42,
                            n_jobs=1).fit(X_tr, y_tr)

# ---------- 第4步 评估：森林靠"投票"决定结果 ----------
print("== 随机森林 vs 单棵决策树（100棵树投票）==")
print(f"单棵决策树: 训练={dt.score(X_tr, y_tr):.3f} 测试={dt.score(X_te, y_te):.3f}")
print(f"随机森林  : 训练={rf.score(X_tr, y_tr):.3f} 测试={rf.score(X_te, y_te):.3f}")
y_pred = rf.predict(X_te)                # 100棵树各自判一次，少数服从多数
print(f"随机森林 测试准确率={accuracy_score(y_te, y_pred):.3f}, "
      f"故障查全率={recall_score(y_te, y_pred):.3f}")
imp = rf.feature_importances_            # 全森林平均下来的特征重要性
print(f"特征重要性: 振动RMS={imp[0]:.2f}, 温度={imp[1]:.2f}")
print(f"森林规模: {len(rf.estimators_)}棵树, 每棵树每次分裂只随机看一部分特征")
print("对比结论: 单棵树容易'想偏'，100棵各看一部分数据再投票，成绩更稳——"
      "这就是'集体智慧'")
