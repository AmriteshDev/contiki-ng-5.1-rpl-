import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(18, 9))
ax.set_xlim(0, 18)
ax.set_ylim(0, 9)
ax.axis("off")

def draw_box(x, y, w, h, text, bold=False, facecolor="white", fontsize=8.5, lw=1.3):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="square,pad=0.0",
        linewidth=lw,
        edgecolor="black",
        facecolor=facecolor
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center",
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        linespacing=1.35
    )

def draw_arrow(x1, y1, x2, y2, label=None, lx=None, ly=None, fontsize=8):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2, shrinkA=0, shrinkB=0)
    )
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2
        ax.text(
            tx, ty, label, ha="center", va="center", fontsize=fontsize,
            bbox=dict(boxstyle="square,pad=0.15", facecolor="white", edgecolor="none")
        )

def draw_orthogonal_loop(x_start, y_start, x_end, y_end, y_mid, label):
    # Down -> Left -> Up arrow path
    ax.plot([x_start, x_start], [y_start, y_mid], color="black", lw=1.2)
    ax.plot([x_start, x_end], [y_mid, y_mid], color="black", lw=1.2)
    ax.annotate(
        "", xy=(x_end, y_end), xytext=(x_end, y_mid),
        arrowprops=dict(arrowstyle="-|>", color="black", lw=1.2, shrinkA=0, shrinkB=0)
    )
    ax.text(
        (x_start + x_end) / 2, y_mid, label,
        ha="center", va="center", fontsize=8, style="italic",
        bbox=dict(boxstyle="square,pad=0.2", facecolor="white", edgecolor="none")
    )

# Title and Precondition Subtitle
ax.text(
    9.0, 8.55, "Attack Model: Exploitation of RPL Consistency Check (CC)",
    ha="center", va="center", fontsize=14, fontweight="bold"
)
ax.text(
    9.0, 8.05,
    "Precondition: Authenticated insider holding RPL_SECURITY_K (KIM = 0, KeyIdx = 0), associated with preferred parent (nbr != NULL), active post-warmup (660 s) alongside normal CoAP traffic",
    ha="center", va="center", fontsize=8.5, style="italic", color="#333333"
)

# Root Box (Left)
draw_box(
    0.3, 3.85, 2.2, 1.55,
    "Compromised Insider\nExploits RPL\nConsistency Check\n(CC) Mechanism",
    bold=True, fontsize=9, lw=1.5
)

# Scenario Branch Boxes
draw_box(3.15, 5.9, 1.95, 1.15, "Scenario 1:\nZero-Counter\nResync Abuse\n(ATTACK_MODE = 1)", bold=True, fontsize=8.5)
draw_box(3.15, 2.2, 1.95, 1.15, "Scenario 2:\nRepeated CC\nRequest Flood\n(ATTACK_MODE = 2)", bold=True, fontsize=8.5)

# OR Branches from Root
draw_arrow(2.5, 4.95, 3.15, 6.45, label="OR", lx=2.78, ly=5.75)
draw_arrow(2.5, 4.30, 3.15, 2.80, label="OR", lx=2.78, ly=3.50)

# ---------------- SCENARIO 1 ROW ----------------
y1, h = 5.85, 1.25
w = 1.95
xs = [5.55, 7.85, 10.15, 12.45]

draw_box(xs[0], y1, w, h, "Victim parent stores\npeer replay watermark\n(nbr->sec_counter > 0)")
draw_box(xs[1], y1, w, h, "Attacker saves ctr,\nsends unicast SEC_DIS\n(ctr = 0), restores ctr")
draw_box(xs[2], y1, w, h, "Victim verifies MIC,\nassumes reset, sends\nencrypted CC_RESPONSE")
draw_box(xs[3], y1, w, h, "Attacker intercepts\nCC_RESPONSE & blocks\nnormal resync")

draw_arrow(5.10, 6.475, xs[0], 6.475)
draw_arrow(xs[0] + w, 6.475, xs[1], 6.475)
draw_arrow(xs[1] + w, 6.475, xs[2], 6.475)
draw_arrow(xs[2] + w, 6.475, xs[3], 6.475)

draw_orthogonal_loop(
    x_start=xs[3] + w / 2, y_start=y1,
    x_end=xs[1] + w / 2, y_end=y1,
    y_mid=5.05,
    label="Reactive loop: 90% immediate re-fire | 10% accept resync + 2 s pause | 5 s timeout retry"
)

# ---------------- SCENARIO 2 ROW ----------------
y2 = 2.15
draw_box(xs[0], y2, w, h, "Attacker sends unicast\nCC_REQUEST (fresh\nctr & 16-bit nonce)")
draw_box(xs[1], y2, w, h, "Victim verifies MIC &\nreplay check, updates\nstored watermark")
draw_box(xs[2], y2, w, h, "Victim generates &\nencrypts mandatory\nCC_RESPONSE")
draw_box(xs[3], y2, w, h, "Attacker intercepts\nCC_RESPONSE & skips\ncounter resync")

draw_arrow(5.10, 2.775, xs[0], 2.775)
draw_arrow(xs[0] + w, 2.775, xs[1], 2.775)
draw_arrow(xs[1] + w, 2.775, xs[2], 2.775)
draw_arrow(xs[2] + w, 2.775, xs[3], 2.775)

draw_orthogonal_loop(
    x_start=xs[3] + w / 2, y_start=y2,
    x_end=xs[0] + w / 2, y_end=y2,
    y_mid=1.35,
    label="Reactive loop: 90% immediate re-fire | 10% 2 s stealth pause | 5 s timeout retry"
)

# Terminal Impact Box (Right)
draw_box(
    15.25, 3.65, 2.45, 1.95,
    "Sustained CC Overhead\n\nRepeated AES-128 CCM*\nCrypto & Radio TX/RX\n\nParent Energy Drain &\nCoAP QoS Degradation",
    bold=True, facecolor="#F2F2F2", fontsize=8.5, lw=1.5
)

# Impact Arrows
draw_arrow(xs[3] + w, 6.475, 15.25, 5.15, label="Scenario 1\nimpact", lx=14.88, ly=6.05)
draw_arrow(xs[3] + w, 2.775, 15.25, 4.10, label="Scenario 2\nimpact", lx=14.88, ly=3.20)

# Footnotes
ax.text(
    9.0, 0.62,
    "Both attack vectors bypass RFC 6550 cryptographic replay checks using valid insider credentials, driving continuous CC control overhead and energy exhaustion at the victim parent.",
    ha="center", va="center", fontsize=8.5
)
ax.text(
    9.0, 0.28,
    "OR indicates that either attack scenario can independently produce the stated impact. Note: Unauthenticated, replayed, and multicast CC packets are dropped by RFC 6550 checks.",
    ha="center", va="center", fontsize=8, style="italic", color="#444444"
)

plt.tight_layout()
plt.savefig("AttackModel_Corrected.png", dpi=300, bbox_inches="tight")
plt.savefig("AttackModel_Corrected.pdf", bbox_inches="tight")
plt.show()