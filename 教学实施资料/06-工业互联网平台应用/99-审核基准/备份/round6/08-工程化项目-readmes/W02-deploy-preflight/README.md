# W02 工程化实训项目：平台部署预检

> 贯穿项目里程碑对应：第 2 周 ｜ 工程名：`deploy-preflight`

## 一、工程目标
docker-compose 静态校验 + 磁盘/端口预检，输出部署前报告

## 二、目录结构
```
W02-deploy-preflight/
├── README.md          # 本文件（工程说明与验收）
├── main.py            # 工程入口（python main.py 直接运行；json.load 同目录 config.json）
├── config.json        # 关键参数抽离（由 main.py 加载，参数改动不动代码）
├── requirements.txt   # 依赖清单
├── docs/              # 国标四件套 D1~D4
└── _shots/            # 运行留档（run.log + 图/CSV/JSON，build.py 真跑生成）
```

## 三、运行方式
```bash
pip install -r requirements.txt
python main.py            # 默认运行（自动加载 config.json）
python main.py --verbose  # 详细输出（如适用）
```

## 四、验收标准（对照六步法检查清单）
1. 程序一次运行成功且输出完整；
2. 关键参数已抽离至 config.json 并由 main.py 加载（json.load），修改配置不需改代码；
3. 输出结果与课程基准线一致（见 06-Jupyter实训 教师版 executed）；
4. 六步法任务单本周页完成并双签字。

## 五、与课程的衔接
- 单文件脚本版：`07-每周Python代码/W02_deploy-preflight.py`
- Notebook 版：`06-Jupyter实训/W02_平台部署预检_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。
