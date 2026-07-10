# Cisco Secure Workload ← Cisco Meraki Integration Guide

![Visitors](https://visitor-badge.laobi.icu/badge?page_id=chandrapati.csw-meraki-integration.guide&left_text=visitors)

A step-by-step, **beginner-friendly** guide to feeding **east-west and north-south flow telemetry** from **Cisco Meraki MX** security appliances (and wireless APs) into **Cisco Secure Workload (CSW)** using the **Meraki connector** — an **agentless** NetFlow v9 collector that runs as a Docker container on a **Secure Workload Ingest appliance**. Great when you need flow visibility for workloads that **cannot run a CSW software agent**.

> **⚠ Disclaimer:** This is a **community reference guide** prepared by Cisco Solutions Engineering — not an official Cisco product document. Always refer to the [official Cisco Secure Workload documentation](https://www.cisco.com/c/en/us/support/security/tetration/series.html), the [Connectors guide](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/configure-and-manage-connectors-for-secure-workload.html), and the [Compatibility Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html) for authoritative, up-to-date guidance.

---

## 0. New to CSW flow ingestion? Read this first (2 minutes)

- **Cisco Secure Workload (CSW)** discovers application dependencies and builds **least-privilege micro-segmentation** from **observed flows + labels**. The more complete your flow picture, the better the policy it can recommend.
- Normally CSW learns flows from a **software agent** on each workload. But some workloads **can't run an agent** (appliances, IoT, unmanaged hosts, branch/edge devices). For those, CSW can ingest flows a network device already sees.
- The **Meraki connector** turns a **Secure Workload Ingest appliance** into a **NetFlow v9 collector**. Your **Meraki MX** firewalls export NetFlow records; the connector decapsulates them and reports the flows to CSW **as if** a "Meraki agent" observed them.

**Why integrate Meraki?**

| Problem without the integration | What the integration gives you |
|---|---|
| Workloads behind Meraki can't run a CSW agent → blind spots in the dependency map | Agentless east-west/north-south flow visibility from the Meraki MX itself |
| No telemetry to justify or validate segmentation for those hosts | Flows feed ADM / policy discovery so you can author and verify policy |
| Deploying agents to appliances/IoT is impossible or unsupported | Zero software on the hosts — the Meraki firewall does the exporting |

> **Key idea — Meraki is a *flow* feed, not an enforcement or inventory source.** The connector reports **flow observations only** (no process, no interface info) and there is **no enforcement path back to Meraki**. Enforcement still happens via CSW agents (or other enforcement points) on hosts that can run them.

---

## 1. Architecture

![CSW and Cisco Meraki Integration Architecture](csw-meraki-architecture.png)

*Meraki MX appliances aggregate traffic into flows and export **NetFlow v9** to the Meraki connector — a Docker container on a Secure Workload **Ingest appliance** listening on **UDP/4729** by default. The connector decapsulates the NetFlow records, registers with CSW as a **Meraki agent**, and reports **forward + reverse** flow observations to the cluster for flow visibility and policy discovery. It is a one-way telemetry feed; there is no policy push back to Meraki.*

| # | Component | Where it runs | Role |
|---|---|---|---|
| 1 | **Cisco Meraki MX** (or wireless AP) | Your network | Aggregates traffic into flows and **exports NetFlow v9** to the collector |
| 2 | **Meraki connector** | Docker container on a **Secure Workload Ingest appliance** | NetFlow v9 **collector**; decapsulates records → flow observations |
| 3 | **Secure Workload cluster** | CSW SaaS tenant or on-prem cluster | Receives flow observations; drives flow visibility, ADM, policy discovery |

| Path | Direction | Transport | Purpose |
|---|---|---|---|
| **NetFlow export** | Meraki MX → connector | **UDP/4729** (default, configurable) | Send NetFlow v9 flow records |
| **Flow observations** | connector → CSW cluster | TLS (agent channel) | Report forward + reverse flows as a "Meraki agent" |

---

## 2. What you get

- **Agentless flow visibility** for workloads behind Meraki MX — they appear in the CSW **flow / conversation** views and the **dependency map**.
- **Forward + reverse** flow observations per NetFlow record (Meraki NetFlow is bidirectional), so both directions of a conversation are represented.
- Telemetry that drives **Application Dependency Mapping (ADM)** and **policy discovery** for hosts that can't run an agent.

> **What you do *not* get** (by design): no **process** information, no **interface** information (unlike a Deep Visibility Agent), no **enforcement** back to Meraki, and no **inventory/label** creation — the Meraki connector is purely a **flow** source.

---

## 3. Prerequisites

### Cisco Secure Workload side
- CSW **4.x** with a deployed **Secure Workload Ingest appliance** (the virtual appliance that hosts connectors).
- A user with **Site Admin / Root Scope Owner** rights to enable connectors under **Manage → Connectors**.
- Ingest-appliance capacity for the connector (see [§7 Limits](#7-limits)).

### Meraki side
- A **Meraki MX** security appliance (or supported wireless AP) with **NetFlow reporting** capability, managed in the **Meraki Dashboard**.
- Dashboard access to enable NetFlow and set the **collector IP + port**.

### Network / firewall
- **UDP/4729** (default, configurable) from each **Meraki MX → the Meraki connector's IP** on the Ingest appliance.
- Reachability from the **Ingest appliance → CSW cluster** (standard agent/connector control channel).

---

## 4. Enable the Meraki connector on the Ingest appliance

**Path:** `Manage → Connectors → Meraki` (under the **Ingest** appliance category) → **Enable**.

1. Select the **Secure Workload Ingest appliance** that will host the connector (deploy one first if you haven't — see the Connectors guide).
2. **Enable** the **Meraki** connector. It starts as a **Docker container** on that appliance and registers with CSW as a **Meraki agent**.
3. Note the **listening port** — the default is **UDP/4729**. You'll point the Meraki MX at the appliance IP and this port.

> **One connector per appliance.** You can enable **at most one** Meraki connector per Ingest appliance (see [§7](#7-limits)). If you need to collect from more MX devices or more VRFs, deploy additional Ingest appliances.

### 4.1 (Optional) Change the listening port

If **UDP/4729** conflicts or you standardize on another NetFlow port (e.g. **2055**), you can update the connector's listening port from the appliance and then match it on the Meraki side. Verify the active port mapping from the appliance troubleshooting tools after the change.

---

## 5. Configure the Agent Remote VRF (required)

Because the connector reports flows on behalf of remote devices, CSW must know **which VRF** to place those flows in. **Each Meraki connector reports flows for exactly one VRF.**

**Path:** `Manage → Agents → Configuration` tab → **Agent Remote VRF Configurations** → **Create Config**.

Provide:

| Field | Value / guidance |
|---|---|
| **VRF** | The name of the VRF/tenant the Meraki flows belong to |
| **IP subnet** | The subnet of the **connector** (the Ingest appliance interface receiving NetFlow) |
| **Port range** | The range of source ports that may send flow records to the cluster |

> **Why this matters:** without a matching Agent Remote VRF config, flows from the connector won't be associated with the correct VRF/scope. If you need multiple VRFs, use **multiple Ingest appliances** (one Meraki connector — hence one VRF — each).

---

## 6. Configure NetFlow on the Meraki MX

**Path (Meraki Dashboard):** log in to the Meraki console and enable NetFlow reporting for the MX.

1. **Log in** to the Meraki UI console (Dashboard).
2. Navigate to the MX **NetFlow / traffic reporting** settings and **enable NetFlow statistics reporting**.
3. Set the **NetFlow collector IP** and **NetFlow collector port** to the **IP and port on which the Meraki connector is listening** on the Ingest appliance (default port **4729**).
4. **Save** the changes.

> Meraki connector supports **NetFlow v9** only. After saving, the MX begins exporting flow records; allow a few minutes for flows to appear in CSW.

---

## 7. Limits

| Limit | Value |
|---|---|
| Max Meraki connectors on **one Ingest appliance** | **1** |
| Max Meraki connectors on **one Tenant (root scope)** | **10** |
| Max Meraki connectors on **Secure Workload (cluster)** | **100** |

> To collect from more devices/VRFs than a single appliance allows, scale out with **additional Ingest appliances**.

---

## 8. How records are processed (flow detail)

Meraki NetFlow records are **bidirectional**, so for each record the connector emits **two** flow observations to CSW: a **forward** flow and a **reverse** flow.

**Forward flow observation** (NetFlow/IPFIX elements):

| Field | Element ID | Element name |
|---|---|---|
| Protocol | 4 | `protocolIdentifier` |
| Source Address | 8 | `sourceIPv4Address` |
| Source Port | 7 | `sourceTransportPort` |
| Destination Address | 12 | `destinationIPv4Address` |
| Destination Port | 11 | `destinationTransportPort` |
| Byte Count | 1 | `octetDeltaCount` |
| Packet Count | 2 | `packetDeltaCount` |
| Flow Start Time | — | Set based on when the NetFlow record is **received on the connector** |

**Reverse flow observation** (same 5-tuple reversed; byte/packet counts from the *post* counters):

| Field | Element ID | Element name |
|---|---|---|
| Byte Count | 23 | `postOctetDeltaCount` |
| Packet Count | 24 | `postPacketDeltaCount` |

> Because flow start time is set when the record **arrives** at the connector (not from an on-host clock), keep the Ingest appliance's **NTP** healthy for accurate flow timelines.

---

## 9. Verify the integration

1. **Connector status:** `Manage → Connectors → Meraki` → confirm the connector is **enabled/healthy** on the Ingest appliance.
2. **Appliance/NTP health:** confirm the Ingest appliance is up and time-synced (flow timestamps depend on it).
3. **NetFlow arriving:** from the appliance troubleshooting tools, confirm packets are received on the listening port (default **4729**) — you can capture packets on that port if needed.
4. **Flows in CSW:** `Investigate → Flow Search` → filter to the Meraki VRF/subnet and confirm forward + reverse conversations from the MX-covered hosts are appearing.
5. **VRF placement:** confirm flows land in the **VRF** you configured in [§5](#5-configure-the-agent-remote-vrf-required).

---

## 10. Caveats & troubleshooting

| Symptom / topic | Guidance |
|---|---|
| **No flows in CSW** | Confirm the MX exports **NetFlow v9** to the **connector IP:port** (default 4729) and that **UDP/4729** is open end-to-end. Capture packets on the listening port from the appliance tools. |
| **Flows in the wrong VRF / not scoped** | Create or fix the **Agent Remote VRF** config ([§5](#5-configure-the-agent-remote-vrf-required)) — VRF name + connector subnet + source port range must match. |
| **Only one direction of a conversation** | Meraki sends forward + reverse per record; if you see only one side, verify the MX is exporting bidirectional stats and records aren't being dropped upstream. |
| **Port conflict / custom port** | You can change the connector listening port (e.g. to 2055); update the Meraki collector port to match and re-verify the port mapping. |
| **Need a second Meraki connector on the same appliance** | Not supported — **1 per Ingest appliance**. Deploy another appliance ([§7](#7-limits)). |
| **Skewed flow timelines** | Flow start time is set at **record receipt**; keep the Ingest appliance **NTP**-synced. |
| **Expecting process names / enforcement** | Not available — the Meraki connector reports **flows only** (no process/interface info, no enforcement, no labels). Use CSW **agents** on enforceable hosts for those capabilities. |

---

## 11. FAQs

**Q: Does the Meraki connector require software on the workloads?**
A: **No.** It's **agentless** — the Meraki MX exports NetFlow and the connector collects it. This is the main reason to use it (workloads that can't run an agent).

**Q: What NetFlow version is supported?**
A: **NetFlow v9** only.

**Q: What's the default collector port?**
A: **UDP/4729**. It is configurable if you standardize on another port (e.g. 2055).

**Q: Can one connector cover multiple VRFs?**
A: **No — one Meraki connector reports flows for exactly one VRF.** Use additional Ingest appliances for additional VRFs.

**Q: Does it enforce policy or import labels/inventory?**
A: **No.** It's a one-way **flow** feed. Enforcement and rich metadata come from CSW **agents** or **orchestrators**; Meraki flows feed **visibility, ADM, and policy discovery**.

**Q: How many can I run?**
A: **1** per Ingest appliance, **10** per tenant, **100** per cluster.

---

## 12. Video references

> There is no dedicated "CSW + Meraki connector" video in the public catalog; the videos below cover the **connector / flow-ingestion** pattern and how flows drive **ADM** and **policy** — which is exactly what the Meraki feed powers.

| Video | Why it's relevant |
|---|---|
| [Connector Overview](https://youtu.be/H6QxuouzeC8) | What connectors do and how they feed telemetry into CSW |
| [Cisco Secure Workload: ADM](https://www.youtube.com/watch?v=3KBmanCNm4U) | How observed flows become application dependency maps and policy |
| [Cisco Secure Workload: Labels](https://www.youtube.com/watch?v=NLoZq0wiTU8) | How context turns flows into readable, durable policy |
| [CSW-User-Education video library](https://github.com/chandrapati/CSW-User-Education) | Full curated CSW learning path |

> *Tetration* is the former product name for Cisco Secure Workload — the concepts apply directly.

---

## 13. References

- [CSW — Configure and Manage Connectors (On-Prem 4.0)](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/configure-and-manage-connectors-for-secure-workload.html)
- [CSW — Configure and Manage Connectors (SaaS 4.0)](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-saas-v40/configure-and-manage-connectors-for-secure-workload.html)
- [CSW — Virtual Appliances for Connectors (Ingest / Edge)](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/configure-and-manage-connectors-for-secure-workload.html)
- [CSW Integration Requirements Matrix](https://www.cisco.com/go/secure-workload/requirements/integrations)
- [CSW Compatibility Matrix](https://www.cisco.com/c/m/en_us/products/security/secure-workload-compatibility-matrix.html)
- [Cisco Meraki MX documentation](https://documentation.meraki.com/MX)
- [RFC 3954 — Cisco Systems NetFlow Services Export Version 9](https://www.rfc-editor.org/rfc/rfc3954)
