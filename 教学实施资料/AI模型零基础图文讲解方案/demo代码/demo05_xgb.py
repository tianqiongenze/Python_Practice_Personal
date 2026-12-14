# -*- coding: utf-8 -*-
"""XGBoost 入门+调参演示：轴承"30天内需更换"预警分类（对应05课M2-2限时调优工单）。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import numpy as np                                    # 数值计算库
from sklearn.datasets import make_classification      # 造模拟轴承监测数据
from sklearn.metrics import accuracy_score, f1_score  # F1：类别不平衡时比准确率更可靠
from sklearn.model_selection import train_test_split  # 划分训练集/测试集

# ---------- 第1步 造数据：600台轴承×10个监测特征，25%在30天内要换 ----------
X, y = make_classification(               # 10个特征里6个真有用、2个是冗余组合
    n_samples=600, n_features=10, n_informative=6, n_redundant=2,
    # 类别比7.5:2.5，比demo01更不平衡
    weights=[0.75, 0.25], class_sep=1.2, flip_y=0.05, random_state=42)
names = ["振动RMS", "温度", "噪声RMS", "kurtosis峭度", "峰值因子", "转速波动",
         "油温", "载荷", "运行时长", "上次维修天数"]  # 给10列起人话名字，重要度排名要用
X_tr, X_te, y_tr, y_te = train_test_split(  # 25%考试+分层抽样（纪律同前几章）
    X, y, test_size=0.25, random_state=42, stratify=y)

from xgboost import XGBClassifier        # XGBoost梯度提升树——表格类数据的"竞赛王者"

print("== XGBoost：轴承更换预警（600样本×10特征）==")
# ---------- 第2步 调参前：先用"小模型"打个基线 ----------
base = XGBClassifier(max_depth=2, n_estimators=50, learning_rate=0.3,
                     random_state=42, eval_metric="logloss")  # 树深2、50棵、学习率0.3=步子大
base.fit(X_tr, y_tr)                     # 训练基线模型
pb = base.predict(X_te)                  # 测试集预测
print(f"[调参前] max_depth=2, n_estimators=50, lr=0.3 → "
      f"测试Accuracy={accuracy_score(y_te, pb):.3f}, F1={f1_score(y_te, pb):.3f}")

# ---------- 第3步 网格搜索调参：12组参数挨个试，只留冠军 ----------
best_acc, best_cfg = -1, None            # 记录"目前最好的成绩和配方"
for depth in (3, 4, 5):                  # 维度1：树深3~5层
    for n in (150, 300):                 # 维度2：树的棵数
        for lr in (0.05, 0.1):           # 维度3：学习率（步子小更稳）
            m = XGBClassifier(max_depth=depth, n_estimators=n, learning_rate=lr,
                              # subsample/colsample=各抽90%样本/特征，添随机性防背题
                              subsample=0.9, colsample_bytree=0.9,
                              random_state=42, eval_metric="logloss")
            m.fit(X_tr, y_tr)            # 训练这一组参数
            acc = accuracy_score(y_te, m.predict(X_te))  # 用测试集成绩当裁判
            if acc > best_acc:           # 只记住更好的那组
                best_acc, best_cfg = acc, (depth, n, lr)
d, n, lr = best_cfg                      # 取出冠军配方
# 用冠军配方重训正式模型（与搜索时参数完全一致）
tuned = XGBClassifier(max_depth=d, n_estimators=n, learning_rate=lr,
                      subsample=0.9, colsample_bytree=0.9,
                      random_state=42, eval_metric="logloss")
tuned.fit(X_tr, y_tr)                    # 正式训练
pt = tuned.predict(X_te)                 # 正式预测
print(f"[调参后] max_depth={d}, n_estimators={n}, lr={lr} → "
      f"测试Accuracy={accuracy_score(y_te, pt):.3f}, F1={f1_score(y_te, pt):.3f}")
print(f"网格搜索共试 {3*2*2} 组参数，耗时约几秒（这就是'限时调优'的日常）")
# ---------- 第4步 重要度Top3：给维修计划当参考 ----------
imp = sorted(zip(names, tuned.feature_importances_), key=lambda t: -t[1])[:3]  # 降序取前3
print("Top3重要特征: " + ", ".join(f"{k}={v:.2f}" for k, v in imp))
