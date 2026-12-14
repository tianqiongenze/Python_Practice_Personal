# -*- coding: utf-8 -*-
"""模型工程化落地演示（对应03课p66_ml_service：训练→joblib持久化→加载→预测→服务化）。
在 pp03 环境运行；加载课程真实交付物 model_v1.joblib。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import joblib                            # 模型序列化库：sklearn模型的"打包快递"
import os                                # 路径工具
import tempfile                          # 系统临时目录（复存测试文件写这里）
import numpy as np                       # 数值计算库

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# ↑ 从脚本位置向上三级=仓库根（课程资产相对定位）
D03 = os.path.join(REPO, "03-Python程序设计-项目实战")  # 03课项目目录
MODEL = os.path.join(D03, "model_v1.joblib")  # 课程训练并交付的随机森林模型文件
FEATS = os.path.join(D03, "features.npy")     # 特征数据
LABELS = os.path.join(D03, "labels.npy")      # 标签数据

model = joblib.load(MODEL)               # 从磁盘加载模型——不重新训练就能直接用
X = np.load(FEATS)                       # 读特征
y = np.load(LABELS)                      # 读标签
print("== 工程化落地：训练→保存→加载→预测（03课模型交付口径）==")
print(f"模型类型: {type(model).__name__}")  # 应显示RandomForestClassifier
print(f"数据形状: 特征{X.shape}, 标签{y.shape}")

acc = model.score(X, y)                  # 加载后的模型直接复测——验证"存的就是它"
print(f"加载后训练集复测准确率: {acc:.3f} ← 证明存盘的模型与训练时行为一致")

sample = X[:5]                           # 取前5个样本当"新数据"
pred = model.predict(sample)             # 批量预测类别
prob = model.predict_proba(sample).max(axis=1)  # 预测类别的置信度
for i, (p, pr, real) in enumerate(zip(pred, prob, y[:5])):
    print(f"样本{i}: 预测类别={p} 置信度={pr:.2f} 真实={real} "
          f"{'√' if p == real else '×'}")  # 逐个对照预测与真实

# 再存一份到临时目录，验证"存→取"闭环
backup_path = os.path.join(tempfile.gettempdir(), "model_backup_v1.joblib")
joblib.dump(model, backup_path)          # 存盘
back = joblib.load(backup_path)          # 立刻重新加载
print(f"存盘→重新加载 一致性: {back.score(X, y):.3f}")  # 两份模型成绩必须一样
print("要点: 训练代码跑完就没了，'模型文件'才是可交付物——")
print("  joblib存盘 → 服务器加载 → API服务(03课用Litestar) → 边缘设备(ONNX) ")
print("  这条'模型物流线'就是从课堂到产线的关键一跳")
