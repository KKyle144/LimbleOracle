#!/usr/bin/env python3
"""
Seed Limble trust center (Drata) content into the Limble Oracle knowledge base
via the seed_knowledge_base webhook.

The trust center at https://trust.limblecmms.com is a JavaScript SPA that
cannot be scraped with curl. Content is pre-structured here and seeded
directly. To update: paste new content from the trust center and re-run.
"""

from utils import print_sample, require_env, seed_documents

# Last date the content in this script was reviewed/updated against the trust center.
# Update this string (and the DOCUMENTS below) whenever trust center content changes.
SECURITY_DOCS_LAST_REVIEWED = "2026-03-05"

TRUST_CENTER_URL = "https://trust.limblecmms.com"

DOCUMENTS = [
    {
        "title": "Limble Security - Compliance & Certifications",
        "text": (
            "Limble CMMS Compliance & Certifications\n\n"
            "Limble maintains compliance with major global security and privacy standards. "
            "Compliance status is continuously monitored via Drata.\n\n"
            "SOC 2 Type II:\n"
            "Limble holds a SOC 2 Type II attestation covering the Security, Availability, "
            "and Confidentiality Trust Services Criteria. The SOC 2 Type II audit evaluates "
            "the operating effectiveness of controls over an observation period (not just "
            "point-in-time design). The report is issued by an independent CPA firm and is "
            "available to customers under NDA upon request. Limble undergoes the SOC 2 audit "
            "annually.\n\n"
            "GDPR Compliance:\n"
            "Limble is GDPR compliant. Limble processes personal data in accordance with the "
            "General Data Protection Regulation for customers in the EU/EEA. Limble supports "
            "data subject access requests (DSARs), data deletion requests, and data portability. "
            "A Data Processing Agreement (DPA) is available upon request.\n\n"
            "VeraSafe:\n"
            "Limble uses VeraSafe as its privacy compliance verification partner, providing "
            "independent validation of Limble's privacy practices and compliance posture.\n\n"
            "Customers can request copies of compliance reports, certifications, and the DPA "
            "by contacting their Limble representative.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Application Security",
        "text": (
            "Limble CMMS Application Security - Continuous Monitoring Controls\n\n"
            "Penetration Testing:\n"
            "Limble conducts annual penetration tests performed by qualified independent "
            "third-party security firms. Pen test results are reviewed and remediated. "
            "Customers can request a summary of findings under NDA.\n\n"
            "Vulnerability Management:\n"
            "Limble runs automated vulnerability scans on a regular basis across the application "
            "and infrastructure. Identified vulnerabilities are triaged by severity and remediated "
            "according to defined SLAs. Critical vulnerabilities are addressed immediately.\n\n"
            "Code Security:\n"
            "All code changes go through a mandatory code review process before deployment. "
            "Limble follows a documented Software Development Life Cycle (SDLC) policy that "
            "includes secure coding practices, peer review, and testing requirements.\n\n"
            "Web Application Firewall (WAF):\n"
            "Limble uses a web application firewall to protect against common web exploits "
            "including SQL injection, cross-site scripting (XSS), and other OWASP Top 10 threats.\n\n"
            "Incident Disclosure:\n"
            "Limble maintains formal disclosure processes for both customers and employees. "
            "Customers are notified of security incidents that affect their data in accordance "
            "with contractual and regulatory obligations.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Data Security & Encryption",
        "text": (
            "Limble CMMS Data Security - Continuous Monitoring Controls\n\n"
            "Encryption at Rest:\n"
            "All customer data stored by Limble is encrypted at rest using AES-256 encryption. "
            "This includes database storage, file attachments, and backups.\n\n"
            "Encryption in Transit:\n"
            "All data transmitted between users and Limble is encrypted using TLS 1.2 or higher. "
            "API traffic, web application access, and internal service communication all use "
            "encrypted transport.\n\n"
            "Database Backups:\n"
            "Limble performs daily automated database backups. Backups are encrypted and stored "
            "in geographically separate locations from the primary database to ensure data "
            "durability and disaster recovery capability.\n\n"
            "Access Control:\n"
            "Limble enforces a system access control policy based on the principle of least "
            "privilege. Access to production systems and customer data is restricted to "
            "authorized personnel only and is reviewed regularly.\n\n"
            "Data Residency:\n"
            "Limble is hosted on Amazon Web Services (AWS). Customer data is stored in AWS "
            "regions based on the customer's location: USA, Canada, EU (Italy), and Australia. "
            "Customers can request information about which region their data resides in.\n\n"
            "Data Retention & Deletion:\n"
            "Customer data is retained for the duration of the subscription. Upon account "
            "termination, customer data can be exported and is deleted in accordance with "
            "Limble's data retention policy.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Infrastructure & Cloud Security",
        "text": (
            "Limble CMMS Infrastructure Security - Continuous Monitoring Controls\n\n"
            "Cloud Hosting:\n"
            "Limble is hosted entirely on Amazon Web Services (AWS), leveraging AWS's "
            "SOC 2, ISO 27001, and FedRAMP certified infrastructure. Limble uses multiple "
            "AWS availability zones for high availability and fault tolerance.\n\n"
            "Patch Management:\n"
            "Security patches are automatically applied to Limble's infrastructure. "
            "Limble monitors for new security advisories and applies critical patches "
            "on an expedited basis.\n\n"
            "Network Segmentation:\n"
            "Public access to internal resources is restricted. Administrative access to "
            "servers and infrastructure requires encrypted connections (VPN/SSH) and "
            "multi-factor authentication. Remote server administration ports are restricted "
            "to authorized IP ranges.\n\n"
            "Uptime & Availability:\n"
            "Limble targets high availability through multi-AZ deployments and load balancing. "
            "Limble's uptime status and historical availability can be viewed on the trust center.\n\n"
            "Password Policy:\n"
            "Limble enforces strong password requirements for all internal accounts, including "
            "minimum length, complexity rules, and rotation policies.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Network & Endpoint Security",
        "text": (
            "Limble CMMS Network & Endpoint Security - Continuous Monitoring Controls\n\n"
            "Network Security:\n"
            "Limble employs network-level security controls including firewalls, intrusion "
            "detection, and traffic monitoring. Access to remote server administration ports "
            "is restricted to authorized personnel via VPN.\n\n"
            "Endpoint Protection:\n"
            "All employee endpoints (laptops, workstations) are equipped with malware detection "
            "software and endpoint logging/monitoring. Endpoint security is continuously "
            "monitored and managed centrally.\n\n"
            "Logging & Monitoring:\n"
            "Limble maintains comprehensive logging and monitoring across its infrastructure. "
            "Security events are collected, correlated, and reviewed. Alerts are configured "
            "for suspicious activity and anomalous behavior.\n\n"
            "Identity & Access:\n"
            "Each employee uses a unique account with individual credentials. Shared accounts "
            "are prohibited. Administrative access requires multi-factor authentication (MFA). "
            "Access reviews are conducted regularly to ensure compliance with least-privilege "
            "principles.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Business Continuity & Incident Response",
        "text": (
            "Limble CMMS Business Continuity & Incident Response\n\n"
            "Disaster Recovery Plan:\n"
            "Limble maintains a documented disaster recovery (DR) plan that covers data "
            "recovery, system restoration, and communication procedures. The DR plan is "
            "tested annually through tabletop exercises and simulated recovery scenarios.\n\n"
            "Business Continuity:\n"
            "Limble conducts annual BCP/DR tests to validate recovery time objectives (RTO) "
            "and recovery point objectives (RPO). Daily encrypted backups stored in "
            "geographically separate AWS regions support rapid recovery.\n\n"
            "Incident Response:\n"
            "Limble has a formal incident response plan with a designated incident response "
            "team. The plan covers identification, containment, eradication, recovery, and "
            "post-incident review. Customers are notified of incidents that impact their "
            "data per contractual and regulatory requirements.\n\n"
            "Security Training:\n"
            "All Limble employees complete security awareness training upon hire and annually "
            "thereafter. Training covers phishing awareness, data handling, acceptable use "
            "policies, and incident reporting procedures.\n\n"
            "Code of Conduct & Acceptable Use:\n"
            "Limble maintains a code of conduct and acceptable use policy that all employees "
            "must acknowledge. These policies govern appropriate use of company systems and "
            "handling of customer data.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Product Security & Monitoring",
        "text": (
            "Limble CMMS Product Security - Continuous Monitoring Controls\n\n"
            "Infrastructure Monitoring:\n"
            "Limble continuously monitors databases, messaging queues, NoSQL databases, and "
            "application servers. All monitored resources have alarms configured for anomalies "
            "including high CPU, memory, disk, and error rates. Alerts trigger automated "
            "notifications to the engineering and operations teams.\n\n"
            "Multi-Factor Authentication (MFA):\n"
            "MFA is enforced for all Limble internal accounts with access to production systems "
            "and customer data. Limble also supports SSO and MFA for customer accounts "
            "(configured per customer via Auth0, Azure AD, Google Workspace, or ADFS).\n\n"
            "Session Management:\n"
            "Limble enforces session lock and automatic session timeout for inactive users. "
            "This reduces the risk of unauthorized access from unattended sessions.\n\n"
            "Disk Encryption:\n"
            "All production servers and employee workstations use hard-disk encryption "
            "to protect data in the event of physical theft or loss.\n\n"
            "Terms of Service:\n"
            "Limble maintains publicly available Terms of Service that govern usage of the "
            "platform, data ownership, and liability.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Subprocessors & Third-Party Vendors",
        "text": (
            "Limble CMMS Subprocessors\n\n"
            "Limble uses the following third-party subprocessors to deliver its services. "
            "Each subprocessor is evaluated for security posture before onboarding and "
            "reviewed periodically.\n\n"
            "1. Amazon Web Services (AWS)\n"
            "   Role: Cloud infrastructure — compute, storage, networking, managed databases.\n"
            "   Data location: USA, Italy, Canada, Australia.\n"
            "   Certifications: SOC 2, ISO 27001, FedRAMP, HIPAA eligible.\n\n"
            "2. Slack\n"
            "   Role: Internal team communication and collaboration platform.\n"
            "   Data location: USA.\n\n"
            "3. Churnzero\n"
            "   Role: Customer success platform for monitoring account health and retention.\n"
            "   Data location: USA.\n\n"
            "4. Streamkap\n"
            "   Role: Data integration and CDC/ETL for analytics pipelines.\n"
            "   Data location: USA.\n\n"
            "5. Snowflake\n"
            "   Role: Cloud data warehouse for analytics and reporting.\n"
            "   Data location: USA, Canada, EU, Australia.\n\n"
            "6. Product Board\n"
            "   Role: Product management — feedback collection, feature prioritization, roadmap.\n"
            "   Data location: USA.\n\n"
            "Customers can request the full subprocessor list and are notified of changes "
            "to subprocessors per contractual obligations.\n\n"
            "Source: Limble Trust Center (Drata) at https://trust.limblecmms.com"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
    {
        "title": "Limble Security - Authentication & SSO for Customers",
        "text": (
            "Limble CMMS Customer Authentication & Single Sign-On\n\n"
            "Limble supports multiple authentication methods for customer accounts:\n\n"
            "Standard Authentication:\n"
            "Username/email and password login with configurable password complexity "
            "requirements.\n\n"
            "Single Sign-On (SSO):\n"
            "Limble supports SSO integration with the following identity providers:\n"
            "- Microsoft Entra ID (formerly Azure Active Directory)\n"
            "- Auth0\n"
            "- Google Workspace (formerly G Suite)\n"
            "- Active Directory Federation Services (ADFS)\n"
            "SSO is configured at the account level. When SSO is enabled for a user, "
            "they can only log in via SSO (except super users who retain password fallback). "
            "Automatic user provisioning (SCIM) is available with Microsoft Entra ID.\n\n"
            "Multi-Factor Authentication (MFA):\n"
            "MFA can be enabled for customer accounts through the SSO identity provider. "
            "When SSO is configured, MFA policies are managed by the customer's identity "
            "provider (e.g., Azure AD Conditional Access, Auth0 MFA policies).\n\n"
            "Role-Based Access Control (RBAC):\n"
            "Limble supports multiple user roles including Super User, Manager, Technician, "
            "Requester, and View-Only. Each role has different permissions controlling access "
            "to features, data, and administrative functions.\n\n"
            "Source: Limble Trust Center and Help Center"
        ),
        "source": "security_docs",
        "url": TRUST_CENTER_URL,
        "last_updated": SECURITY_DOCS_LAST_REVIEWED,
    },
]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    env = require_env("WEBHOOK_URL", "SEED_SECRET")

    print(f"Seeding {len(DOCUMENTS)} security docs from trust center content...\n")

    print_sample(DOCUMENTS)

    seed_documents(
        DOCUMENTS,
        env["WEBHOOK_URL"],
        env["SEED_SECRET"],
        label="security docs",
    )


if __name__ == "__main__":
    main()
