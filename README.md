# bafangzhaizhu-nd-scales · 常用 ND 量表

离线、问答式的神经多样性（ND）自评量表工具集，模拟医院填表逐题作答，按原计分规则算分并给出分级结果。可作为 Agent Skill 使用，也可直接运行脚本。

- **原创整理**：bafangzhaizhu（ND 八方斋）
- **适用**：成人 ADHD、谱系特质、述情障碍、共情、抑郁、焦虑、心境/双相筛查、失眠等自我观察

## 内置量表（10 张）

| code | 量表 | 题数 | 领域 |
|---|---|---|---|
| asrs | 成人 ADHD 自评 ASRS v1.1 | 18 | 注意力 / ADHD |
| aq_a | 成人自闭谱系商 AQ | 50 | 谱系特质 |
| aq_c | 儿童自闭谱系商 AQ（家长代填） | 50 | 谱系特质（儿童） |
| bsl23 | 边缘症状清单 BSL-23 | 23 | 情绪 / 人际倾向 |
| oaq_g2 | 述情障碍问卷 OAQ-G2 | 37 | 述情障碍 |
| eq60 | 共情商数 EQ-60 | 60 | 共情 / 社交认知 |
| phq9 | 患者健康问卷 PHQ-9（抑郁） | 9 | 情绪 / 抑郁 |
| gad7 | 广泛性焦虑量表 GAD-7 | 7 | 情绪 / 焦虑 |
| hcl32 | 32 项轻躁狂症状自评 HCL-32 | 32 | 心境 / 双相筛查 |
| isi | 失眠严重程度指数 ISI | 7 | 睡眠 |

## 快速开始

```bash
# 列出可用量表
python3 scripts/score.py list

# 交互式逐题作答
python3 scripts/score.py asrs

# 直接传入答案算分（题号: 选项序号，0 起，对应 options 顺序）
python3 scripts/score.py phq9 --answers '{"1":0,"2":1}'
```

Python 调用：

```python
import sys; sys.path.insert(0, "scripts")
import score
r = score.score_answers("gad7", {"1": 0, "2": 1})
# r["parts"] / r["result"] / r["flags"] / r["disclaimer"]
```

## 目录结构

```
├── SKILL.md            # Agent Skill 说明与触发规则
├── scripts/score.py    # 问答 / 计分 / 分级脚本（无第三方依赖）
├── data/*.json         # 10 套题库（题面、选项、计分键、结果文案）
└── references/scales.md # 阈值明细、文献出处、待补量表目录、使用口径
```

## 待补量表

CAARS、RAADS-R、SRS-2、MDQ、BRIEF-A、PSQI、成人感官量表、大五 NEO-FFI 等因缺少可核实的完整条目与逐题计分键，暂未内置，详见 `references/scales.md`。

## 署名

题库整合、问答流程与计分实现由 **bafangzhaizhu（ND 八方斋）** 原创整理。各量表版权归原作者 / 出版方所有；青衫 Neuro（qingshanasd.cn）6 张量表题库提取自其公开前端。

## 免责声明

本工具所有量表仅用于个人**自我观察与筛查**，**不构成医学或心理诊断**，不能替代专业临床评估；结果受当下状态、回忆偏差等影响。本工具不诊断、不开药、不推荐机构。若结果异常或受困扰，请结合专业人员评估。量表题面与阈值如与最新官方版本有出入，以官方版本为准。
