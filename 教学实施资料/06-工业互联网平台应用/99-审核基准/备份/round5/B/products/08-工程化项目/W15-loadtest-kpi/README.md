# W15 工程化实训项目：负载自检与KPI

> 贯穿项目里程碑对应：第 15 周 ｜ 工程名：`loadtest-kpi`

## 一、工程目标
本地吞吐自测与三流 KPI 自查

## 二、目录结构
```
W15-loadtest-kpi/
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
- 单文件脚本版：`07-每周Python代码/W15_loadtest-kpi.py`
- Notebook 版：`06-Jupyter实训/W15_负载自检与KPI_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。
