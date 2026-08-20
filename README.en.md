# dsh-maf

**Microsoft Agent Framework (MAF) integration for DeepSeek Harness (dsh)** —
let the dsh agent validate, run and scaffold MAF declarative agents/workflows
defined in YAML.

> Independent community project, not official. Based on
> [microsoft/agent-framework](https://github.com/microsoft/agent-framework) (MIT).
> MAF is the enterprise successor to
> [Semantic Kernel](https://github.com/microsoft/semantic-kernel) (v1.0 released).

## Why

MAF (13k★, Python/.NET) is Microsoft's current agent orchestration framework
with **no DSH adaptation yet**. Its core is **YAML declarative agents/workflows**
— a natural fit for agents to generate, validate and run:

| Tool | Behavior |
|---|---|
| `maf_status` | MAF package versions + env check |
| `maf_validate` | validate declarative agent YAML (AgentFactory parse) |
| `maf_run_agent` | run a declarative agent (YAML + prompt) |
| `maf_run_workflow` | run a declarative workflow sample (main.py) |
| `maf_scaffold` | scaffold agent/workflow YAML templates |

## Prerequisites

```bash
pip install agent-framework agent-framework-declarative python-dotenv
```

Agent YAML `model.id` often references env vars (`=Env.OPENAI_CHAT_MODEL_ID`);
configure `.env` / environment (provider keys) before running.

## Install

```yaml
# in a profile's cordis.patch.yml
- insert:
    - id: maf
      name: './src/index.js'
      config:
        pythonCmd: python
        enginePath: scripts/maf.py
```

```bash
pnpm dsh web --patch ./dsh-maf/cordis.patch.yml
```

Then ask the agent: "Use maf_status to check the env and maf_validate to check ./agents/Assistant.yaml."

## Engine

`scripts/maf.py` wraps the MAF SDK:
- `AgentFactory(safe_mode=False).create_agent_from_yaml_path(path)` → `await agent.run(prompt)`
- workflows use the standard sample layout (`workflow.yaml` + `main.py` → `python main.py`)

## Config

| Key | Default | Purpose |
|---|---|---|
| `pythonCmd` | `python` | Python interpreter |
| `enginePath` | `scripts/maf.py` | engine script path |
| `timeoutMs` | `180000` | per-call timeout |

## Known limitations

- `maf_run_agent` / `maf_run_workflow` consume the configured provider quota
- The declarative agents API is officially marked *experimental* (may change)
- Output is returned verbatim (may contain model-generated content)

## Layout

```
dsh-maf/
  src/index.js            # 5 tools + config
  scripts/maf.py          # MAF SDK engine (status/validate/run/scaffold)
  skills/maf/SKILL.md
  docs/
  cordis.patch.yml
```

## License

MIT.
