# -*- coding: utf-8 -*-
"""YOLOv8n ONNX 离线推理实测（对应05课M3-2、01课M3.2）。
课程权重为COCO 80类预训练——对合成工业缺陷没有对应类别，本脚本按课程口径
"能跑就报真数字，不达标就如实标注"，把实测证据打印出来，绝不假装能检出缺陷。
本版逐行注释：每行代码旁边或上方的 # 注释解释"这行在做什么、为什么要它"。
"""
import os                                # 路径工具（定位课程资产）
import time                              # 计时器（测推理耗时）
import numpy as np                       # 数值计算库
from PIL import Image                    # 读图
import onnxruntime as ort                # ONNX推理引擎：CPU上跑导出好的模型

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# ↑ 从脚本位置向上三级=仓库根：课程资产按相对路径定位，文件夹整体挪动也能跑
ONNX = os.path.join(REPO, "05-AI应用基础48课时版", "data", "weights", "yolov8n.onnx")
IMG = os.path.join(REPO, "01-AI应用基础", "yolo_img_000.png")

sess = ort.InferenceSession(ONNX, providers=["CPUExecutionProvider"])  # 加载模型会话（CPU）
iname = sess.get_inputs()[0].name        # 输入张量名（喂数据的"入口编号"）
ishape = sess.get_inputs()[0].shape      # 输入尺寸：[1,3,640,640]=1张3通道640×640图
oname = sess.get_outputs()[0].name       # 输出张量名
oshape = sess.get_outputs()[0].shape     # 输出尺寸：[1,84,8400]

print("== YOLOv8n ONNX 离线推理实测 ==")
print(f"模型文件: yolov8n.onnx ({len(open(ONNX,'rb').read())//1024//1024} MB)")
print(f"输入张量: {iname} {ishape}  ← 固定640×640, 3通道")
print(f"输出张量: {oname} {oshape}  ← 84=4框坐标+80类分数, 8400=候选框数")

img = Image.open(IMG).convert("L")       # 读图并转灰度（教学环境简化处理）
print(f"测试图像: yolo_img_000.png 原始尺寸 {img.size}")
big = img.resize((640, 640))             # 任意尺寸先缩放到模型规定的640×640
x = np.stack([np.asarray(big, dtype=np.float32) / 255.0] * 3)[None]
# ↑ 灰度复制3份充当三通道，像素÷255归一化到0~1，再加批次维→(1,3,640,640)

t0 = time.perf_counter()                 # 开始计时
out = sess.run(None, {iname: x})[0]      # 真推理：完整跑一次前向
dt_ms = (time.perf_counter() - t0) * 1000  # 耗时（毫秒）
print(f"CPU推理耗时: {dt_ms:.0f} ms/帧 ≈ {1000 / dt_ms:.1f} FPS")  # 部署必看指标

scores = out[0, 4:, :]                    # (80, 8400)
max_conf = float(scores.max())           # 全场最高置信度——有没有"看准"的东西
over25 = int((scores.max(axis=0) >= 0.25).sum())  # 过0.25及格线的候选框数
ci, ai = np.unravel_index(int(scores.argmax()), scores.shape)  # 最高分在(类别i,锚框i)
best_cls = int(ci)                       # 最高分对应的类别编号
# COCO80类类别表（预训练权重的"认识清单"）——类别对不上是YOLO落地第一坑
COCO = ["person", "bicycle", "car", "motorcycle", "airplane", "bus", "train",
        "truck", "boat", "traffic light", "fire hydrant", "stop sign",
        "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep",
        "cow", "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella",
        "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard",
        "sports ball", "kite", "baseball bat", "baseball glove", "skateboard",
        "surfboard", "tennis racket", "bottle", "wine glass", "cup", "fork",
        "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
        "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair",
        "couch", "potted plant", "bed", "dining table", "toilet", "tv",
        "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave",
        "oven", "toaster", "sink", "refrigerator", "book", "clock", "vase",
        "scissors", "teddy bear", "hair drier", "toothbrush"]
print(f"实测: 最大置信度={max_conf:.4f}, 置信度≥0.25的框数={over25}, "
      f"最高分类别索引={best_cls}（{COCO[best_cls] if best_cls < 80 else '?'}）")
print("诚实结论: 该权重只会认COCO80类日常物体，对合成工业缺陷没有对应类别——")
print("  课程口径: ONNX通道照跑、真实数字照报；缺陷档位指标由传统CV基线承担，两通道分开标注")
