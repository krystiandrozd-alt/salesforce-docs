# Salesforce Developer Documentation — Content List (Index)

Source: [`https://developer.salesforce.com/docs/llms.txt`](https://developer.salesforce.com/docs/llms.txt) (aggregated index, llmstxt.org standard)
Captured: 2026-10-24. Last refreshed: 2026-11-06 with `scripts/refresh_from_llms.py` (all folders regenerated from the live source). Single-folder update 2026-12-04: added `agentforce-coworker`; no other folder was re-fetched.

This is the authoritative index of the 54 product-specific sections listed in `llms.txt` (checked 2026-12-04), plus `product-docs`, which has its own `llms-product-docs.txt` file but is not listed in `llms.txt`. Each product has its own folder (`index.md` + `content.md`, full link list + synthesis) — see [README.md](README.md) for the folder format.

**55 of 55 done.**

| # | Status | Product | Folder | Description |
|---|---|---------|---------------|--------------|
| 1 | ✅ | Agentforce Conversation Client | [folder](agentforce-conversation-client/) | Front-end SDK (ACC) for embedding employee-agent chat in Salesforce Lightning and external web apps: streaming responses, Lightning Types rendering, style customization, programmatic panel control. |
| 2 | ✅ | Agentforce Coworker | [folder](agentforce-coworker/) | Agentforce Coworker guide: setup and user access, searchable data sources (Data 360 objects, Slack, Google Workspace), desktop and mobile apps, insights and usage monitoring, billing considerations, limits. Added 2026-12-04. |
| 3 | ✅ | Agentforce Operations | [folder](agentforce-operations/) | REST API Get Started guide and API reference for Agentforce Operations. |
| 4 | ✅ | Agentforce Partners | [folder](agentforce-partners/) | Partner onboarding, Agentforce enablement/deployment best practices, Agentforce Voice setup (SIP, TLS certs). |
| 5 | ✅ | Analytics | [folder](analytics/) | CRM Analytics dashboard embedding (Lightning/Aura), dashboard interactions/bindings, Tableau Next REST APIs and Embedding SDK, App Template Framework, Tableau Next ISV/developer guides. **1,013 links.** |
| 6 | ✅ | Api Catalog | [folder](api-catalog/) | API Catalog Connect REST API — automate management of APIs and MCP servers. |
| 7 | ✅ | Backup Recover Api | [folder](backup-recover-api/) | Own API reference: data backup automation, restore, data privacy workflows, audit log monitoring, export job management. |
| 8 | ✅ | Bot Api | [folder](bot-api/) | Einstein Bots: REST API for bot sessions/messages, Java SDK and channel connector framework, versioned specs (v4–v5.1). |
| 9 | ✅ | Cms | [folder](cms/) | Salesforce CMS: custom content types, CMS extensions (Lightning/Marketing Cloud), CMS Connect, content delivery to Experience Builder/B2C Commerce, REST API via connected apps. |
| 10 | ✅ | Code Analyzer | [folder](code-analyzer/) | Open-source static analysis for Apex/JS/Flow (PMD, ESLint, RetireJS, Flow Scanner, Regex, Graph Engine) via CLI, VS Code, CI/CD. |
| 11 | ✅ | Commerce Cloud | [folder](commerce-cloud/) | B2C Commerce headless REST (SCAPI), OCAPI (deprecated), B2B Commerce guide, Commerce SDK, PWA Kit, MCP server tools for agentic commerce. **6,844 links — 2nd largest.** **6,864 links.** |
| 12 | ✅ | Connect Rest | [folder](connect-rest/) | (no description provided in source) |
| 13 | ✅ | Data Ae | [folder](data-ae/) | End-to-end tutorials for Agentic Enterprise solutions: loan prequalification with Data 360 Document AI, resume processing/contact enrichment, grounding Agentforce on custom content via Data 360 connectors/search indexes. |
| 14 | ✅ | Data Cloud | [folder](data-cloud/) | Data 360 (formerly Data Cloud): Connect REST API, developer/query guides, data ingestion/integration, DMOs and mappings, Code Extensions, Engagement Mobile SDK, Interactions SDK, Agentforce Coworker AI search, Tableau Semantics Layer APIs. **4,322 links.** |
| 15 | ✅ | Dataloader | [folder](dataloader/) | (no description provided in source) |
| 16 | ✅ | Diagrams | [folder](diagrams/) | Data model diagrams for Salesforce products/features — entity relationships and object structures across the Platform. |
| 17 | ✅ | Einstein Personalization | [folder](einstein-personalization/) | Salesforce Personalization (formerly Interaction Studio): real-time behavioral tracking, AI decisioning, campaign config, web/mobile SDK integration. |
| 18 | ✅ | Einstein Vision Language | [folder](einstein-vision-language/) | Image classification, object detection, NLP (intent, sentiment, NER), multi-label classification via REST API. |
| 19 | ✅ | Event Bus | [folder](event-bus/) | Pub/Sub API (gRPC/HTTP2, Avro) for platform events and CDC; Event Relay to AWS. |
| 20 | ✅ | Genai | [folder](genai/) | Agentforce/Einstein generative AI: Agentforce Developer Guide, Agent API, Models API (REST/Apex), Agentforce DX tooling, Mobile SDK, Agent Script authoring, Testing API. |
| 21 | ✅ | Graphql Api | [folder](graphql-api/) | (no description provided) |
| 22 | ✅ | Headless Experience Layer | [folder](headless-experience-layer/) | (no description provided). **Covered in depth** in [headless-toolkit/headless-experience-layer-hxl-beta](https://github.com/krystiandrozd-alt/headless-toolkit/tree/master/headless-experience-layer-hxl-beta). |
| 23 | ✅ | Headless Three Sixty | [folder](headless-three-sixty/) | Documentation hub for Salesforce Headless Toolkit. **Covered in depth** in [headless-toolkit/get-started](https://github.com/krystiandrozd-alt/headless-toolkit/tree/master/get-started). |
| 24 | ✅ | Hosted Mcp Servers | [folder](hosted-mcp-servers/) | Salesforce Hosted MCP Servers: connecting AI agents/LLM apps via Model Context Protocol, auth setup, supported clients, MCP tool references. **Covered in depth** in [headless-toolkit/hosted-mcp-servers](https://github.com/krystiandrozd-alt/headless-toolkit/tree/master/hosted-mcp-servers). |
| 25 | ✅ | Industries Core | [folder](industries-core/) | Consumer Goods Cloud Integration Service API for Trade Promotion Management (TPM), multiple API versions. |
| 26 | ✅ | Industries Fsc Ins | [folder](industries-fsc-ins/) | No overview text in source. **1,677 links.** |
| 27 | ✅ | Industries Health | [folder](industries-health/) | Developer documentation for Salesforce Health Cloud and Life Sciences Cloud, covering the Health Cloud API for configuring the Health Cloud console and Life Sciences Cloud developer resources for automating clinical and medical operations. **1,851 links.** |
| 28 | ✅ | Industries Integrations | [folder](industries-integrations/) | REST/RAML API references: Automotive, Communications (TM Forum), Energy & Utilities, Financial Services, Healthcare (FHIR R4), Life Sciences, Loyalty Management, Manufacturing, Media Cloud. |
| 29 | ✅ | Industries Mfg Auto | [folder](industries-mfg-auto/) | No overview text in source. |
| 30 | ✅ | Industries | [folder](industries/) | Industries REST APIs: CPQ, Enterprise Product Catalog (EPC), Digital Commerce APIs (Communications/Media/Energy-CME), Financial Services Cloud integration, Healthcare FHIR R4, other industry-vertical integration points. **4,021 links.** |
| 31 | ✅ | Lightning Base Components | [folder](lightning-base-components/) | Prebuilt LWC/Aura base components implementing SLDS styling: component APIs, utility modules, usage patterns. |
| 32 | ✅ | Lightning Type Systems | [folder](lightning-type-systems/) | Custom Lightning Types (JSON-based metadata) for Agentforce, Flows, Prompt Builder, Experience Builder: schema definition, LightningTypeBundle authoring, Metadata API deployment. |
| 33 | ✅ | Lwc | [folder](lwc/) | Lightning Web Components framework, Lightning Web Security, SLDS Linter/Validator, UI Test Automation Model (UTAM). **829 links**, plus the separate LWC Developer Center hub page. |
| 34 | ✅ | Lwr Node | [folder](lwr-node/) | Lightning Web Runtime (LWR) on Node.js: server-side/client-side routing, CLI reference, package/module configuration. |
| 35 | ✅ | Marketing Cloud Mobilepush | [folder](marketing-cloud-mobilepush/) | Engagement SDK (iOS/Android): mobile app messaging, geofence/beacon campaigns, Personalization and Data Cloud integration. |
| 36 | ✅ | Marketing Cloud | [folder](marketing-cloud/) | Marketing Cloud Next REST/Bulk APIs, Engagement REST/SOAP APIs (AMPscript, Handlebars), Einstein Content Selection API, Engagement Mobile SDK, MCP Server for LLM-driven marketing automation. **2,177 links.** |
| 37 | ✅ | Metadata Coverage | [folder](metadata-coverage/) | Metadata Coverage Report: supported metadata components across Metadata API, source tracking, managed/unlocked packages, scratch orgs (API v47.0–v67.0). |
| 38 | ✅ | Mobile Sdk | [folder](mobile-sdk/) | Native iOS/Android/React Native apps accessing Platform data: online/offline operation, OAuth, full UI customization. |
| 39 | ✅ | Multi Framework | [folder](multi-framework/) | (no description provided). **Covered in depth** in [headless-toolkit/multi-framework-microfrontend](https://github.com/krystiandrozd-alt/headless-toolkit/tree/master/multi-framework-microfrontend). |
| 40 | ✅ | My Trust Center | [folder](my-trust-center/) | My Trust Center API: incidents, maintenance, patch releases, informational messages affecting Salesforce tenants. |
| 41 | ✅ | Pardot | [folder](pardot/) | Account Engagement (formerly Pardot): Object API, Export API, Import API (v3–v5). |
| 42 | ✅ | Personalization | [folder](personalization/) | Marketing Cloud Personalization: real-time behavioral analytics, AI-driven personalization, web SDK, iOS/Android SDK, A/B testing config. |
| 43 | ✅ | Platform Apex | [folder](platform-apex/) | No overview text in source. **2,881 links.** |
| 44 | ✅ | Platform Field Ref | [folder](platform-field-ref/) | No overview text in source. **2,712 links.** |
| 45 | ✅ | Platform Obj Meta Tool | [folder](platform-obj-meta-tool/) | No overview text in source. **2,498 links.** |
| 46 | ✅ | Platform Pkg Exchange | [folder](platform-pkg-exchange/) | (no description provided) |
| 47 | ✅ | Platform | [folder](platform/) | (no description provided) **2,872 links across 25 sections.** **2,882 links.** |
| 48 | ✅ | Revenue Cloud | [folder](revenue-cloud/) | Salesforce Subscription Management (REST API, headless eCommerce, recurring billing, invoicing, payments, subscription lifecycle) and Salesforce CPQ Developer Guide/Plugins reference. **1,870 links.** |
| 49 | ✅ | Sales Cloud | [folder](sales-cloud/) | Sales Engagement API (cadences/targets), Enablement developer guide (Lightning/Experience Cloud sites), Spiff APIs (incentive compensation/commissions). |
| 50 | ✅ | Salesforce Functions | [folder](salesforce-functions/) | Salesforce Functions (retired) — JS/TypeScript/Java Functions-as-a-Service, kept for migration reference. |
| 51 | ✅ | Salesforce Slack Sdk | [folder](salesforce-slack-sdk/) | Apex SDK for Slack (Beta): building Slack apps with Apex, Slack surfaces, events/interactions, Salesforce data/workflow integration. |
| 52 | ✅ | Salesforcedx | [folder](salesforcedx/) | Salesforce Extensions for VS Code, Agentforce Vibes developer guide/IDE, Salesforce CLI plugin development, Web Console browser-based IDE. **853 links across 12 sections.** |
| 53 | ✅ | Security | [folder](security/) | Named Credentials for secure callouts/authentication; Salesforce Connect adapter for GraphQL to access Amazon RDS as external objects. **165 links across 9 sections.** |
| 54 | ✅ | Service Cloud | [folder](service-cloud/) | Enhanced In-App Chat (iOS/Android SDK), Enhanced Web Chat, Messaging Object Model API and ConversationEntry schema. **2,585 links across 28 sections.** **2,586 links.** |
| 55 | ✅ | Salesforce Product Documentation (Apex, Metadata API, Object Reference, and more) | [folder](product-docs/) | Apex, Metadata API, Object Reference, and more. **12,977 links** (6,533 unique pages), about 1.87 MB. Search `product-docs/index.md` for one title. Do not open the file whole. |
