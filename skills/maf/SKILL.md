---
name: maf
description: "Use when the user wants to work with Microsoft Agent Framework (MAF) — the enterprise successor to Semantic Kernel: validate or run declarative agents/workflows defined in YAML, scaffold new agent definitions, or check the MAF environment. Drives the MAF Python SDK (AgentFactory) through the maf_* tools."
---

# Microsoft Agent Framework (MAF)

通过 YAML 声明式定义和运行 AI agents / 多 agent 工作流。MAF 是 Semantic Kernel 的企业级继任者。
本技能通过 dsh-maf 插件的 5 个 `maf_*` 工具驱动 MAF Python SDK（AgentFactory）。

## 什么时候用

- 用户要验证/运行 declarative agent YAML
- 用户要运行 declarative workflow（workflow.yaml + main.py 的 sample 目录）
- 需要新建 agent 定义模板
- 检查 MAF 环境是否就绪

## 工具速查

| 工具 | 行为 | 说明 |
|---|---|---|
| `maf_status` | 显示 MAF 包版本 | 先检查环境 |
| `maf_validate` | 校验 agent YAML | 只读，解析 + 检查 provider/model |
| `maf_run_agent` | 运行 declarative agent | 消耗 YAML 配置的 provider 额度 |
| `maf_run_workflow` | 运行 workflow sample | 执行目录里的 main.py |
| `maf_scaffold` | 生成 agent/workflow YAML 模板 | 起点，用户可编辑 |

## 常用流程

```text
# 1. 检查环境
maf_status

# 2. 校验 agent 定义
maf_validate yamlPath=./agents/Assistant.yaml

# 3. 运行 agent
maf_run_agent yamlPath=./agents/Assistant.yaml prompt="解释什么是声明式 agent"

# 4. 运行 workflow sample
maf_run_workflow workdir=./samples/customer_support

# 5. 生成模板
maf_scaffold outPath=./agents/MyAgent.yaml kind=agent
```

## 前置依赖

```bash
pip install agent-framework agent-framework-declarative python-dotenv
```

Agent YAML 里 `model.id` 常引用环境变量（如 `=Env.OPENAI_CHAT_MODEL_ID`），
运行前确保 `.env` 或环境变量已配置相应 provider 的密钥。

## 注意事项

- **消耗真实 API 额度**：`maf_run_agent` / `maf_run_workflow` 会调用配置的模型提供方——先确认再跑。
- **agent 与 workflow 不同**：agent YAML 是 `kind: Prompt`（单 agent 定义）；workflow 是 actions 编排（多 agent/控制流），需 `agent-framework-declarative`。
- **安全模式**：引擎默认 `safe_mode=False`（示例一致）；生产环境按需收紧。
- `maf_validate` 只解析不运行，适合先验证再跑。
- 输出原样返回（可能含模型生成内容）。

## 配置（cordis.yml）

```yaml
- insert:
    - id: maf
      name: './src/index.js'
      config:
        pythonCmd: python
        enginePath: scripts/maf.py
        timeoutMs: 180000
```
