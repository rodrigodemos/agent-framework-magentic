# Magentic Multi-Agent Solution

A configurable multi-agent solution using the **Magentic orchestration pattern** from [Microsoft Agent Framework](https://github.com/microsoft/agent-framework), built in Python with Azure OpenAI, Managed Identity, DevUI, Docker, and full Azure infrastructure.

## Architecture

Based on [Magentic-One](https://arxiv.org/abs/2411.04468) — a dual-loop orchestration pattern where a Manager agent coordinates specialist agents through dynamic planning (Task Ledger) and progress tracking (Progress Ledger).

```
┌──────────────────────────────────────────────────────┐
│  Azure Container App                                 │
│  ┌────────────────────────────────────────────────┐  │
│  │  Docker Container                              │  │
│  │  ┌──────────────┐  ┌───────────────────────┐   │  │
│  │  │  DevUI       │  │  Magentic Workflow     │   │  │
│  │  │  (Web UI +   │──│  ┌─────────────────┐   │   │  │
│  │  │  API Server) │  │  │ Manager Agent    │   │   │  │
│  │  └──────────────┘  │  └───────┬─────────┘   │   │  │
│  │                     │    ┌────┴────┐         │   │  │
│  │                     │  ┌─┴─┐ ┌──┴─┐ ┌──┐    │   │  │
│  │                     │  │Res│ │Wri│ │Rev│    │   │  │
│  │                     │  └───┘ └────┘ └──┘    │   │  │
│  │                     │     ┌───┐              │   │  │
│  │                     │     │Cod│              │   │  │
│  │                     │     └───┘              │   │  │
│  │                     └───────────────────────┘   │  │
│  └────────────────────────────────────────────────┘  │
│         │ Managed Identity        │ OpenTelemetry    │
│         ▼                         ▼                  │
│  ┌──────────────┐    ┌──────────────────────┐        │
│  │ Azure OpenAI │    │ Application Insights │        │
│  └──────────────┘    └──────────────────────┘        │
└──────────────────────────────────────────────────────┘
```

## Quick Start (Local Development)

### Prerequisites

- Python 3.10+
- Azure CLI (`az login`)
- An Azure OpenAI resource with a `gpt-4o` deployment

### Setup

```bash
# 1. Clone and configure
cp .env.sample .env
# Edit .env with your Azure OpenAI endpoint, deployment names, and optionally App Insights

# 2. Login to Azure (provides the AzureCliCredential for local dev)
az login

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run with DevUI
python src/main.py
```

> **⚠️ Temporary Fix Required**
> 
> The current release of `agent-framework-devui` has a serialization bug where `magentic_orchestrator` events cause a `PydanticSerializationError` on `Message` objects. A fix is pending in [PR #3711](https://github.com/microsoft/agent-framework/pull/3711). Until it's merged and released, apply the patch locally.

Open **http://localhost:8080** to interact with the Magentic workflow via DevUI.

## Configuring Agents

Agents are defined declaratively — **no code changes needed** to add, remove, or modify agents.

### 1. Define the agent in `config/agents.yaml`

```yaml
agents:
  - name: MyNewAgent
    description: "What this agent does"
    prompt_file: my_new_agent.md
    client_type: chat  # chat | responses
    model: null  # null = use default deployment
```

### 2. Create its prompt file in `config/prompts/my_new_agent.md`

```markdown
You are a specialist in [domain]. Your role is to [description].

## Guidelines
- Guideline 1
- Guideline 2
```

### 3. Restart the application

The agent factory reads `agents.yaml` at startup and creates all agents automatically.

### Available Agent Types

| `client_type` | Description | Tools |
|---|---|---|
| `chat` | Standard chat completion | Custom functions |
| `responses` | Responses API | Code interpreter, custom functions |

## Configuring the Workflow

Edit `config/workflow.yaml` to tune orchestration behavior:

| Setting | Default | Description |
|---|---|---|
| `max_round_count` | 10 | Max orchestration rounds |
| `max_stall_count` | 3 | Stalls before replan |
| `max_reset_count` | 2 | Max plan resets |
| `intermediate_outputs` | true | Stream agent outputs in real-time |
| `enable_plan_review` | false | Human-in-the-loop plan review |
| `enable_human_input_on_stall` | false | Human intervention on stall |

## Observability

Telemetry flows automatically to **Azure Application Insights** when `APPLICATIONINSIGHTS_CONNECTION_STRING` is set.

### What's Captured

- **Traces**: Distributed traces for every agent invocation, chat completion, tool call, and workflow step
- **Metrics**: Token usage, request duration, function execution counts
- **Logs**: Structured logs with trace correlation IDs

### Azure Portal Views

- **End-to-end transactions**: Follow a request from user → Manager → agent selection → LLM call → tool execution
- **Performance**: Latency per agent, token consumption trends
- **Cost tracking**: Correlate token usage metrics with Azure OpenAI billing
- **Failures**: Failed tool calls, stalled workflows, replanning events

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `APPLICATIONINSIGHTS_CONNECTION_STRING` | — | App Insights connection string |
| `ENABLE_INSTRUMENTATION` | `false` | Enable Agent Framework OTel code paths |
| `ENABLE_SENSITIVE_DATA` | `false` | Log prompts/responses (dev only!) |
| `OTEL_SERVICE_NAME` | `agent_framework` | Service name in traces |

## Authentication

Uses a **chained credential** (`src/credential.py`):

1. **`ManagedIdentityCredential`** — succeeds in Azure Container App (zero config)
2. **`AzureCliCredential`** — fallback for local development (`az login`)

If using a User-Assigned Managed Identity, set `AZURE_CLIENT_ID` in your environment.

## Deployment

### Infrastructure (Bicep)

All Azure resources are defined in `infra/`:

| Module | Resource |
|---|---|
| `log-analytics.bicep` | Log Analytics workspace |
| `app-insights.bicep` | Application Insights |
| `openai.bicep` | Azure OpenAI + model deployments |
| `acr.bicep` | Azure Container Registry |
| `identity.bicep` | User-Assigned Managed Identity + role assignments |
| `container-app.bicep` | Container App Environment + Container App |

```bash
# Deploy infrastructure
az deployment group create \
  --resource-group <your-rg> \
  --template-file infra/main.bicep \
  --parameters @infra/parameters/dev.bicepparam
```

### Docker

```bash
# Build locally
docker build -t magentic-agent .

# Run locally
docker run -p 8080:8080 --env-file .env magentic-agent
```

### CI/CD (GitHub Actions)

The `.github/workflows/deploy.yml` pipeline:

1. Builds the Docker image
2. Pushes to Azure Container Registry
3. Deploys to Azure Container App

**Setup**: Configure these GitHub secrets (using OIDC federated credentials — no stored passwords):

| Secret | Description |
|---|---|
| `AZURE_CLIENT_ID` | Service principal / app registration client ID |
| `AZURE_TENANT_ID` | Azure AD tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Azure subscription ID |

## Project Structure

```
├── src/
│   ├── main.py                 # Entrypoint — builds workflow, launches DevUI
│   ├── config.py               # Settings loader (env vars, .env, YAML)
│   ├── credential.py           # Chained credential (ManagedIdentity + CLI)
│   ├── observability.py        # OpenTelemetry + App Insights configuration
│   ├── agents/
│   │   ├── factory.py          # Creates Agent instances from YAML config
│   │   └── __init__.py
│   ├── workflow/
│   │   ├── magentic.py         # MagenticBuilder workflow assembly
│   │   └── __init__.py
│   └── tools/
│       └── __init__.py
├── config/
│   ├── agents.yaml             # Declarative agent definitions
│   ├── workflow.yaml           # Workflow orchestration settings
│   └── prompts/                # Markdown prompt files per agent
├── infra/                      # Bicep IaC modules
├── .github/workflows/          # CI/CD pipeline
├── Dockerfile                  # Multi-stage container build
├── requirements.txt            # Python dependencies
└── .env.sample                 # Environment variable template
```

## References

- [Microsoft Agent Framework](https://github.com/microsoft/agent-framework)
- [Magentic-One Paper](https://arxiv.org/abs/2411.04468)
- [Agent Framework Magentic Orchestration Docs](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/magentic)
- [MagenticBuilder API Reference](https://learn.microsoft.com/en-us/python/api/agent-framework-core/agent_framework.magenticbuilder)
- [DevUI Package](https://pypi.org/project/agent-framework-devui/)
- [Agent Framework Observability](https://learn.microsoft.com/en-us/agent-framework/agents/observability)
