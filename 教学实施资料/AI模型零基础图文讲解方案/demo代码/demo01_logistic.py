# -*- coding: utf-8 -*-
"""逻辑回归（LogisticRegression）入门演示：泵类设备故障分类。
数据全部合成、种子固定；所有数值均为本次真实计算结果。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                                    # 数值计算库：数组、随机数
from sklearn.datasets import make_classification      # 一行造出"带标签"的模拟数据
from sklearn.linear_model import LogisticRegression   # 逻辑回归模型本体
# 评估三件套：准确率/查全率/混淆矩阵（词汇表见第1章1.3）
from sklearn.metrics import accuracy_score, recall_score, confusion_matrix
from sklearn.model_selection import train_test_split  # 划分训练集/测试集
from sklearn.preprocessing import StandardScaler      # 标准化：把特征拉到同一量纲

# ---------- 第1步 造数据：200台泵的振动/温度读数 + 是否故障的标签 ----------
X, y = make_classification(               # X=特征表(200行×2列), y=标签(0正常/1故障)
    n_samples=200, n_features=2, n_informative=2, n_redundant=0,  # 200样本；2个特征都携带信息
    # 每类一团；正常:故障=7:3；两类分得较开
    n_clusters_per_class=1, weights=[0.7, 0.3], class_sep=1.6,
    flip_y=0.04, random_state=42)         # 4%标签故意标错(模拟现场误报)；42=固定种子保证可复跑
# 把抽象的两列改成有物理含义的传感器特征
X[:, 0] = X[:, 0] * 1.2 + 3.0   # 特征1：振动RMS（mm/s）——线性放大+平移，数据结构不变
X[:, 1] = X[:, 1] * 6.0 + 55.0  # 特征2：轴承温度（℃）

# ---------- 第2步 划分训练/测试集：先留出"没见过的题"再学 ----------
X_tr, X_te, y_tr, y_te = train_test_split(  # 返回：训练特征/测试特征/训练标签/测试标签
    X, y, test_size=0.25, random_state=42, stratify=y)  # 25%当考试题；分层抽样保住7:3比例

# ---------- 第3步 标准化：μ和σ只从训练集学，防止"偷看考试题" ----------
scaler = StandardScaler().fit(X_tr)      # 从训练集算出每列的均值μ、标准差σ
# 训练/测试都用第3步同一组μ、σ去缩放（不能各自算各自的）
X_tr_s, X_te_s = scaler.transform(X_tr), scaler.transform(X_te)

# ---------- 第4步 训练与预测：fit学参数，predict出判断 ----------
model = LogisticRegression(random_state=42)  # 模型要学的东西：权重w1、w2和截距b
model.fit(X_tr_s, y_tr)                  # 训练：在训练集上找那条"故障概率分界线"
y_pred = model.predict(X_te_s)           # 预测：对测试集逐台判定（概率≥0.5判故障）

# ---------- 第5步 评估：打印的全部数字=「运行结果/demo01.txt」的真实实测 ----------
print("== 逻辑回归：泵类故障分类 ==")
print(f"样本数: {len(y)}（训练 {len(y_tr)} / 测试 {len(y_te)}）")  # 200=150+50
print(f"特征: [振动RMS mm/s, 轴承温度 ℃]")
print(f"测试集准确率 Accuracy: {accuracy_score(y_te, y_pred):.3f}")  # 判对的比例
print(f"故障查全率 Recall: {recall_score(y_te, y_pred):.3f}")  # 工业第一指标：漏检少
print(f"混淆矩阵 [行=真实 正常/故障, 列=预测 正常/故障]:")
print(confusion_matrix(y_te, y_pred))    # 四格明细：对角线=判对，非对角=误报/漏检
w = model.coef_[0] / scaler.scale_       # 标准化系数÷σ → 换算回原始量纲的系数
print(f"原始量纲系数: 振动RMS={w[0]:+.3f} log-odds/(mm/s), 温度={w[1]:+.3f} log-odds/℃")
print(f"截距 b = {model.intercept_[0]:+.3f}")  # "底分"：对应设备的平均状况
p = model.predict_proba(X_te_s[:3])[:, 1]  # 前3台泵的故障概率（0~1之间）
for i, (prob, lab) in enumerate(zip(p, y_te[:3])):  # 逐台打印概率与判定
    verdict = "故障" if prob >= 0.5 else "正常"  # 0.5这条线可按漏检代价调整
    print(f"样本{i}: P(故障)={prob:.3f} → 判定{verdict}（真实={'故障' if lab else '正常'}）")
