#!/usr/bin/env python3
"""Render the CSW <-> Cisco Meraki integration architecture diagram.

Produces ``csw-meraki-architecture.png`` in the same visual language as the
other connector guides (NetFlow, DNS, ACI): Cisco navy/blue palette, rounded
panels, labelled data-flow arrows, real vector text.

The Meraki integration is an **agentless flow-ingestion** path: Meraki MX
firewalls export NetFlow v9 to the Meraki connector (a Docker container on a
Secure Workload Ingest appliance), which decapsulates the records and reports
forward + reverse flow observations to CSW as a "Meraki agent". No process or
interface info is reported, and there is no enforcement back to Meraki.

Run:  python3 make_architecture.py
Requires: matplotlib
"""
from matplotlib import pyplot as plt
from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch, Circle,
                                Rectangle, Ellipse, Polygon)

# ---- Cisco / Meraki palette -------------------------------------------------
NAVY = "#00205B"
BLUE = "#007BC7"
CYAN = "#00BCEB"
MER = "#0AA34F"       # Meraki green
MER_D = "#077A3A"
INK = "#1A1A2E"
GREY = "#555555"
LIGHT = "#F5F8FC"
MERBG = "#E8F6EE"
BLUEBG = "#EAF4FB"
AMBER = "#B5772C"

fig, ax = plt.subplots(figsize=(13.4, 8.2), dpi=100)
ax.set_xlim(0, 134)
ax.set_ylim(0, 82)
ax.axis("off")


def panel(x, y, w, h, edge, fc="white", lw=2.2, rounding=1.4, z=1, ls="solid"):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        linewidth=lw, edgecolor=edge, facecolor=fc, zorder=z, linestyle=ls))


def box(x, y, w, h, edge, fc="white", lw=1.4, rounding=0.9, z=2, ls="solid"):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        linewidth=lw, edgecolor=edge, facecolor=fc, zorder=z, linestyle=ls))


def text(x, y, s, size=11, color=INK, weight="normal", ha="center", va="center", z=5):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight,
            ha=ha, va=va, zorder=z,
            fontfamily=["Helvetica Neue", "Arial", "DejaVu Sans"])


def firewall(cx, cy, w, h, color, label):
    """A simple firewall/appliance glyph (brick pattern)."""
    box(cx - w / 2, cy - h / 2, w, h, color, "white", lw=1.5, rounding=0.4)
    # brick lines
    ax.plot([cx - w / 2 + 0.6, cx + w / 2 - 0.6], [cy + 0.4, cy + 0.4],
            color=color, lw=0.6, zorder=4)
    ax.plot([cx, cx], [cy + 0.4, cy + h / 2 - 0.5], color=color, lw=0.6, zorder=4)
    ax.plot([cx - w / 4, cx - w / 4], [cy - h / 2 + 0.5, cy + 0.4], color=color, lw=0.6, zorder=4)
    ax.plot([cx + w / 4, cx + w / 4], [cy - h / 2 + 0.5, cy + 0.4], color=color, lw=0.6, zorder=4)
    text(cx, cy - h / 2 - 1.4, label, size=7.6, color=color, weight="bold")


# ---- Title + Cisco wordmark -------------------------------------------------
text(60, 78, "Cisco Secure Workload  \u2013  Cisco Meraki Integration (NetFlow v9)",
     size=20, color=NAVY, weight="bold")

lx = 118.0
heights = [1.6, 2.6, 3.6, 2.6, 1.6, 2.6, 3.6, 4.6, 3.6, 2.6, 1.6]
for i, hh in enumerate(heights):
    ax.add_patch(Rectangle((lx + i * 0.75, 77.0 - hh / 2), 0.32, hh,
                 facecolor=NAVY, edgecolor="none", zorder=5))
text(lx + len(heights) * 0.375, 72.9, "CISCO", size=10, color=NAVY, weight="bold")

# =============================================================================
# RIGHT PANEL  --  Meraki network
# =============================================================================
panel(90, 16, 41, 54, MER)
text(110.5, 66.4, "Cisco Meraki Network", size=13, color=MER_D, weight="bold")
text(110.5, 63.6, "MX security appliances / wireless APs", size=8.4, color=GREY)

# Meraki MX firewalls
firewall(100, 55, 15, 7, MER, "Meraki MX")
firewall(121, 55, 15, 7, MER, "Meraki MX")

# hosts behind meraki (no agents)
box(93, 24.5, 35, 18, MER, "white", lw=1.5)
text(110.5, 40.4, "Workloads behind Meraki", size=8.8, color=MER_D, weight="bold")
text(110.5, 38.3, "no CSW agent required (agentless)", size=7.6, color=GREY)
for r in range(2):
    for c in range(4):
        hx = 96.5 + c * 8.0
        hy = 33.5 - r * 6.5
        box(hx, hy, 6.4, 4.6, MER, MERBG, lw=1.0, rounding=0.5)
        ax.add_patch(Circle((hx + 3.2, hy + 3.0), 0.9, facecolor=MER, edgecolor="white", lw=0.5, zorder=4))
        text(hx + 3.2, hy + 1.1, "host", size=6.2, color=MER_D)

# =============================================================================
# MIDDLE  --  Ingest appliance with Meraki connector
# =============================================================================
panel(40, 24, 34, 40, BLUE, ls="solid")
text(57, 60.4, "Secure Workload", size=11.5, color=BLUE, weight="bold")
text(57, 57.9, "Ingest Appliance", size=11.5, color=BLUE, weight="bold")

