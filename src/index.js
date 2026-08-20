// dsh-maf — Microsoft Agent Framework (MAF) integration for DeepSeek Harness.
//
// MAF (the enterprise successor to Semantic Kernel) defines agents and
// multi-agent workflows declaratively in YAML and runs them via the Python SDK
// (agent-framework-declarative: AgentFactory). This plugin lets the dsh agent
// validate, run and scaffold those YAML definitions through a small Python
// engine invoked via the dsh shell executor.

import Schema from '@deepseek-ai/schemastery'
import { defineTool } from '@deepseek-ai/dsh-tools'

export const name = 'maf'

export const inject = ['tools', 'shell']

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------

export const Config = Schema.object({
  pythonCmd: Schema.string()
    .default('python')
    .description('Python interpreter used to run the MAF engine'),
  enginePath: Schema.string()
    .description('Path to scripts/maf.py (default: sibling of this plugin in scripts/maf.py)'),
  timeoutMs: Schema.number()
    .default(180_000)
    .description('Per-call timeout in ms (agent runs can be slow; default 3 min)'),
})

// ---------------------------------------------------------------------------
// Command builder
// ---------------------------------------------------------------------------

function engineCommand(config, args) {
  const python = config.pythonCmd || 'python'
  const engine = config.enginePath || 'scripts/maf.py'
  return [python, engine, ...args].join(' ')
}

function renderOutput(_args, value) {
  return [{ type: 'text', text: value }]
}

// ---------------------------------------------------------------------------
// Plugin entry
// ---------------------------------------------------------------------------

export function apply(ctx, config = {}) {
  const shell = ctx.shell

  const tools = [
    {
      name: 'maf_status',
      description:
        'Show installed Microsoft Agent Framework package versions (agent-framework, agent-framework-declarative) and whether the engine is ready.',
      parameters: {},
      build: () => engineCommand(config, ['status']),
    },
    {
      name: 'maf_validate',
      description:
        'Validate a declarative agent YAML file with AgentFactory (parses the YAML, checks provider/model wiring). Read-only.',
      parameters: {
        yamlPath: { type: 'string', description: 'Path to the declarative agent YAML', required: true },
      },
      build: (a) => engineCommand(config, ['validate', a.yamlPath]),
    },
    {
      name: 'maf_run_agent',
      description:
        'Run a declarative agent from a YAML file with a prompt. Consumes the provider quota configured in the agent YAML (e.g. Azure OpenAI / OpenAI env vars).',
      parameters: {
        yamlPath: { type: 'string', description: 'Path to the declarative agent YAML', required: true },
        prompt: { type: 'string', description: 'The message to send to the agent', required: true },
      },
      build: (a) => engineCommand(config, ['run-agent', a.yamlPath, `"${a.prompt.replace(/"/g, '\\"')}"`]),
    },
    {
      name: 'maf_run_workflow',
      description:
        'Run a declarative workflow sample directory by executing its main.py (the standard MAF sample layout: workflow.yaml + main.py).',
      parameters: {
        workdir: { type: 'string', description: 'Directory containing the workflow sample (workflow.yaml + main.py)', required: true },
        main: { type: 'string', description: 'Script to run (default main.py)' },
      },
      build: (a) => engineCommand(config, ['run-workflow', a.workdir, ...(a.main ? ['--main', a.main] : [])]),
    },
    {
      name: 'maf_scaffold',
      description:
        'Write a minimal declarative agent (or workflow) YAML template to a path — a starting point the user can edit.',
      parameters: {
        outPath: { type: 'string', description: 'Target YAML path', required: true },
        kind: { type: 'string', enum: ['agent', 'workflow'], description: 'Template kind (default agent)' },
      },
      build: (a) => engineCommand(config, ['scaffold', a.outPath, ...(a.kind ? ['--kind', a.kind] : [])]),
    },
  ]

  for (const t of tools) {
    ctx.tools.register(
      defineTool({
        name: t.name,
        description: t.description,
        parameters: t.parameters,
        output: { schema: { type: 'string' }, render: renderOutput },
        async execute(args, exec) {
          const command = t.build(args || {})
          try {
            const result = await shell.run({
              command,
              timeoutMs: config.timeoutMs,
              signal: exec?.signal,
            })
            const status = result?.exitCode ?? 'signal'
            const stdout = typeof result?.stdout === 'string' ? result.stdout : ''
            const stderr = typeof result?.stderr === 'string' ? result.stderr : ''
            const tail = [stdout, stderr].filter(Boolean).join('\n').trim()
            return [`[maf ${t.name}] exit=${status}`, tail ? tail.slice(0, 60_000) : '(no output)'].join('\n')
          } catch (err) {
            return `[maf ${t.name}] command failed: ${err?.message || String(err)}`
          }
        },
      }),
    )
  }

  ctx.logger?.info?.('[dsh-maf] registered 5 maf tools (status/validate/run-agent/run-workflow/scaffold)')
}
