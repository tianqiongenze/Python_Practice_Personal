# -*- coding: utf-8 -*-
"""决策树（DecisionTreeClassifier）入门演示：泵类设备故障分类（与demo01同数据）。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                                    # 数值计算库（本例计算都在sklearn里）
from sklearn.datasets import make_classification      # 与demo01同一份造数据函数
from sklearn.metrics import accuracy_score, recall_score  # 评估：准确率与故障查全率
from sklearn.model_selection import train_test_split  # 划分训练集/测试集
from sklearn.tree import DecisionTreeClassifier, export_text  # 决策树模型+规则文本导出

# ---------- 第1步 造数据：与demo01完全相同——同题才能公平对比模型 ----------
X, y = make_classification(               # 同参同种子42：保证与demo01逐字节同一份数据
    n_samples=200, n_features=2, n_informative=2, n_redundant=0,
    n_clusters_per_class=1, weights=[0.7, 0.3], class_sep=1.6,
    flip_y=0.04, random_state=42)
X[:, 0] = X[:, 0] * 1.2 + 3.0   # 特征1：振动RMS（mm/s）
X[:, 1] = X[:, 1] * 6.0 + 55.0  # 特征2：轴承温度（℃）

# ---------- 第2步 划分训练/测试集：与demo01同划分（考试题也一样） ----------
X_tr, X_te, y_tr, y_te = train_test_split(  # 25%考试+分层抽样，理由同demo01
    X, y, test_size=0.25, random_state=42, stratify=y)

# ---------- 第3步 训练决策树：树只关心大小顺序，不需要标准化 ----------
tree = DecisionTreeClassifier(max_depth=3, random_state=42)  # max_depth=3=最多问3个问题
tree.fit(X_tr, y_tr)                     # 训练：贪心挑"最能分开故障/正常"的提问
y_pred = tree.predict(X_te)              # 预测：新样本顺着树走一遍就出判定

# ---------- 第4步 评估+读规则：可解释性是决策树最大卖点 ----------
print("== 决策树(max_depth=3)：泵类故障分类 ==")
print(f"测试集准确率 Accuracy: {accuracy_score(y_te, y_pred):.3f}")
print(f"故障查全率 Recall: {recall_score(y_te, y_pred):.3f}")
print(f"树的深度: {tree.get_depth()}, 叶子数: {tree.get_n_leaves()}")  # 深度=问了几个问题
print("--- 学到的规则（人能直接读懂）---")
print(export_text(tree, feature_names=["振动RMS_mm/s", "轴承温度_℃"]))  # 树翻译成"如果…就…"
imp = tree.feature_importances_          # 每个特征对分类的贡献占比（合计=1）
print(f"特征重要性: 振动RMS={imp[0]:.2f}, 温度={imp[1]:.2f}")

# ---------- 第5步 对照实验：不限深度会怎样——亲眼见过拟合 ----------
deep = DecisionTreeClassifier(max_depth=None, random_state=42).fit(X_tr, y_tr)
# max_depth=None=树自由生长到每个训练样本都分对为止
print(f"对照组 不限深度: 训练={deep.score(X_tr, y_tr):.3f}, "
      f"测试={deep.score(X_te, y_te):.3f} ← 训练满分，测试却没变得更好：树越复杂不等于越准")
