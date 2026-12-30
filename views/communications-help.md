# Communications Cloud — Setup, Licences and Permissions (Salesforce Help)

Companion to [Communications Cloud — Telco Entry Page](communications.md). That page covers the developer docs; this one points to the `help.salesforce.com` articles on editions, licences, permission sets and setup.

| | |
|---|---|
| Audience | Enxoo consultants, solution architects, presales, AI agents |
| Source | Official Salesforce Help articles, found through the Salesforce Docs connector on 2026-12-30 (Winter '27, release 264) |
| Link check | Every Help link must be listed in [`help-links.tsv`](help-links.tsv). [`scripts/check_views.py`](../scripts/check_views.py) enforces that; it does not open the live page |
| Not covered | Prices, contract terms, order-form product names. Confirm these with the Salesforce account executive |

Markers: **[Doc]** denotes documented behavior or prerequisites; **[Inference]** is Enxoo interpretation. **[Unverified]** means the claim is not adequately supported by accessible evidence. A link or search excerpt is not proof of an entitlement. Verify the org's edition, contracted products, provisioned licenses, feature activation, permission sets, object/field access and sharing separately.

## Licences and editions

**[Doc]** Revenue Cloud for Communications is available in Enterprise, Unlimited and Developer Editions with Communications Cloud Advanced. [Licenses Required for Using Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_licenses_required_for_using_communications_cloud_sales.htm&type=5) lists these licences per capability:

| Capability | Licences named on the page |
|---|---|
| Multisite | CommsCloudRLMAddOn, CSVImportLicenseAddOn, RevenueLifecycleManagementAddOn, CMERLMB2BAddon |
| Multi-Subscriber | CSVImportLicenseAddOn, RevenueLifecycleManagementAddOn, CMERLMB2BAddon |
| Consumer Sales | RevenueLifecycleManagementAddOn, CMERLMB2CAddOn |
| Promotions | CMERLMB2CAddOn, CommsCloudSales, CMEMultiRecipient, RevenueLifecycleManagementAddOn |

**[Doc]** The four capability lists and edition requirements were independently corroborated against indexed Salesforce Help content on 2026-12-30. **[Inference]** Treat these technical licence names as prerequisites, not proof of purchased order-form SKUs, commercial inclusion, provisioned licences, assigned permission sets or runtime access. Check the customer's order form, Company Information, entitlement quantities, permission set licences, assignments and effective access separately; do not assume Communications Cloud Advanced includes every add-on.

## Track B — Salesforce Platform (core)

| I need to… | Go to |
|---|---|
| Get an overview | [Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_communications_cloud_sales.htm&type=5) |
| Check prerequisites and permission sets | [Revenue Cloud for Communications Prerequisites](https://help.salesforce.com/s/articleView?id=ind.comms_revenue_cloud_for_communications_prerequisites.htm&type=5) |
| Set up multisite quoting | [Set Up Multisite in Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_multisite_in_revenue_cloud_for_communications.htm&type=5) · [Manage Multisite in Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_manage_multisite_in_revenue_cloud_for_communications.htm&type=5) |
| Set up multi-subscriber quoting | [Set Up Multi-Subscribers in Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_multi_subscribers_in_revenue_cloud_for_communications.htm&type=5) |
| Create orders from quotes | [Set Up Order Creation From Quote in Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_order_creation_from_quote_in_communications_cloud_sales.htm&type=5) |
| Set up consumer sales | [Set Up Cart Management and Order Fulfillment for Consumer Sales](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_cart_management_and_order_fulfillment_for_consumer_sales.htm&type=5) |
| Connect order fulfilment | [Set Up Dynamic Revenue Orchestrator in Revenue Cloud for Communications](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_dynamic_revenue_orchestrator_for_communications_cloud.htm&type=5) |

### Revenue Cloud permissions

| Area | Article |
|---|---|
| All users | [Set Up Access for Revenue Cloud](https://help.salesforce.com/s/articleView?id=ind.create_profiles.htm&type=5) · [Assign Revenue Cloud Permission Sets to Your Users](https://help.salesforce.com/s/articleView?id=ind.revenue_cloud_permission_sets_table.htm&type=5) · [Assign Revenue Cloud Permission Sets to System Admin](https://help.salesforce.com/s/articleView?id=ind.admin_permission_sets.htm&type=5) |
| Product Catalog Management | [Product Catalog Management Editions and Permission Sets](https://help.salesforce.com/s/articleView?id=ind.product_catalog_product_catalog_management_permission_set_licenses.htm&type=5) |
| Product Configurator | [Product Configurator Permission Sets](https://help.salesforce.com/s/articleView?id=ind.product_configurator_product_configurator_permissions.htm&type=5) |
| Salesforce Pricing | [Salesforce Pricing Editions, Permission Sets, and Personas](https://help.salesforce.com/s/articleView?id=ind.pricing_permissions_salesforce_pricing.htm&type=5) |
| Transaction Management | [Personas and Permissions Sets for Transaction Management](https://help.salesforce.com/s/articleView?id=ind.qocal_permissions_for_quote_and_order_capture.htm&type=5) |
| Billing | [Assign Permissions to Access Billing Features](https://help.salesforce.com/s/articleView?id=ind.billing_permission_sets.htm&type=5) |
| Data model | [Explore the Revenue Cloud Data Model](https://help.salesforce.com/s/articleView?id=ind.data_model_overview.htm&type=5) |

### Dynamic Revenue Orchestrator (DRO)

| Topic | Article |
|---|---|
| Overview and limits | [Order Orchestration in Revenue Cloud](https://help.salesforce.com/s/articleView?id=ind.dro_dynamic_revenue_orchestrator.htm&type=5) · [Dynamic Revenue Orchestrator Limits](https://help.salesforce.com/s/articleView?id=ind.dro_dynamic_revenue_orchestrator_limits.htm&type=5) |
| Setup | [Dynamic Revenue Orchestrator Basic Setup](https://help.salesforce.com/s/articleView?id=ind.dro_basic_set_up.htm&type=5) · [Dynamic Revenue Orchestrator Advanced Setup](https://help.salesforce.com/s/articleView?id=ind.dro_advanced_setup.htm&type=5) |
| Access | [Permissions in Dynamic Revenue Orchestrator](https://help.salesforce.com/s/articleView?id=ind.dro_permissions_in_dynamic_revenue_orchestrator.htm&type=5) · [Permission Sets in Dynamic Revenue Orchestrator](https://help.salesforce.com/s/articleView?id=ind.dro_permission_sets_in_dynamic_revenue_orchestrator.htm&type=5) · [Provide Dynamic Revenue Orchestrator Access](https://help.salesforce.com/s/articleView?id=ind.dro_provide_user_access.htm&type=5) |
| Fulfilment user and queues | [Create Fulfillment Users for Order Orchestration](https://help.salesforce.com/s/articleView?id=ind.dro_add_a_fulfillment_user.htm&type=5) · [Create Queues for Dynamic Revenue Orchestrator](https://help.salesforce.com/s/articleView?id=ind.dro_create_queues.htm&type=5) |
| Design and run | [Design Your Order Orchestration](https://help.salesforce.com/s/articleView?id=ind.dro_design_time_orchestration.htm&type=5) · [Automate Order Submission to Dynamic Revenue Orchestrator](https://help.salesforce.com/s/articleView?id=ind.dro_order_submission_to_dro.htm&type=5) · [Submit Orders for Decomposition and Order Fulfillment](https://help.salesforce.com/s/articleView?id=ind.dro_run_time_administration.htm&type=5) |
| Integration role | [Dynamic Revenue Orchestrator as the Integration Orchestration Layer](https://help.salesforce.com/s/articleView?id=ind.rev_migration_architecture_integrations.htm&type=5) |

**[Doc]** Consult the Communications prerequisites and DRO setup page for the role-specific permission sets. DRO Admin User is required to enable DRO. For read-only users, general DRO guidance specifies the DRO Read Only permission set license and Dynamic Revenue Orchestrator Read Only permission set, rather than Fulfillment User. Do not infer price, entitlement quantity, or inclusion in a customer contract.

## Track A — Industries CPQ (managed package)

| Topic | Article |
|---|---|
| Set up CPQ and EPC | [Set Up Industries CPQ and Enterprise Product Catalog (EPC) in Communications Cloud](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_cpq_and_epc.htm&type=5) |
| Permission sets, all areas | [Permission Sets Reference](https://help.salesforce.com/s/articleView?id=ind.comms_t_permission_sets_reference_244038.htm&type=5) |
| Permission set licences | [Get Started with Permission Set Licenses](https://help.salesforce.com/s/articleView?id=ind.comms_get_started_with_psls.htm&type=5) · [Communications Cloud Permission Set Licenses](https://help.salesforce.com/s/articleView?id=ind.comms_t_communications_cloud_permission_set_licenses_244044.htm&type=5) · [View Your Purchased Permission Set Licenses](https://help.salesforce.com/s/articleView?id=ind.comms_view_your_purchased_psls.htm&type=5) · [Set Up Sandbox Environments for Permission Set Licenses](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_sandbox_environments_for_permission_set_licenses.htm&type=5) |
| Sample permission sets | [Communications Cloud Sample Permission Sets](https://help.salesforce.com/s/articleView?id=ind.comms_t_communications_cloud_sample_permission_sets_244238.htm&type=5) · [Communications Cloud Sample Permission Set Groups](https://help.salesforce.com/s/articleView?id=ind.comms_t_communications_cloud_sample_permission_set_groups_244106.htm&type=5) · [Clone and Customize Managed Permission Sets](https://help.salesforce.com/s/articleView?id=ind.comms_clone_and_customize_managed_permission_sets.htm&type=5) |
| Enterprise Sales Management | [Get Started with Enterprise Sales App (Managed Package)](https://help.salesforce.com/s/articleView?id=ind.comms_esm_get_started_enterprise_sales_app.htm&type=5) · [Configure Feature Permissions in Enterprise Sales Management (Managed Package)](https://help.salesforce.com/s/articleView?id=ind.comms_configure_feature_permissions_in_esm.htm&type=5) · [Business Processes for Enterprise Sales Management (Managed Package)](https://help.salesforce.com/s/articleView?id=ind.comms_t_business_processes_for_enterprise_salesmanagement_55139.htm&type=5) |
| Multi-site quotes and orders | [Multi-Site Quote and Order Capture for Industries CPQ](https://help.salesforce.com/s/articleView?id=ind.comms_multi_site_quote_and_order_capture.htm&type=5) |
| Use DRO with Industries CPQ | [Dynamic Revenue Orchestrator Integration in Industries CPQ](https://help.salesforce.com/s/articleView?id=ind.dynamic_revenue_orchestrator_integration_in_industries_cpq.htm&type=5) |

**[Doc]** Salesforce says purchased Communications, Media or Energy Cloud licenses provision permission set licenses automatically; customers who purchased before 17 May 2022 can continue using their existing managed-package licenses. Verify which mechanism a particular org uses; this does not remove the need for feature permissions.

## AI and agents

| Topic | Article |
|---|---|
| Agentforce for Enterprise Quoting | [Agentforce for Enterprise Quoting in Enterprise Sales Management (Managed Package)](https://help.salesforce.com/s/articleView?id=ind.comms_agentforce_for_enterprise_quoting_in_esm.htm&type=5) · [Set Up Agentforce for Enterprise Quoting in Enterprise Sales Management](https://help.salesforce.com/s/articleView?id=ind.comms_set_up_agentforce_for_enterprise_quoting_in_enterprise_sales_management.htm&type=5) |
| AIforce (formerly Headless 360) | [Welcome to AIforce](https://help.salesforce.com/s/articleView?id=platform.aif_welcome.htm&type=5) |
| Cost of third-party agents | [Billing Considerations for AIforce Agent Actions](https://help.salesforce.com/s/articleView?id=platform.aif_billing.htm&type=5) · [Flex Credits Billable Usage Types for Agent Actions](https://help.salesforce.com/s/articleView?id=platform.aif_flex_credits.htm&type=5) |
| Register third-party agents | [Prepare Your Org for the Headless Toolkit App](https://help.salesforce.com/s/articleView?id=platform.headless_toolkit_app_org_prep.htm&type=5) |

**[Doc]** Headless Toolkit prerequisites: production requires Flex Credits/Digital Wallet and an active contract; Developer Edition and sandboxes are exempt from that requirement. Enable Data 360, assign Manage Headless Toolkit to admins, and activate the hosted MCP services. Registration and agent scopes do not override the user's permissions. See [Prepare Your Org for the Headless Toolkit App](https://help.salesforce.com/s/articleView?id=platform.headless_toolkit_app_org_prep.htm&type=5). Agent Tracing is Beta. For Salesforce in Claude GA, see [Set Up Salesforce in Claude](https://help.salesforce.com/s/articleView?id=platform.set_up_salesforce_in_claude.htm&type=5); a direct Claude Team or Enterprise subscription, Salesforce-side setup and applicable product entitlements are separate prerequisites.

## How to maintain this page

1. Find the article with the Salesforce Docs connector. Do not write an article ID from memory.
2. Add its ID, title, release, evidence and date to [`help-links.tsv`](help-links.tsv).
   Evidence values: `read` (full article body retrieved), `search` (body excerpt from the connector or an official Salesforce page indexed in search; same article ID), `listed` (link/title only, even when a related article corroborates the feature). A listed URL or successful offline link check does not establish GA, licence eligibility or actual org access. Do not promote an article to read merely because its URL returns an HTML loading shell. Record `n/a` release for unversioned KB articles. Distinguish GA, Beta, roadmap and org-specific entitlement independently of evidence level.
3. Add the link here and run `python3 scripts/check_views.py`.