# Meraki connector (docker container)
box(43, 47.5, 28, 8.0, MER_D, MERBG)
ax.add_patch(Circle((47.2, 51.5), 1.7, facecolor=MER, edgecolor="white", lw=0.8, zorder=4))
text(47.2, 51.5, "MK", size=6.6, color="white", weight="bold", z=6)
text(59.5, 53.2, "Meraki connector", size=9.0, color=MER_D, weight="bold")
text(59.5, 51.2, "Docker container", size=7.6, color=GREY)
text(59.5, 49.3, "NetFlow v9 collector", size=7.6, color=GREY)

# listens on port note
box(43, 40.5, 28, 5.4, BLUE, BLUEBG)
text(57, 44.2, "listens UDP/4729 (default)", size=8.4, color=NAVY, weight="bold")
text(57, 42.2, "decapsulates NetFlow \u2192 flows", size=7.6, color=GREY)

# registers as meraki agent
box(43, 33.0, 28, 5.4, MER_D, "white", lw=1.3)
text(57, 36.7, "registers as \u201cMeraki agent\u201d", size=8.2, color=MER_D, weight="bold")
text(57, 34.7, "fwd + reverse flow observations", size=7.4, color=GREY)

# one VRF note
box(43, 25.5, 28, 5.4, AMBER, "#F7EFE4")
text(57, 29.2, "one connector = one VRF", size=8.2, color=AMBER, weight="bold")
text(57, 27.2, "Agent Remote VRF config", size=7.4, color=GREY)

# =============================================================================
# LEFT PANEL  --  Cisco Secure Workload cluster
# =============================================================================
panel(3, 24, 30, 40, BLUE)
text(18, 60.4, "Cisco Secure", size=12, color=BLUE, weight="bold")
text(18, 57.9, "Workload cluster", size=12, color=BLUE, weight="bold")

# flow pipeline cylinder
cx, cy, cw, ch = 8, 46, 12, 7.5
ax.add_patch(Rectangle((cx, cy), cw, ch, facecolor="white", edgecolor=NAVY, lw=1.7, zorder=3))
ax.add_patch(Ellipse((cx + cw / 2, cy + ch), cw, 2.0, facecolor="white", edgecolor=NAVY, lw=1.7, zorder=4))
ax.add_patch(Ellipse((cx + cw / 2, cy), cw, 2.0, facecolor="white", edgecolor=NAVY, lw=1.7, zorder=3))
text(cx + cw / 2, cy + ch / 2 + 0.4, "Flow", size=9, color=NAVY, weight="bold")
text(cx + cw / 2, cy + ch / 2 - 1.6, "pipeline", size=8, color=NAVY)

# analysis pills
box(6, 37.0, 24, 5.0, BLUE, BLUE)
text(18, 39.5, "Flow visibility / ADM", size=8.6, color="white", weight="bold")
box(6, 30.0, 24, 5.0, NAVY, NAVY)
text(18, 32.5, "Policy discovery", size=8.6, color="white", weight="bold")

# no process info note
box(6, 25.0, 24, 4.0, AMBER, "#F7EFE4")
text(18, 27.0, "no process / interface info", size=7.6, color=AMBER, weight="bold")

# =============================================================================
# ARROWS
# =============================================================================
# Meraki MX -> connector (NetFlow v9 export)
ax.add_patch(FancyArrowPatch((90, 52.0), (71.5, 51.5),
             arrowstyle="-|>", mutation_scale=22, linewidth=3.0, color=MER, zorder=6))
text(80.5, 54.0, "NetFlow v9", size=8.4, color=MER_D, weight="bold")
text(80.5, 52.2, "UDP export", size=7.4, color=GREY)

# connector -> CSW (flow observations)
ax.add_patch(FancyArrowPatch((40, 45.0), (20.5, 45.0),
             arrowstyle="-|>", mutation_scale=20, linewidth=2.6, color=CYAN, zorder=6))
text(30, 47.0, "flow obs (TLS)", size=8.0, color="#0891b2", weight="bold")

# =============================================================================
# bottom notes
# =============================================================================
box(3, 8.0, 63, 5.6, MER_D, MERBG, lw=1.5)
text(34.5, 11.5, "Agentless \u00b7 NetFlow v9 only \u00b7 forward + reverse flow per record", size=8.4, color=MER_D, weight="bold")
text(34.5, 9.5, "Meraki firewall aggregates traffic into flows and exports to the collector", size=7.5, color=GREY)

box(70, 8.0, 61, 5.6, BLUE, BLUEBG, lw=1.5)
text(100.5, 11.5, "Limits: 1 connector / Ingest appliance \u00b7 10 / tenant \u00b7 100 / cluster", size=8.4, color=NAVY, weight="bold")
text(100.5, 9.5, "configure Agent Remote VRF: VRF name + connector subnet + port range", size=7.4, color=GREY)

# ---- bottom gradient bar ----------------------------------------------------
grad_y = 2.0
for i in range(200):
    frac = i / 199
    if frac < 0.6:
        t = frac / 0.6
        r = int(0x00); g = int(0x20 + t * (0x7b - 0x20)); b = int(0x5b + t * (0xc7 - 0x5b))
    else:
        t = (frac - 0.6) / 0.4
        r = int(0x00); g = int(0x7b + t * (0xbc - 0x7b)); b = int(0xc7 + t * (0xeb - 0xc7))
    ax.add_patch(Rectangle((3 + frac * 128, grad_y), 128 / 200 + 0.2, 0.9,
                 facecolor=f"#{r:02x}{g:02x}{b:02x}", edgecolor="none", zorder=2))

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
out = "csw-meraki-architecture.png"
plt.savefig(out, dpi=100, facecolor="white", bbox_inches="tight", pad_inches=0.15)
print("wrote", out)
