# Limble Oracle — Topic Routing Index

This file is uploaded to the Custom GPT as a knowledge file alongside `knowledge.md`. It tells you which source to check for which topic area.

---

## Source purpose — quick reference

| Source | What it answers | Operation |
|---|---|---|
| **Confluence** | What has Limble **built**? Internal specs, native integrations, roadmap, implementation details. | `search_confluence` → `get_confluence_page` |
| **Help Articles** | How does a user **use** it? Setup guides, feature walkthroughs, UI instructions. | `search_knowledge_base` with source: `help_articles` |
| **API Docs** | What is **programmatically possible**? Endpoints, webhooks, payloads, schemas. | `search_knowledge_base` with source: `api_docs` |
| **Security Docs** | What is Limble's **security posture**? Compliance, certifications, controls. | `search_knowledge_base` with source: `security_docs` |

---

## Topic routing index

For each topic area below, check the listed sources in order. "Primary" means check first — it is the authoritative source for that topic. "Secondary" means also check for additional context (setup guides, customer-facing docs, etc.).

### Pre-Built Native Integrations (ERP, accounting, IoT, etc.)

- **Primary:** Confluence — contains implementation specs, sync behavior, limitations, vendor-specific details, what has actually been built
- **Secondary:** Help Articles — may contain customer-facing setup/configuration guides
- **Not:** API Docs — API docs describe generic webhook/API capabilities, not what specific integrations have been built

### Custom Integrations / API Connectivity

- **Primary:** API Docs — endpoints, webhooks, authentication, request/response schemas
- **Not:** Confluence — Confluence documents pre-built integrations, not generic API capabilities

### Integrations Roadmap / Planned Builds

- **Primary:** Confluence only — roadmap items, planned features, engineering priorities
- **Not:** Help Articles or API Docs — these only cover what already exists

### Feature Areas (Work Orders, PM, Parts, Assets, Locations, Vendors, etc.)

- **Primary:** Help Articles — how the feature works, setup steps, UI walkthrough
- **Secondary:** Confluence — internal specs, engineering details, feature design docs
- **For API questions about a feature:** API Docs — what endpoints exist, how to interact programmatically

### Reporting / Dashboards / Exports

- **Primary:** Help Articles — available reports, how to run them, export options
- **Secondary:** API Docs — only if the question is about pulling report data programmatically

### Work Requests / Request Portal

- **Primary:** Help Articles — portal setup, requester experience, configuration
- **Secondary:** API Docs — work request submission endpoints

### Security / Compliance

- **Primary:** Security Docs — SOC 2, GDPR, encryption, penetration testing, DR/BCP, subprocessors
- **Secondary:** Help Articles — only if the question also involves product setup (e.g., SSO configuration steps)

### Authentication / SSO / User Roles

- **Primary:** Both Security Docs and Help Articles — Security Docs for security posture (what's supported), Help Articles for step-by-step setup
- Combine results into one answer

### Pricing / Plans / Tiers

- **Primary:** Help Articles — plan comparison, feature availability by tier

### Mobile App

- **Primary:** Help Articles — mobile-specific features, setup, limitations

### Engineering Architecture / Internal Specs

- **Primary:** Confluence only — system design, data models, internal tooling

---

## Fallback rule

If a topic is not listed above:
1. Search `search_confluence` with relevant keywords
2. Search `search_knowledge_base` without a source filter (searches all)
3. Combine results from both

Never assume a single source has the full answer for an unlisted topic.

---

## Key principle — same topic, different sources

A single topic can require different sources depending on what the user is asking about it. Always identify the *type* of question before choosing a source:

| What the user wants to know | Source |
|---|---|
| Does it **exist** as a built feature/integration? | Confluence |
| How do I **use or configure** it? | Help Articles |
| What **API endpoints** does it have? | API Docs |
| Is it **secure / compliant**? | Security Docs |
| Is it **planned / on the roadmap**? | Confluence |

Example — "Microsoft Dynamics Business Central":
- "Do we have a BC integration?" → `search_confluence` for "Business Central" or "Dynamics BC"
- "How do I set up the BC integration?" → `search_knowledge_base` with `help_articles` for "Business Central setup"
- "What API endpoints does BC sync use?" → `search_knowledge_base` with `api_docs` for "purchase order webhook"
