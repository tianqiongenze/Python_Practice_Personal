# W01 工程化实训项目：平台调研数据比对

> 贯穿项目里程碑对应：第 1 周 ｜ 工程名：`platform-survey`

## 一、工程目标
用数据方法完成平台选型调研，产出三维评分对比图

## 二、目录结构
```
W01-platform-survey/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行）
├── config.json        # 配置分离（参数改动不动代码）
└── requirements.txt   # 依赖清单
```

## 三、运行方式
```bash
pip install -r requirements.txt
python main.py            # 默认运行
python main.py --verbose  # 详细输出（如适用）
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离 config.json，修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W01_platform-survey.py`
- Notebook 版：`06-Jupyter实训/W01_平台调研数据比对_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。
