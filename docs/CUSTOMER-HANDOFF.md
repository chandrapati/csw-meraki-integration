# Meraki integration — customer handoff checklist

**Purpose:** Give this page to your customer's **network / Meraki** team when scoping a Cisco Secure Workload (CSW) Meraki flow-ingestion integration.

**Integration summary:** CSW's **Meraki connector** runs as a Docker container on a **Secure Workload Ingest appliance** and acts as a **NetFlow v9 collector**. Meraki **MX** appliances export NetFlow to the connector, which decapsulates the records and reports **forward + reverse flow observations** to CSW as a "Meraki agent". It is **agentless, flow-only** — no process/interface info, no enforcement back to Meraki, and it does not create inventory or labels.

---

## Integration path

| Path | What happens | Transport | Data direction |
|---|---|---|---|
| **NetFlow export** | Meraki MX exports flow records | **UDP/4729** (default, configurable) | Meraki MX → connector |
| **Flow observations** | Connector reports flows to CSW | TLS (agent channel) | Connector → CSW cluster |

---

## What we need from the network / Meraki team

### 1. Meraki side
| Item | Detail |
|------|--------|
| **MX devices** | List of Meraki MX appliances (or supported wireless APs) whose traffic should be visible in CSW |
| **NetFlow capability** | Confirm NetFlow reporting can be enabled on those MX devices in the Dashboard |
| **Dashboard access** | Ability to enable NetFlow and set the collector IP + port |

### 2. Ingest appliance / VRF
| Item | Detail |
|------|--------|
| **Ingest appliance** | A deployed Secure Workload Ingest appliance with capacity for a Meraki connector (**1 per appliance**) |
| **Connector IP** | The appliance interface IP the MX will export NetFlow to |
| **Listening port** | Default **UDP/4729** (or a custom port you standardize on) |
| **VRF** | The VRF/tenant the Meraki flows belong to (one connector = one VRF) |
| **Connector subnet + port range** | Needed for the Agent Remote VRF config |

### 3. Connectivity
| Direction | Source | Destination | Port |
|-----------|--------|-------------|------|
| Outbound | Each Meraki MX | Meraki connector (Ingest appliance IP) | **4729/UDP** (default) |
| Outbound | Ingest appliance | CSW cluster | standard connector/agent control channel |

### 4. Facts to confirm
- [ ] List of MX devices to cover
- [ ] Ingest appliance deployed with free Meraki-connector slot
- [ ] Collector IP + port agreed (default 4729)
- [ ] VRF name + connector subnet + source port range for the Agent Remote VRF config
- [ ] UDP/4729 (or custom) open from each MX → connector

---

## Configuration steps (summary)

1. **CSW:** `Manage → Connectors → Meraki` → **Enable** on the chosen Ingest appliance (note listening port).
2. **CSW:** `Manage → Agents → Configuration → Agent Remote VRF Configurations → Create Config` → set VRF + connector subnet + port range.
3. **Meraki Dashboard:** enable **NetFlow** on the MX; set **collector IP + port** to the connector's IP:port (default 4729); **Save**.

---

## What CSW will produce

| Meraki source | CSW result |
|---------------|------------|
| NetFlow v9 records (bidirectional) | **Forward + reverse flow observations** in Flow Search / dependency map, feeding **ADM** and **policy discovery** |

Remember: Meraki provides **flows only** — no process info, no enforcement, no labels/inventory.

---

## Security & compliance talking points

- **Agentless** — no software on the workloads; the MX does the exporting.
- **Read-only telemetry** — CSW never pushes config or policy back to Meraki.
- **Least exposure** — restrict NetFlow export to the specific connector IP:port; scope flows to the correct VRF.
- **Time integrity** — keep the Ingest appliance **NTP**-synced (flow start time is set at record receipt).

---

## Limits

| Limit | Value |
|---|---|
| Meraki connectors per Ingest appliance | **1** |
| Meraki connectors per tenant (root scope) | **10** |
| Meraki connectors per cluster | **100** |

---

## Validation (joint test)

| # | Test | Owner | Pass |
|---|------|-------|------|
| 1 | Meraki connector **enabled/healthy** on the Ingest appliance | CSW admin | ☐ |
| 2 | NetFlow packets received on the listening port (packet capture on appliance) | Network team | ☐ |
| 3 | Forward + reverse flows visible in **Flow Search** for MX-covered hosts | CSW admin | ☐ |
| 4 | Flows land in the correct **VRF** | Security architect | ☐ |
| 5 | Appliance **NTP** healthy (accurate flow timelines) | CSW admin | ☐ |

---

## References

- Full guide: [CSW-Meraki-Integration-Guide.md](../CSW-Meraki-Integration-Guide.md)
- Cisco Connectors: [On-Prem 4.0](https://www.cisco.com/c/en/us/td/docs/security/workload_security/secure_workload/user-guide/4_0/cisco-secure-workload-user-guide-on-prem-v40/configure-and-manage-connectors-for-secure-workload.html)
- Meraki MX docs: https://documentation.meraki.com/MX

---

*Generic template — no customer-specific names. Customize devices, IPs, VRF, and contacts locally before sending.*
