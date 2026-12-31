# Dreamforce 2026 — Announced versus Available

Status of the main announcements from Dreamforce (15–17 September 2026), checked against Salesforce sources on 2026-12-30. It covers the items that matter for telco, Revenue Cloud and agent projects, not every announcement. Check the source again before quoting a status to a client.

Help links are checked offline against [`help-links.tsv`](help-links.tsv). Links to `salesforce.com` and `admin.salesforce.com` are not checked by the script.

## Late or still in beta

| Announcement | Promised | Status on 2026-12-30 | Source |
|---|---|---|---|
| Hunter, outbound sales agent | GA November 2026 | Pilot. Broad availability planned for Q1 2027 | [21 Things We Announced at Dreamforce 2026](https://www.salesforce.com/blog/dreamforce-2026-announcements/) · [Meet Hunter](https://www.salesforce.com/blog/hunter-sales-agent/) |
| Long-horizon agents | GA November 2026 | No GA notice found | [21 Things We Announced at Dreamforce 2026](https://www.salesforce.com/blog/dreamforce-2026-announcements/) |
| Agent Optimizer | GA October 2026 | Beta | [Agent Optimizer in Agentforce Builder (Beta)](https://help.salesforce.com/s/articleView?id=ai.agent_optimize_dev.htm&type=5) |
| Revenue Cloud skills through MCP | October 2026, according to a [third-party recap](https://www.crmhacker.com/content/dreamforce-2026-revenue-cloud-recap) | Generic Revenue Cloud Skills with an AI agent: Beta since the week of 30 November; distinct from Salesforce in Claude GA | [Revenue Cloud Skills (Beta)](https://help.salesforce.com/s/articleView?id=release-notes.rn_revenue_headless_quote_to_cash.htm&release=264.0.0&type=5) |

## Delivered

| Announcement | Status on 2026-12-30 | Source |
|---|---|---|
| Koa reasoning model | Koa Express GA from the week of 7 December. Status of Koa Super not confirmed | [Koa Express GA](https://help.salesforce.com/s/articleView?id=release-notes.rn_einstein_models_koa_express_ga.htm&release=264.0.0&type=5) |
| Hyperforce on Google Cloud | GA from 1 November 2026 in the United States, for most Sales Cloud and Service Cloud features | [Hyperforce on GCP](https://help.salesforce.com/s/articleView?id=release-notes.rn_hyperforce_gcp.htm&release=264.0.0&type=5) |
| Headless Experience Layer | GA | [Headless Experience Layer](https://help.salesforce.com/s/articleView?id=release-notes.rn_hxl.htm&release=264.0.0&type=5) |
| Builder Central | GA, added the week of 7 December | [AIforce](https://help.salesforce.com/s/articleView?id=release-notes.rn_headless360.htm&release=264.0.0&type=5) |
| Salesforce MCP Server | GA release note added the week of 7 December; recorded staggered rollout from 8 December (exact day not independently re-read). Release 264.15+, API v68.0+, activation, registered agent and production billing setup required | [AIforce](https://help.salesforce.com/s/articleView?id=release-notes.rn_headless360.htm&release=264.0.0&type=5) · [Salesforce MCP Server](https://developer.salesforce.com/docs/platform/hosted-mcp-servers/guide/salesforce-mcp.md) |
| Salesforce in Claude (Claudeforce) | GA 15 December 2026, including Revenue, Marketing and B2B Commerce skills; each has separate entitlement and permissions. Requires a direct Claude Team or Enterprise subscription and Salesforce prerequisites; earlier beta closure is historical, and old beta setup must be migrated | [GA announcement](https://www.salesforce.com/news/stories/salesforce-in-claude-ga-announcement/) · [Set Up Salesforce in Claude](https://help.salesforce.com/s/articleView?id=platform.set_up_salesforce_in_claude.htm&language=en_US&type=5) |
| AI Skills in Agentforce Coworker | Available from the week of 19 October | [Reusable Skills for Agentforce Coworker](https://help.salesforce.com/s/articleView?id=release-notes.rn_agentforce_skills.htm&release=264.0.0&type=5) |
| Multi-Agent Orchestration | GA | [Multi-Agent Orchestration](https://help.salesforce.com/s/articleView?id=release-notes.rn_agentforce_multi_agent_orchestrate.htm&release=264.0.0&type=5) |
| Agentforce Coworker | GA since 4 August 2026, before Dreamforce | [Agentforce Coworker GA](https://help.salesforce.com/s/articleView?id=release-notes.rn_agentforce_coworker_ga.htm&release=262.0.0&type=5) |

## Not confirmed

No confirmation was found in the Salesforce documentation for Slackforce GA, A/B Experimentation and Voice for Employee Agents. The status of the other job-ready agents, such as Piper and Fin, was not checked in the documentation. A missing entry does not prove that a feature is unavailable.

A migration assistant for Salesforce CPQ was announced for December 2026, according to the same third-party recap. [Migration Tools and Accelerators](https://help.salesforce.com/s/articleView?id=ind.rev_migration_tools.htm&type=5) lists only partner tools: Forsys, IdeaHelix and Prodly.

## Use in RFP answers

**[Inference]** Treat Hunter as pilot with a roadmap target, long-horizon agents as unconfirmed, and Revenue Cloud Skills as Beta. Do not list them as GA. Salesforce MCP Server and Salesforce in Claude are GA, but a specific skill may still be Beta and use depends on the customer's contracted entitlements, setup and access.
