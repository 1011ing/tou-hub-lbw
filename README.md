**你的项目被我偷掉啦**

本项目是一个基于多 Agent 协作和长链推理的开源社区 Issue 自动化处理工具。

## 核心痛点解决

开源项目维护者每天面临大量未经筛选的 Issue，复现 Bug、定位代码和编写回归测试占用了核心开发者 60% 以上的精力。本项目旨在自动化这一流程。

## 核心逻辑流（多 Agent 协作）

系统包含三个核心 Agent，模拟了完整的人类研发团队处理流程：

| Agent | 职责 | 输出 |
|-------|------|------|
| **分诊 Agent (Triage)** | 阅读 Issue，过滤无效提问，提取关键报错信息 | JSON：状态/分类/严重程度 |
| **探路 Agent (Diagnosis)** | 全局上下文检索 + 代码逻辑链追踪，定位问题模块 | 结构化诊断报告 |
| **修复 Agent (Fix)** | 编写修复代码 + 单元测试 + 验证步骤 | 代码 PR 草案 |

```
Issue 提交 → [Triage] → valid? → [Diagnosis] → [Fix] → PR 草案
                    ↓
                  invalid → 自动关闭 + 回复
```

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置密钥
cp .env.example .env
# 编辑 .env 填入真实的 MIMO_API_KEY 和 MIMO_BASE_URL

# 3. 运行演示
python run.py --sample

# 4. 处理真实 Issue
python run.py --issue "你的 Issue 内容"
python run.py --issue /path/to/issue.txt
```

## 项目结构

```
mimo-issue-solver/
├── requirements.txt    # Python 依赖
├── .env.example        # 环境变量模板
├── .gitignore          # 忽略 .env 等敏感文件
├── config.py           # 配置加载 + CLI 参数解析 + 校验
├── main.py             # 多 Agent 协作核心逻辑
├── run.py              # 入口脚本
└── README.md           # 项目说明
```

## 技术亮点

- **多 Agent 协同**：三个 Agent 各司其职，模拟真实研发团队的 Issue 处理流程
- **长链推理**：分诊 → 诊断 → 修复的链式推理，每一步依赖上一步输出
- **健壮性**：API 调用带指数退避重试、JSON 解析容错、启动前配置校验
- **兼容 OpenAI SDK**：通过标准 API 格式调用模型，易于替换底座
- **CLI 友好**：支持 `--issue` 传入文本/文件路径、`--sample` 演示模式
