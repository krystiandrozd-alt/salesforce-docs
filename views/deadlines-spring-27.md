# Spring '27 — Dates and Integration Deadlines

What to plan for before and during the Spring '27 upgrade, with a focus on integrations. Checked on 2026-12-30.

Markers: **[Doc]** is stated on the linked page. **[Inference]** is Enxoo interpretation. Help links are checked offline against [`help-links.tsv`](help-links.tsv). Links to `salesforce.com` and `admin.salesforce.com` are not checked by the script.

> The Spring '27 release notes are published as a preview, but their text could not be read when this page was written. This page therefore does not cover new Spring '27 features for Communications or Revenue Cloud. The deadlines come from the Winter '27 [Release Updates](https://help.salesforce.com/s/articleView?id=release-notes.rn_ru.htm&release=264.0.0&type=5) page. Salesforce sometimes postpones them, so check Setup > Release Updates in each org.

## Release calendar

| Date | Event | Source |
|---|---|---|
| 2027-01-07, before 6 p.m. PT | Last moment to refresh a sandbox to get the preview | [Admin Release Countdown](https://admin.salesforce.com/blog/2026/admin-release-countdown-get-ready-for-spring-27) |
| 2027-01-08 | Sandbox preview starts | [Admin Release Countdown](https://admin.salesforce.com/blog/2026/admin-release-countdown-get-ready-for-spring-27) |
| 2027-01-15, 02-05, 02-20 | Production upgrades, depending on the instance | [Admin Release Countdown](https://admin.salesforce.com/blog/2026/admin-release-countdown-get-ready-for-spring-27) |

## Integration and login deadlines

| Enforced | Change | What to do | Source |
|---|---|---|---|
| Already in force (Winter '27) | SOAP API `login()` needs the Use Any API Auth user permission | Assign the permission to integration users that still need it | [Use Any API Auth Permission](https://help.salesforce.com/s/articleView?id=release-notes.rn_api_soap_login.htm&release=264.0.0&type=5) |
| Already in force (2026-11-30) | OAuth device flow works only for local external client apps | Move device-flow apps to external client apps | [OAuth 2.0 Device Flow](https://help.salesforce.com/s/articleView?id=release-notes.rn_security_oauth_device.htm&release=264.0.0&type=5) |
| January 2027 in production, phased | API traffic that uses an incorrect instanced URL loses support | Use the org's My Domain login URL | [Instanced URLs in API Traffic](https://help.salesforce.com/s/articleView?id=release-notes.rn_update_instanced_urls_in_api_traffic.htm&release=264.0.0&type=5) |
| 2027-01-07 sandbox, 2027-02-04 production | Direct login blocked for single sign-on users without MFA registered in Salesforce | Register an MFA method for users who need direct login | [Block Direct Login](https://help.salesforce.com/s/articleView?id=release-notes.rn_security_block_direct_login.htm&release=264.0.0&type=5) |
| 2027-02-20 | OAuth 2.0 username-password flow ends for connected apps | Web-server flow or client credentials flow | [Username-Password Flow Retirement](https://help.salesforce.com/s/articleView?id=release-notes.rn_security_oauth_unpw.htm&release=264.0.0&type=5) |
| 2027-02-20 | OAuth user-agent and hybrid user-agent flows end | Web-server flow with PKCE | [User-Agent Flow Retirement](https://help.salesforce.com/s/articleView?id=release-notes.rn_security_oauth_useragent.htm&release=264.0.0&type=5) |
| Spring '27 | Salesforce to Salesforce retired | Partner Cloud, Data Cloud One, MuleSoft Anypoint or MuleSoft for Flow | [Salesforce to Salesforce Retirement](https://help.salesforce.com/s/articleView?id=release-notes.rn_sales_salesforce_to_salesforce_retiring_ru.htm&release=264.0.0&type=5) |
| Spring '27 | Password and OAuth 2.0 authentication end for the Salesforce Connect cross-org adapter | Named credentials | [Cross-Org Adapter Authentication](https://help.salesforce.com/s/articleView?id=release-notes.rn_sf_connect_xorg_legacy_auth_retiring_ru.htm&release=264.0.0&type=5) |
| Spring '27 | Platform event Apex triggers roll back when they throw an unhandled exception | Test event-driven integrations for partial writes | [Platform Event Trigger Rollback](https://help.salesforce.com/s/articleView?id=release-notes.rn_roll_back_platform_event_trigger_transactions_on_unhandled_exceptions.htm&release=264.0.0&type=5) |
| Summer '27 | Support for connected apps ends. They keep working, without bug fixes | Migrate to external client apps | [Migrate Connected Apps](https://help.salesforce.com/s/articleView?id=release-notes.rn_security_migrate_all_connected_apps.htm&release=264.0.0&type=5) |
| Summer '27 | SOAP API `login()` ends in versions 31.0 to 64.0 | **[Inference]** Move to an OAuth flow | [SOAP login() Retirement](https://help.salesforce.com/s/articleView?id=release-notes.rn_api_soap_login_retirement.htm&release=264.0.0&type=5) |
| Summer '27 | Optimised Configuration API for Product Configurator | Run the test in a sandbox first | [Optimize Performance for Revenue Management](https://help.salesforce.com/s/articleView?id=release-notes.rn_product_configurator_optimize_performance.htm&release=264.0.0&type=5) |

## What this means for telco work

- **[Inference]** Older BSS/OSS and middleware connections that log in with a password through a connected app carry the highest risk. List them per client before 2027-02-20.
- **[Inference]** New integration designs should start from external client apps, not connected apps.
