# dsh-maf 文档

## 快速上手

1. 安装依赖：`pip install agent-framework agent-framework-declarative python-dotenv`
2. 配置 provider 环境变量（agent YAML 里 `=Env.*` 引用的密钥）
3. 安装插件（见根 README）
4. 问 agent："maf_status" → "maf_scaffold outPath=./agents/My.yaml" → 编辑后 "maf_validate"

## 工具与引擎命令对照

| dsh 工具 | maf.py 命令 |
|---|---|
| `maf_status` | `python scripts/maf.py status` |
| `maf_validate` | `python scripts/maf.py validate <yaml>` |
| `maf_run_agent` | `python scripts/maf.py run-agent <yaml> "<prompt>"` |
| `maf_run_workflow` | `python scripts/maf.py run-workflow <dir> [--main main.py]` |
| `maf_scaffold` | `python scripts/maf.py scaffold <out> [--kind agent\|workflow]` |

## Declarative Agent YAML 示例

```yaml
kind: Prompt
name: Assistant
description: Helpful assistant
instructions: You are a helpful assistant.

model:
    id: =Env.OPENAI_CHAT_MODEL_ID
    provider: OpenAI
    apiType: Chat
```

## Declarative Workflow YAML 示例

```yaml
name: my-workflow
description: A simple workflow example

actions:
  - kind: SetValue
    path: turn.greeting
    value: Hello, World!

  - kind: SendActivity
    activity:
      text: =turn.greeting
```

## 常见问题

- **NOT INSTALLED**：缺 `agent-framework` / `agent-framework-declarative`，按提示 pip install。
- **provider 报错**：agent YAML 的 `model.id` 引用的环境变量未配置——设置 `.env` 后重试。
- **experimental 警告**：declarative agents API 官方标注 experimental，正常现象。
