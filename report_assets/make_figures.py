"""生成实践报告所需的控制流图与用例分布图。"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch
import matplotlib.patheffects as pe

FONT_PATH = "/System/Library/Fonts/Supplemental/Songti.ttc"
FONT = FontProperties(fname=FONT_PATH)
FONT_BOLD = FontProperties(fname=FONT_PATH, weight="bold")

plt.rcParams["axes.unicode_minus"] = False


def box(ax, x, y, w, h, text, fc="#EAF2FB", ec="#2F5597", fs=11.5, rounded=True):
    style = "round,pad=0.02,rounding_size=0.12" if rounded else "square,pad=0.02"
    patch = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle=style, linewidth=1.2, edgecolor=ec, facecolor=fc, zorder=2,
    )
    ax.add_patch(patch)
    ax.text(x, y, text, ha="center", va="center", fontproperties=FONT,
            fontsize=fs, color="#1F1F1F", zorder=3, linespacing=1.35)


def diamond(ax, x, y, w, h, text, fs=11.5):
    pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
    patch = Polygon(pts, closed=True, linewidth=1.2, edgecolor="#BF9000",
                    facecolor="#FFF2CC", zorder=2)
    ax.add_patch(patch)
    ax.text(x, y, text, ha="center", va="center", fontproperties=FONT,
            fontsize=fs, color="#1F1F1F", zorder=3, linespacing=1.25)


def arrow(ax, p1, p2, color="#404040", lw=1.25, label=None, label_xy=None,
          label_ha="center", label_va="center"):
    ax.add_patch(FancyArrowPatch(
        p1, p2, arrowstyle="-|>", mutation_scale=13,
        linewidth=lw, color=color, shrinkA=2, shrinkB=2, zorder=1,
    ))
    if label:
        lx, ly = label_xy if label_xy else ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        ax.text(lx, ly, label, ha=label_ha, va=label_va, fontproperties=FONT,
                fontsize=10.5, color="#7F0000", zorder=4,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))


def poly_arrow(ax, points, color="#404040", lw=1.25, label=None,
               label_xy=None):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    ax.plot(xs, ys, color=color, linewidth=lw, zorder=1, solid_capstyle="round")
    ax.add_patch(FancyArrowPatch(
        points[-2], points[-1], arrowstyle="-|>", mutation_scale=13,
        linewidth=lw, color=color, shrinkA=0, shrinkB=2, zorder=1,
    ))
    if label:
        lx, ly = label_xy
        ax.text(lx, ly, label, ha="center", va="center", fontproperties=FONT,
                fontsize=10.5, color="#7F0000", zorder=4,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.85))


def make_cfg():
    fig, ax = plt.subplots(figsize=(7.2, 9.8))
    ax.set_xlim(-5.2, 6.2)
    ax.set_ylim(0.1, 14.2)
    ax.axis("off")

    box(ax, 0, 13.55, 1.9, 0.62, "开始", fc="#E2EFDA", ec="#548235")
    box(ax, 0, 12.35, 3.3, 0.80, "校验输入\n规范化 nums 与 banned")
    diamond(ax, 0, 10.95, 2.8, 0.95, "nums 为空？")
    box(ax, 3.85, 10.95, 2.35, 0.78, "返回不可行结果", fc="#FCE4D6", ec="#C55A11")
    box(ax, 0, 9.55, 3.4, 0.80, "按禁选下标\n切分可用连续段")
    box(ax, 0, 8.25, 2.7, 0.68, "取下一段")
    diamond(ax, 0, 6.95, 2.8, 0.95, "还有段？")
    diamond(ax, 0, 5.55, 3.0, 0.95, "候选为空？")
    diamond(ax, 0, 4.15, 3.5, 1.05, "候选优于\n当前最优？")
    box(ax, 3.85, 4.15, 2.1, 0.72, "更新 best", fc="#E2EFDA", ec="#548235")
    diamond(ax, 0, 2.55, 2.8, 0.95, "best 为空？")
    box(ax, 3.85, 2.55, 2.35, 0.78, "返回不可行结果", fc="#FCE4D6", ec="#C55A11")
    box(ax, 0, 1.05, 2.5, 0.70, "返回可行结果", fc="#E2EFDA", ec="#548235")

    # 主干
    arrow(ax, (0, 13.24), (0, 12.76))
    arrow(ax, (0, 11.95), (0, 11.43))
    arrow(ax, (0, 10.48), (0, 9.96), label="否", label_xy=(0.18, 10.22), label_ha="left")
    arrow(ax, (0, 9.15), (0, 8.60))
    arrow(ax, (0, 7.91), (0, 7.43))
    arrow(ax, (0, 6.47), (0, 6.03), label="是", label_xy=(0.18, 6.25), label_ha="left")
    arrow(ax, (0, 5.07), (0, 4.68), label="否", label_xy=(0.18, 4.88), label_ha="left")
    arrow(ax, (0, 3.62), (0, 3.03), label="否", label_xy=(0.18, 3.33), label_ha="left")
    arrow(ax, (0, 2.07), (0, 1.41), label="否", label_xy=(0.18, 1.74), label_ha="left")

    # 右侧分支
    arrow(ax, (1.40, 10.95), (2.66, 10.95), label="是", label_xy=(2.0, 11.12))
    arrow(ax, (1.40, 2.55), (2.66, 2.55), label="是", label_xy=(2.0, 2.72))
    arrow(ax, (1.75, 4.15), (2.79, 4.15), label="是", label_xy=(2.25, 4.33))

    # 循环回边：候选为空、更新 best、候选不优于 best 三条路径汇合
    # 右侧竖直总线，从 D4 否的汇合点一直向上回到“取下一段”
    poly_arrow(ax, [(5.35, 3.20), (5.35, 8.25), (1.37, 8.25)],
               label="下一段", label_xy=(5.35, 6.95))
    # D3 是 -> 总线
    poly_arrow(ax, [(1.50, 5.55), (5.35, 5.55)])
    # 更新 best -> 总线
    poly_arrow(ax, [(4.91, 4.15), (5.35, 4.15)])
    # D4 否 -> 总线
    poly_arrow(ax, [(0, 3.62), (0, 3.20), (5.35, 3.20)])
    # D2 否 -> 绕过候选处理，直接到 D5
    poly_arrow(ax, [(0, 6.47), (0, 6.15), (-2.45, 6.15), (-2.45, 2.55), (-1.42, 2.55)],
               label="否", label_xy=(-1.45, 6.15))

    ax.text(-5.05, 13.95, "图 4-1  主函数控制流图", fontproperties=FONT_BOLD,
            fontsize=13.5, color="#1F1F1F")
    fig.tight_layout(pad=0.2)
    fig.savefig("/Users/orange/code/pytest_subarray_practice/report_assets/fig_cfg.png",
                dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def make_distribution():
    labels = ["等价类划分", "边界值分析", "决策表法", "场景法", "输出契约", "白盒测试"]
    values = [25, 12, 4, 6, 5, 63]
    colors = ["#4472C4", "#5B9BD5", "#70AD47", "#FFC000", "#ED7D31", "#A5A5A5"]

    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    bars = ax.barh(labels[::-1], values[::-1], color=colors[::-1], height=0.58)
    for bar, value in zip(bars, values[::-1]):
        ax.text(value + 0.8, bar.get_y() + bar.get_height() / 2, str(value),
                va="center", ha="left", fontproperties=FONT, fontsize=12)
    ax.set_xlim(0, 72)
    ax.set_xlabel("用例数", fontproperties=FONT, fontsize=12)
    ax.set_title("图 6-1  测试用例按设计方法分布（共 115 条）",
                 fontproperties=FONT_BOLD, fontsize=13, pad=12)
    ax.tick_params(axis="y", labelsize=11)
    ax.tick_params(axis="x", labelsize=10.5)
    for label in ax.get_yticklabels() + ax.get_xticklabels():
        label.set_fontproperties(FONT)
    ax.grid(axis="x", linestyle="--", alpha=0.25)
    ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig("/Users/orange/code/pytest_subarray_practice/report_assets/fig_distribution.png",
                dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    make_cfg()
    make_distribution()
    print("figures generated")
