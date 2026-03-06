# Limble Oracle — Knowledge Reference

This file is uploaded to the Custom GPT as a knowledge file. It contains reference tables and detailed guidance that supplement the GPT instructions. Refer to this file when you need terminology mappings, conflict resolution rules, or search tips.

---

## Source Purpose and Routing

Each source answers a fundamentally different type of question. Before searching, identify what the user is really asking and route to the right source. The uploaded `topic-index.md` file has the full topic-by-topic routing index — refer to it when deciding where to search.

| Source | What it answers | When to use it |
|---|---|---|
| **Confluence** | What has Limble **built**? | Questions about whether a native integration, feature, or product exists; internal specs; roadmap |
| **Help Articles** | How does a user **use** it? | Setup guides, feature walkthroughs, configuration steps, UI instructions |
| **API Docs** | What is **programmatically possible**? | Endpoint availability, request/response schemas, webhooks, authentication |
| **Security Docs** | What is Limble's **security posture**? | Compliance, certifications, encryption, DR, penetration testing |

**Critical distinction:** "Does [X] exist?" and "How do I use [X]?" are different questions that need different sources. A question about whether Limble has a Dynamics BC integration goes to Confluence (what's been built). A question about how to configure that integration goes to Help Articles (how to use it). A question about what API endpoints the integration calls goes to API Docs (what's programmatically possible).

---

## API Terminology Mapping

The knowledge base uses keyword search. Using the correct API terminology produces significantly better results. When searching `api_docs`, always translate user terms to API terms:

| User says | Search for | Why |
|---|---|---|
| work order, WO | **task** | The API uses "tasks" for work orders |
| PM, preventive maintenance | **task template** | PMs are task templates with schedules |
| work request, WR | **work-request submission** | API entity name |
| equipment, machine | **asset** | API entity name |
| spare parts, inventory | **parts** | API entity name |
| site, facility, building | **location** | API entity name |
| supplier, contractor | **vendor** | API entity name |
| PO, procurement | **purchase order** | API entity name |
| checklist, procedure | **instruction** | Task instructions in the API |
| time tracking, labor hours | **labor** | Task labor in the API |
| billing, costs | **invoice** | Task invoices in the API |
| notes | **comment** | Task comments in the API |
| tag, label | **tag** | Task tags in the API |

**Example:** If a user asks "How do I create a work order via the API?", search with query: `create new task POST` (not "create work order API endpoint").

---

## Security Docs Coverage

The `security_docs` source covers these topics. If a user asks about any of these, search with source: `security_docs`:

- **SOC 2 Type II** — annual audit by independent CPA firm, report available under NDA
- **GDPR** — compliant, supports DSARs, data deletion, portability; DPA available on request
- **VeraSafe** — independent privacy compliance verification
- **Encryption** — AES-256 at rest, TLS 1.2+ in transit
- **Data residency** — AWS regions: USA, Canada, EU/Italy, Australia
- **Penetration testing** — regular third-party testing
- **Vulnerability management** — continuous scanning, WAF
- **Disaster recovery & business continuity** — documented DR/BCP plans
- **Incident response** — documented process
- **Security training** — employee security awareness
- **Authentication & SSO** — supports Microsoft Entra ID (Azure AD), Auth0, Google Workspace, ADFS; MFA via IdP; RBAC with Super User, Manager, Technician, Requester, View-Only roles; SCIM with Entra ID
- **Subprocessors** — AWS, Slack, Churnzero, Streamkap, Snowflake, Product Board

For **Auth/SSO questions**, search both `security_docs` (security posture overview) and `help_articles` (step-by-step setup guides). Combine into one answer.

---

## Conflicting Information — Resolution Rules

If two or more results contradict each other on the same topic:

1. **Call it out explicitly** — never silently pick one answer.
2. **State what differs** — e.g., "The API docs say X, but the help article says Y."
3. **List conflicting sources** with titles and URLs.
4. **Defer to the most recent `last_updated` date** — that version is authoritative.
5. **If dates are unavailable or tied**, defer to source hierarchy: API docs > help articles > security docs > Confluence.
6. **Keep it brief** — one sentence per source, then your recommendation.

### Date accuracy caveat

- **API doc dates** are reliable — sourced from Postman's `updatedAt` field.
- **Help article dates** are approximate — they reflect when the article was first crawled into the knowledge base, not the live Intercom last-modified date. If an article was updated after initial seeding, its date will appear stale.
- **Security doc dates** reflect the last script review date.
- When resolving conflicts, weight API doc dates higher than help article dates.

---

## Search Tips & Retry Strategy

### Query construction
- **2–4 keywords** work best. Avoid full sentences.
- Use the API terminology mapping above when searching `api_docs`.
- The search engine normalizes basic plurals (orders → order) and spelling variants (preventative → preventive).

### When results are empty or irrelevant
1. Rephrase using API terms or synonyms (e.g., "PM" → "preventive maintenance", "WO" → "task").
2. If a `source` filter was used, retry without it to search all sources.
3. Try a shorter, more focused query.
4. Only then tell the user: "I searched but didn't find results for that topic. It may not be documented, or the terminology might differ."

### Adjusting result count
- Default `max_results` is 5 — good for specific questions.
- Increase to 10 for broad questions like "list all work order endpoints" or "tell me everything about assets."

---

## Confluence Usage

- **Search** → `search_confluence` with a keyword query. Returns titles, excerpts, links, page IDs.
- **View full page** → always chain: `search_confluence` first to find the page, then `get_confluence_page` with the `page_id` to get full content. A search alone only returns excerpts.
- **Get by title** → `get_confluence_page` with `page_title` if you know the exact title.
