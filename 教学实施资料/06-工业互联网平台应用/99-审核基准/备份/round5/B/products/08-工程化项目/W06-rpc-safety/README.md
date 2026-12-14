# W06 工程化实训项目：反控安全校验

> 贯穿项目里程碑对应：第 6 周 ｜ 工程名：`rpc-safety`

## 一、工程目标
RPC 限幅与角色权限矩阵测试，安全红线断言

## 二、目录结构
```
W06-rpc-safety/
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
- 单文件脚本版：`07-每周Python代码/W06_rpc-safety.py`
- Notebook 版：`06-Jupyter实训/W06_反控安全校验_学生版.ipynb`（学生）
- 本工程版即"交付形态"：期末集成时本目录纳入项目仓库统一管理。
