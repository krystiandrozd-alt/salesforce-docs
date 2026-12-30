# Winter '27 — Changes that Matter for Telco

Release 264. Communications, Revenue Cloud and AIforce only. Read from the Salesforce release notes through the Salesforce Docs connector on 2026-12-30. Release notes change during the release, so re-read the linked page before quoting it.

Markers: **[Doc]** is stated on the linked page. **[Inference]** is Enxoo interpretation.

Full logs: [Communications](https://help.salesforce.com/s/articleView?id=release-notes.rn_communications_cloud.htm&release=264.0.0&type=5) · [Revenue Cloud](https://help.salesforce.com/s/articleView?id=release-notes.rn_revenue.htm&release=264.0.0&type=5) · [AIforce](https://help.salesforce.com/s/articleView?id=release-notes.rn_headless360.htm&release=264.0.0&type=5)

## Dates and deadlines

| Date | What happens | Source |
|---|---|---|
| Winter '27 | Inbound TMF APIs support Direct Access only; the MuleSoft gateway option is deprecated | [Industry API - Inbound](https://developer.salesforce.com/docs/industries/communications/guide/Industry_API.md) |
| 2026-12-08 | Salesforce MCP Server generally available, staggered rollout | [Connect Any Agent to Salesforce with the Salesforce MCP Server](https://help.salesforce.com/s/articleView?id=release-notes.rn_salesforce_hosted_mcp.htm&release=264.0.0&type=5) |
| 2027-03-08 | Headless 360 MCP Server (Beta) retires | Same page |
| Spring '27 | TMF622 v4 custom data extension becomes generally available | [Extend TMF622 ProductOrder Resources with Custom Data](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_extend_tmf622_productorder_resources_with_custom_data.htm&release=264.0.0&type=5) |

## Communications

| Area | Change | Source |
|---|---|---|
| TM Forum API | The extensibility framework now covers TMF622 v5, TMF632 v5 and TMF666 v5 | [Communications TM Forum API](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_communications_tm_forum_api.htm&release=264.0.0&type=5) |
| TM Forum API | TMF622 v4 can carry custom data models. To enable it, contact Salesforce Engineering | [Extend TMF622 ProductOrder Resources with Custom Data](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_extend_tmf622_productorder_resources_with_custom_data.htm&release=264.0.0&type=5) |
| Core platform | Product relationships kept from quote to asset, coupon promotions, term discounts, stackability groups, new Connect REST APIs | [Revenue Cloud for Communications on Salesforce Platform](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_revenue_cloud_for_communications_on_salesforce_platform.htm&release=264.0.0&type=5) |
| Core platform | Multi-action asset changes (added November) | [Multi-Action Asset Changes in Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=release-notes.rn_multi_action_asset_changes_communications.htm&release=264.0.0&type=5) |
| Core platform | Term-based promotions on term-defined products (added December) | [Offer Term-Based Promotions on Term-Defined Products](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_offer_term_based_promotions_on_term_defined_products.htm&release=264.0.0&type=5) |
| Enterprise quoting agent | Invocable actions create quotes, add products and convert assets to quotes in batch | [Agentforce for Enterprise Quoting](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_enterprise_quote_automation_container.htm&release=264.0.0&type=5) |
| Enterprise Sales Management | Mass discounts, promotion removal and quote splitting for large quotes; PDF uploads for quoting | [Mass Discounts](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_apply_mass_discounts_on_large_quotes.htm&release=264.0.0&type=5) · [Remove Promotions](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_remove_promotions_from_large_quotes.htm&release=264.0.0&type=5) · [Split a Quote](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_split_quote_new_existing_quote.htm&release=264.0.0&type=5) · [PDF Uploads](https://help.salesforce.com/s/articleView?id=release-notes.rn_comms_speed_up_quoting_by_pdf_uploads.htm&release=264.0.0&type=5) |

## Revenue Cloud

| Area | Change | Source |
|---|---|---|
| Large transactions | Quotes and orders with up to 15,000 line items | [Large Transactions and Quote Processing](https://help.salesforce.com/s/articleView?id=release-notes.rn_large_txn.htm&release=264.0.0&type=5) |
| DRO | Backdated and future-dated changes, ramp deals, cloned workspaces, improved Decomposition Viewer | [Dynamic Revenue Orchestrator](https://help.salesforce.com/s/articleView?id=release-notes.rn_dynamic_revenue_orchestrator.htm&release=264.0.0&type=5) |
| DRO licence | Read-only permission set licence at no cost. Requires the Revenue Cloud Advanced licence | [Read-Only Access to Dynamic Revenue Orchestrator](https://help.salesforce.com/s/articleView?id=release-notes.rn_dro_read_only_permission_set.htm&release=264.0.0&type=5) |
| Product Configurator | Constraint Studio for configuration rules (added December) | [Constraint Studio](https://help.salesforce.com/s/articleView?id=release-notes.rn_product_configurator_constraint_studio.htm&release=264.0.0&type=5) |
| Quote-to-cash from an AI agent | Catalogue, quote, approval, order and asset work from an agent such as Claude (Beta). Requires Revenue Cloud Advanced | [Revenue Cloud Skills (Beta)](https://help.salesforce.com/s/articleView?id=release-notes.rn_revenue_headless_quote_to_cash.htm&release=264.0.0&type=5) |

## AIforce

| Change | Source |
|---|---|
| Headless 360 renamed AIforce on 2026-09-04 | [AIforce](https://help.salesforce.com/s/articleView?id=release-notes.rn_headless360.htm&release=264.0.0&type=5) |
| Third-party agents register in the Headless Toolkit App instead of a manually created external client app | [Register Third-Party Agents to Connect to Salesforce MCP Servers](https://help.salesforce.com/s/articleView?id=release-notes.rn_register_3p_agents.htm&release=264.0.0&type=5) |
| Agent Actions can consume Flex Credits. Metering starts only after 30 days' written notice; sandboxes are not metered | [Billing Considerations for AIforce Agent Actions](https://help.salesforce.com/s/articleView?id=platform.aif_billing.htm&type=5) |
| Salesforce in Claude (Beta) writes to over 9,000 objects; the beta takes no new customers before general availability | [Over 9,000 Objects](https://help.salesforce.com/s/articleView?id=release-notes.rn_salesforce_in_claude_objects3.htm&release=264.0.0&type=5) · [Salesforce in Claude](https://help.salesforce.com/s/articleView?id=release-notes.rn_salesforce_in_claude.htm&release=264.0.0&type=5) |

## What this means for telco work

- **[Inference]** Any design that calls inbound TMF APIs through the MuleSoft gateway needs a move to the Connect/Apex REST endpoints. Outbound MuleSoft Direct integrations are a separate topic; the note does not mention them.
- **[Inference]** An agent that quotes or orders through Flow, Apex or business process APIs is likely to count as "Advanced" Agent Actions. Estimate action volumes before pricing a business case.
- **[Inference]** The AIforce log lists setup skills for Media and for Energy & Utilities, but none for Communications. The log is not complete, so confirm before calling it a gap.
