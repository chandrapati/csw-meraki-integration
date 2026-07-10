# Cisco Secure Workload ← Cisco Meraki Integration Guide

![Visitors](https://visitor-badge.laobi.icu/badge?page_id=chandrapati.csw-meraki-integration&left_text=visitors)
[![GitHub stars](https://img.shields.io/github/stars/chandrapati/csw-meraki-integration?style=social)](https://github.com/chandrapati/csw-meraki-integration/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/chandrapati/csw-meraki-integration?style=social)](https://github.com/chandrapati/csw-meraki-integration/network/members)
[![Last commit](https://img.shields.io/github/last-commit/chandrapati/csw-meraki-integration)](https://github.com/chandrapati/csw-meraki-integration/commits/main)

A step-by-step, **beginner-friendly** integration guide for **Cisco Meraki MX** + **Cisco Secure Workload (CSW)** — using the **Meraki connector**, an **agentless NetFlow v9 collector** that runs as a Docker container on a **Secure Workload Ingest appliance**, to give you east-west/north-south **flow visibility** for workloads that **can't run a CSW agent**.

[![Cisco Secure Workload](https://img.shields.io/badge/Cisco-Secure%20Workload-00205B?logo=cisco&logoColor=white)](https://www.cisco.com/go/secureworkload)
[![Cisco Meraki](https://img.shields.io/badge/Cisco-Meraki%20MX-0AA34F?logo=cisco&logoColor=white)](https://documentation.meraki.com/MX)
[![NetFlow](https://img.shields.io/badge/NetFlow-v9%20%C2%B7%20UDP%2F4729-5B8A00)](https://www.rfc-editor.org/rfc/rfc3954)
[![Integration](https://img.shields.io/badge/Integration-Ingest%20Connector-007BC7)](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html)

> **⚠ Disclaimer:** This is a **community reference guide** prepared by Cisco Solutions Engineering — not an official Cisco product document. Always refer to the [official Cisco Secure Workload documentation](https://www.cisco.com/c/en/us/support/security/tetration/series.html) and the [Compatibility Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html) for authoritative, up-to-date guidance.

---

## What This Covers

| Area | Detail |
|---|---|
| **Integration type** | Ingest connector (Meraki) — Docker container on a Secure Workload **Ingest appliance** |
| **Data imported** | **NetFlow v9** flow records from Meraki **MX** appliances (and wireless APs) |
| **Produces** | **Forward + reverse** flow observations reported to CSW as a "Meraki agent" |
| **Transport** | **UDP/4729** (default, configurable) Meraki MX → connector; TLS connector → cluster |
| **Enforcement** | ❌ None — flow feed only; no push back to Meraki |
| **Visibility** | ✅ Agentless east-west/north-south flow visibility → ADM / policy discovery |
| **Metadata** | ❌ No process info, no interface info, no labels/inventory |
| **VRF** | ⚠️ **One connector = one VRF** (set via Agent Remote VRF config) |
| **Limits** | **1** per Ingest appliance · **10** per tenant · **100** per cluster |
| **Verified against** | CSW 4.x on-prem and SaaS; Meraki MX with NetFlow v9 reporting |

---

## Quick Start

### Prerequisites
- CSW **4.x** with a deployed **Secure Workload Ingest appliance** and Site Admin / Root Scope Owner rights
- A **Meraki MX** (or supported wireless AP) with **NetFlow reporting** and Dashboard access
- Firewall: **UDP/4729** (default) from each Meraki MX → the connector IP on the Ingest appliance
- Ingest-appliance capacity (**1 Meraki connector per appliance**)

### Steps (summary)
1. `Manage → Connectors → Meraki` → **Enable** on the chosen Ingest appliance; note the listening port (default **UDP/4729**).
2. `Manage → Agents → Configuration → Agent Remote VRF Configurations → Create Config` → set **VRF + connector subnet + source port range** (one connector = one VRF).
3. **Meraki Dashboard:** enable **NetFlow**, set **collector IP + port** to the connector's IP:port, **Save**.
4. Confirm NetFlow packets arrive on the port, then check **Flow Search** in CSW.
5. Use the flows to drive **ADM / policy discovery** for the MX-covered workloads.

### Verify
```bash
# On the Ingest appliance (or same segment) — confirm NetFlow v9 is arriving:
./examples/verify-netflow.sh 4729    # pass a custom port if you changed the default
```
In CSW: `Investigate → Flow Search` → filter to the Meraki VRF/subnet and confirm forward + reverse conversations.

See the [full step-by-step guide](CSW-Meraki-Integration-Guide.md) or [open the HTML version](CSW-Meraki-Integration-Guide.html).

---

## Architecture Diagram

![CSW and Cisco Meraki Integration Architecture](csw-meraki-architecture.png)

*Meraki MX appliances export NetFlow v9 to the Meraki connector — a Docker container on a Secure Workload Ingest appliance listening on UDP/4729. The connector decapsulates the records and reports forward + reverse flow observations to CSW as a "Meraki agent" for flow visibility and policy discovery. One-way telemetry — no enforcement back to Meraki.*

---

## Flow Detail — Quick Reference

Meraki NetFlow records are **bidirectional**, so each record yields **two** flows:

| Flow | Key fields (NetFlow/IPFIX element IDs) |
|---|---|
| **Forward** | protocol (4), srcIP (8), srcPort (7), dstIP (12), dstPort (11), bytes `octetDeltaCount` (1), packets `packetDeltaCount` (2) |
| **Reverse** | same 5-tuple reversed; bytes `postOctetDeltaCount` (23), packets `postPacketDeltaCount` (24) |

> **Important:** Meraki connector supports **NetFlow v9 only**, reports **flows only** (no process/interface info, no enforcement, no labels), and each connector serves **one VRF**. Flow start time is set at **record receipt** — keep the Ingest appliance **NTP**-synced.

---

## Files in This Repo

| File | Description |
|---|---|
| [`README.md`](README.md) | This file — quick start and overview |
| [`CSW-Meraki-Integration-Guide.md`](CSW-Meraki-Integration-Guide.md) | Full step-by-step guide (Markdown source) |
| [`CSW-Meraki-Integration-Guide.html`](CSW-Meraki-Integration-Guide.html) | Styled HTML — open in a browser |
| [`csw-meraki-architecture.png`](csw-meraki-architecture.png) | Architecture diagram |
| [`make_architecture.py`](make_architecture.py) | Regenerate the architecture diagram (requires matplotlib) |
| [`build.sh`](build.sh) | Regenerate HTML/PDF from Markdown (requires pandoc + Chrome) |
| [`examples/meraki-netflow-setup-reference.md`](examples/meraki-netflow-setup-reference.md) | Meraki NetFlow enablement + Agent Remote VRF config reference |
| [`examples/verify-netflow.sh`](examples/verify-netflow.sh) | Script to confirm NetFlow v9 is arriving on the connector port |
| [`docs/CUSTOMER-HANDOFF.md`](docs/CUSTOMER-HANDOFF.md) | Checklist to hand to the customer's network / Meraki team |
| [`docs/00-official-references.md`](docs/00-official-references.md) | Authoritative Cisco + Meraki/NetFlow doc links |

---

## Video References

> There is currently **no dedicated CSW + Meraki video**. The videos below cover the same **connector / flow-ingestion** pattern and how flows drive ADM and policy. See the guide's [§12](CSW-Meraki-Integration-Guide.md#12-video-references).

| Video | Why it's relevant |
|---|---|
| [Connector Overview](https://youtu.be/H6QxuouzeC8) | What connectors do and how they feed telemetry into CSW |
| [Cisco Secure Workload: ADM](https://www.youtube.com/watch?v=3KBmanCNm4U) | How observed flows become dependency maps and policy |
| [Cisco Secure Workload: Labels](https://www.youtube.com/watch?v=NLoZq0wiTU8) | How context turns flows into readable policy |
| [CSW-User-Education library](https://github.com/chandrapati/CSW-User-Education) | Full curated CSW learning path |

---

## Step-by-Step Guides

Hands-on integration and deployment guides — follow these top to bottom to build out a deployment:

| Guide | Description | Best for |
|-------|-------------|---------|
| [Agent Installation](https://github.com/chandrapati/CSW-Agent-Installation-Guide) | Deploy CSW agents on Linux / Windows / cloud | Day-1 sensor deployment |
| [Kubernetes](https://github.com/chandrapati/csw-kubernetes-integration) | K8s connector + DaemonSet: pod/service labels, flow visibility, iptables enforcement, CVE scanning | Container segmentation (EKS/AKS/GKE/upstream) |
| [OpenShift](https://github.com/chandrapati/csw-openshift-integration) | OpenShift connector + DaemonSet (privileged SCC): project/pod/service labels, flows, iptables enforcement | Red Hat OpenShift segmentation |
| [Policy Lifecycle](https://github.com/chandrapati/CSW-Policy-Lifecycle) | Policy discovery → enforcement workflow | Policy management |
| [vCenter](https://github.com/chandrapati/csw-vcenter-integration) | VMware vCenter VM identity + tag/category label import | Virtualization-driven policy |
| [ACI](https://github.com/chandrapati/csw-aci-integration) | Cisco ACI endpoint/label ingestion, VRF→scope mapping, ESG enforcement | ACI fabric segmentation |
| [DNS](https://github.com/chandrapati/csw-dns-integration) | AXFR zone-transfer hostname labels (`dns_name`) for scopes/policy | Hostname-driven policy |
| [ISE / pxGrid](https://github.com/chandrapati/csw-ise-integration) | ISE/pxGrid: user-identity–aware microsegmentation | Identity & Zero Trust |
| [ServiceNow CMDB](https://github.com/chandrapati/csw-servicenow-integration) | ServiceNow CMDB label enrichment for workload scopes | CMDB-driven policy |
| [Infoblox](https://github.com/chandrapati/csw-infoblox-integration) | Infoblox IPAM/DNS extensible-attribute label enrichment | IPAM/DNS-driven policy |
| [F5 BIG-IP](https://github.com/chandrapati/csw-f5-integration) | F5 virtual-server labels, policy enforcement, IPFIX flow visibility | Load balancer segmentation |
| [NetScaler ADC](https://github.com/chandrapati/csw-netscaler-integration) | NetScaler LB virtual-server labels + ACL policy enforcement | Load balancer segmentation |
| [AWS Connector](https://github.com/chandrapati/csw-aws-connector) | EC2 tag ingestion + VPC flow logs + Security Group enforcement | AWS workloads |
| [Azure Connector](https://github.com/chandrapati/csw-azure-connector) | Azure VM tag ingestion + VNet flow logs + NSG enforcement | Azure workloads |
| [GCP Connector](https://github.com/chandrapati/csw-gcp-connector) | GCE label ingestion + VPC flow logs + firewall enforcement | GCP workloads |
| [NetFlow](https://github.com/chandrapati/csw-netflow-integration) | NetFlow v9/IPFIX agentless flow ingestion from switches | Network fabric visibility |
| [Meraki](https://github.com/chandrapati/csw-meraki-integration) | Agentless NetFlow v9 flow ingestion from Meraki MX (Ingest connector) | Meraki-fronted workload visibility |
| [ERSPAN](https://github.com/chandrapati/csw-erspan-integration) | Agentless packet mirroring for legacy / OT / IoT devices | Deep agentless visibility |
| [Secure Firewall](https://github.com/chandrapati/CSW-Secure-Firewall-Integration-Guide) | NSEL flow ingestion + FMC policy enforcement | Firewall visibility & enforcement |
| [Siwapp Lab App (vSphere)](https://github.com/chandrapati/siwapp-app-vsphere) | Terraform multi-tier demo app (PostgreSQL + HAProxy + Elixir) on any vCenter lab — a realistic east-west segmentation target | Lab / POV demo workloads |
| [Secure Connector](https://github.com/chandrapati/csw-secure-connector) | SaaS reverse-tunnel proxy to private orchestrator APIs (no inbound holes) | SaaS → on-prem reachability |
| [Splunk Integration](https://github.com/chandrapati/csw-splunk-integration) | CSW alerts → Splunk SIEM + all alert notifiers (Email/Slack/PagerDuty/Kinesis/Webex) | SecOps / SIEM teams |

## Resources

Learning paths, reference material, and day-2 tooling:

| Resource | Description | Best for |
|----------|-------------|---------|
| [User Education](https://github.com/chandrapati/CSW-User-Education) | Onboarding guides, concept explainers, and curated video library | New CSW users |
| [Compliance Mapping](https://github.com/chandrapati/CSW-Compliance-Mapping) | Map CSW controls to NIST, PCI-DSS, HIPAA, CIS | Compliance & audit |
| [Tenant Insights](https://github.com/chandrapati/CSW-Tenant-Insights) | Tenant-level reporting and analytics | Visibility metrics |
| [Operations Toolkit](https://github.com/chandrapati/CSW-Operations-Toolkit) | Day-2 ops scripts: health checks, reporting, policy analysis | Ongoing operations |

> **Suggested customer journey:**
> User Education → Agent Installation → vCenter → DNS → Meraki/NetFlow (agentless visibility) → Policy Lifecycle → ISE/pxGrid → ServiceNow CMDB → Compliance Mapping → Operations Toolkit
