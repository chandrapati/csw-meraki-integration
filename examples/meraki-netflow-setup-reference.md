# Meraki NetFlow + CSW Agent Remote VRF — setup reference

Reference material for wiring a Cisco Meraki MX to the CSW **Meraki connector**.
Nothing here contains secrets — it's configuration guidance only.

---

## 1. Meraki MX — enable NetFlow (Dashboard)

The Meraki connector is a **NetFlow v9** collector. Point the MX at the connector's
IP and listening port (default **UDP/4729**).

**Dashboard path (typical):**
`Security & SD-WAN → Configure → (Traffic analytics / NetFlow)` — exact menu wording
varies by MX firmware/Dashboard version.

| Setting | Value |
|---|---|
| NetFlow statistics reporting | **Enabled** |
| NetFlow collector IP | The **Meraki connector IP** on the Ingest appliance |
| NetFlow collector port | The connector **listening port** (default **4729**) |

Then **Save**. The MX begins exporting NetFlow v9 flow records; allow a few minutes
for flows to appear in CSW.

> Meraki connector supports **NetFlow v9 only**. Meraki NetFlow records are
> **bidirectional**, so CSW receives a **forward** and a **reverse** flow per record.

---

## 2. CSW — Meraki connector (Ingest appliance)

**Path:** `Manage → Connectors → Meraki → Enable`

- Deploy/choose a **Secure Workload Ingest appliance** to host the connector.
- **One Meraki connector per Ingest appliance** (limits: 1 / appliance, 10 / tenant, 100 / cluster).
- Default listening port is **UDP/4729** (configurable, e.g. 2055).

---

## 3. CSW — Agent Remote VRF Configuration (required)

Because the connector reports flows on behalf of remote devices, tell CSW which
**VRF** those flows belong to. **One connector reports flows for exactly one VRF.**

**Path:** `Manage → Agents → Configuration → Agent Remote VRF Configurations → Create Config`

| Field | Example |
|---|---|
| **VRF** | `Default` (or your tenant/VRF name) |
| **IP subnet** | Subnet of the connector interface, e.g. `10.50.10.0/24` |
| **Port range** | Source port range that may send flows, e.g. `1024-65535` |

> Need multiple VRFs? Use **multiple Ingest appliances** — one Meraki connector
> (one VRF) each.

---

## 4. Flow fields CSW receives (for reference)

**Forward flow** — protocol (`4`), src IP (`8`), src port (`7`), dst IP (`12`),
dst port (`11`), bytes `octetDeltaCount` (`1`), packets `packetDeltaCount` (`2`).

**Reverse flow** — same 5-tuple reversed, bytes `postOctetDeltaCount` (`23`),
packets `postPacketDeltaCount` (`24`).

Flow **start time** is set when the record is **received** at the connector — keep
the Ingest appliance **NTP**-synced.

---

## 5. Verify

- Confirm packets arrive on the listening port (see [`verify-netflow.sh`](verify-netflow.sh)).
- `Investigate → Flow Search` in CSW, filtered to the Meraki VRF/subnet, should show
  forward + reverse conversations from MX-covered hosts.
