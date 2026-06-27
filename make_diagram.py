"""
Generate architecture.png — serverless contact-form diagram.
    Browser (contactus.html)  ->  API Gateway  ->  Lambda  ->  DynamoDB
Icons are drawn with matplotlib shapes so they render on any system.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch, Circle,
                                 Rectangle, Polygon, Ellipse)

# --- Theme (matches the HTML pages) -----------------------------------------
BG       = "#0a0f1e"
BRAND    = "#1b4580"
BRAND_LT = "#2a5fa0"
ACCENT   = "#e8a020"
GREEN    = "#4ee89a"
TEXT     = "#e8edf5"
MUTED    = "#9fb0c8"
CARD_BG  = "#13203a"

fig, ax = plt.subplots(figsize=(14, 7.4), dpi=200)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 14)
ax.set_ylim(0, 7.4)
ax.axis("off")

# Subtle grid background
for x in range(0, 15):
    ax.plot([x, x], [0, 7.4], color="#1b4580", lw=0.4, alpha=0.10, zorder=0)
for y in range(0, 8):
    ax.plot([0, 14], [y, y], color="#1b4580", lw=0.4, alpha=0.10, zorder=0)

# Glow band at top
for i, a in enumerate([0.05, 0.04, 0.03, 0.02]):
    ax.add_patch(Ellipse((7, 7.1), 13 - i, 1.2 + i*0.4, facecolor=BRAND,
                         alpha=a, zorder=0))

# Title
ax.text(7, 6.85, "Serverless Contact Form  —  Architecture",
        ha="center", va="center", color="white", fontsize=20, fontweight="bold")
ax.text(7, 6.40, "Frontend   →   API Gateway   →   Lambda   →   DynamoDB (NoSQL)",
        ha="center", va="center", color=ACCENT, fontsize=12.5, fontweight="bold")


# --- Custom drawn icons (render on every system) ----------------------------
def icon_browser(cx, cy):
    ax.add_patch(FancyBboxPatch((cx-0.42, cy-0.30), 0.84, 0.62,
                 boxstyle="round,pad=0.01,rounding_size=0.06",
                 facecolor=BRAND_LT, edgecolor=ACCENT, lw=1.4, zorder=4))
    ax.add_patch(Rectangle((cx-0.42, cy+0.13), 0.84, 0.19, facecolor=ACCENT,
                           edgecolor="none", zorder=5))
    for i, dx in enumerate([-0.30, -0.18, -0.06]):
        ax.add_patch(Circle((cx+dx, cy+0.225), 0.035, facecolor=BG, zorder=6))

def icon_gateway(cx, cy):
    ax.add_patch(Polygon([(cx, cy+0.40), (cx-0.42, cy+0.10), (cx-0.42, cy-0.30),
                          (cx, cy-0.42), (cx+0.42, cy-0.30), (cx+0.42, cy+0.10)],
                 closed=True, facecolor=BRAND_LT, edgecolor=ACCENT, lw=1.4, zorder=4))
    ax.text(cx, cy-0.05, "/dev", ha="center", va="center", color="white",
            fontsize=11, fontweight="bold", zorder=5)

def icon_lambda(cx, cy):
    ax.add_patch(Circle((cx, cy), 0.46, facecolor="#0e2540", edgecolor=GREEN,
                        lw=1.8, zorder=4))
    ax.text(cx, cy-0.02, "λ", ha="center", va="center", color=GREEN,
            fontsize=34, fontweight="bold", zorder=5)

def icon_dynamo(cx, cy):
    # Cylinder (table)
    ax.add_patch(Rectangle((cx-0.34, cy-0.34), 0.68, 0.68, facecolor=BRAND_LT,
                           edgecolor="none", zorder=4))
    ax.add_patch(Ellipse((cx, cy+0.34), 0.68, 0.18, facecolor=ACCENT,
                         edgecolor="none", zorder=5))
    ax.add_patch(Ellipse((cx, cy-0.34), 0.68, 0.18, facecolor="#0e2540",
                         edgecolor="none", zorder=5))
    ax.add_patch(Ellipse((cx, cy+0.10), 0.68, 0.16, facecolor="none",
                         edgecolor=ACCENT, lw=0.8, zorder=5))
    ax.add_patch(Ellipse((cx, cy-0.14), 0.68, 0.16, facecolor="none",
                         edgecolor=ACCENT, lw=0.8, zorder=5))


def node(cx, icon_fn, title, sub, accent):
    w, h = 2.55, 2.55
    x, y = cx - w/2, 4.55 - h/2      # card centered around y=4.55 top region
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                 boxstyle="round,pad=0.02,rounding_size=0.18",
                 linewidth=1.7, edgecolor=accent, facecolor=CARD_BG, zorder=3))
    icon_fn(cx, 5.45)                 # icon row
    ax.text(cx, 4.72, title, ha="center", va="center", color="white",
            fontsize=14, fontweight="bold", zorder=4)
    ax.text(cx, 4.22, sub, ha="center", va="center", color=MUTED,
            fontsize=9.8, zorder=4)


node(1.95, icon_browser,  "Browser",      "User opens the form\ncontactus.html", BRAND_LT)
node(5.40, icon_gateway,  "API Gateway",  "REST API  ·  stage: dev\nmethod: ANY (proxy)", ACCENT)
node(8.85, icon_lambda,   "AWS Lambda",   "Python 3.12\nContactFormFunction",   GREEN)
node(12.30, icon_dynamo,  "DynamoDB",     "NoSQL Table\nContactMessages",        BRAND_LT)

# --- Arrows -----------------------------------------------------------------
def arrow(x0, x1, y=4.95, label_top="", label_bot="", color=ACCENT):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>",
                 mutation_scale=22, lw=2.6, color=color, zorder=2))
    if label_top:
        ax.text((x0+x1)/2, y+0.28, label_top, ha="center", va="bottom",
                color=color, fontsize=9.3, fontweight="bold", zorder=4)
    if label_bot:
        ax.text((x0+x1)/2, y-0.28, label_bot, ha="center", va="top",
                color=MUTED, fontsize=8.7, zorder=4)

arrow(3.27, 4.08, label_top="GET form / POST data", label_bot="HTTPS")
arrow(6.72, 7.53, label_top="invoke",                label_bot="proxy event")
arrow(10.17, 11.08, label_top="put_item",            label_bot="saves the row")

# Dashed return path
ax.add_patch(FancyArrowPatch((11.08, 3.35), (3.27, 3.35), arrowstyle="-|>",
             mutation_scale=18, lw=1.8, color="#3a618f",
             linestyle=(0, (5, 3)), zorder=2))
ax.text(7.17, 3.05, "response returns HTML (success.html / contactus.html)",
        ha="center", va="top", color="#3a618f", fontsize=8.8,
        fontstyle="italic", zorder=4)

# --- Bottom flow strip ------------------------------------------------------
ax.text(7, 2.18, "1. User fills the form   →   2. POST to /dev   →   "
                 "3. Lambda saves to DynamoDB   →   4. Returns Thank-You page",
        ha="center", va="center", color=TEXT, fontsize=10)
ax.text(7, 1.62, "Serverless  ·  No servers to manage  ·  Pay-per-use  ·  Auto-scaling",
        ha="center", va="center", color=MUTED, fontsize=9, fontstyle="italic")

ax.text(13.7, 0.30, "AWS", ha="right", va="center", color=ACCENT,
        fontsize=10, fontweight="bold")

plt.savefig("architecture.png", facecolor=BG, bbox_inches="tight", pad_inches=0.25)
print("Saved architecture.png")
