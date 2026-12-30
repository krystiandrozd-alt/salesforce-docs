# Agent Script and Agentforce DX — documentation entry point

Use this view for Salesforce Agentforce Agent Script authoring and review. It links to the current [GenAI catalog](../genai/) and related areas. These are documentation pointers, not a syntax specification, verified org metadata or a deployment authorization.

## 1. Establish the language and target

| Task | Official source |
|---|---|
| Start with Agent Script | [Agent Script guide](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-script.md) |
| Check syntax and supported constructs | [Agent Script reference](https://developer.salesforce.com/docs/ai/agentforce/references/agent-script/agent-script-reference.md), [Language characteristics](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-lang.md), [Blocks](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-blocks.md) |
| Check tooling and version changes | [Agentforce DX](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx.md), [DX release notes](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-release-notes.md) |
| Select the metadata API version | [Metadata types v68 and later](https://developer.salesforce.com/docs/ai/agentforce/references/agents-metadata-tooling/agents-metadata.md), [v67 and earlier](https://developer.salesforce.com/docs/ai/agentforce/references/agents-metadata-tooling/agents-metadatav67.md) |

Keep the exact target platform, org version and SDK version explicit. Do not mix legacy definitions, base AgentScript or AgentFabric with Salesforce Agentforce syntax without confirming compatibility.

## 2. Design and review

| Task | Official source |
|---|---|
| Routing and sequencing | [Flow of control](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-flow.md), [Agent router](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-patterns-topic-selector.md), [Transitions](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-patterns-transitions.md) |
| State and deterministic guards | [Variables](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-ref-variables.md), [Conditional expressions](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-ref-expressions.md) |
| Actions and reasoning | [Actions](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-ref-actions.md), [Tools](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-ref-tools.md), [Reasoning instructions](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-ref-instructions.md) |
| Safety and examples | [Safety protections](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-safety-protections.md), [Examples](https://developer.salesforce.com/docs/ai/agentforce/guide/ascript-examples.md) |

When reviewing an agent, distinguish static syntax and control-flow checks from org-dependent authorization, action target availability and runtime outcomes. Use actual metadata and explicit permission for any org mutation.

## 3. Implement, test and release

- [Set up the DX environment](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-set-up-env.md)
- [Generate an authoring bundle](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-nga-authbundle.md) and [code the agent](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-nga-script.md)
- [Preview and debug](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-nga-preview.md) and [manage trace files](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-trace.md)
- [Run agent tests](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-test-run.md), [Agentforce Testing API](https://developer.salesforce.com/docs/ai/agentforce/guide/testing-api-agentforce-get-started.md), [turn-level workflow](https://developer.salesforce.com/docs/ai/agentforce/guide/testing-api-agentforce-turn-level.md)
- [Retrieve and deploy metadata](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-retrieve-deploy.md) and [publish](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-nga-publish.md) only after validation and approval

## 4. Integrate with applications and Coworker

- [Agent API](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-api.md) and [session lifecycle](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-api-lifecycle.md)
- [Manage MCP servers](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-dx-mcp.md) and [Hosted MCP Servers catalog](../hosted-mcp-servers/)
- [Agentforce Coworker catalog](../agentforce-coworker/) and [Reusable Skills](https://developer.salesforce.com/docs/data/agentforce-coworker/guide/agentforce-coworker-skills.md)
- [Data 360 catalog](../data-cloud/) for grounding and data model references

## Search and freshness

Use `python3 scripts/find.py "Agent Script" --area genai` or `python3 scripts/find.py ascript --area genai --limit 0` to discover more entries. Open the official specific page before relying on behavior, release status or entitlement. Refresh date and current versus archived areas are recorded in the [content list](../salesforce-platform-docs-content-list.md).
