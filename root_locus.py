import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from tf_parser import compute_poles_zeros, stability_label


def compute_root_locus(num: list[float], den: list[float], k_max: float = 100.0, n_points: int = 500):
    """K=0부터 k_max까지 open-loop gain을 바꿔가며 closed-loop 극점 궤적을 계산."""
    k_values = np.linspace(0, k_max, n_points)
    roots_list = []
    for k in k_values:
        cl_den = np.polyadd(den, np.polymul([k], num))
        roots = np.roots(cl_den)
        roots_list.append(roots)
    return k_values, roots_list


def plot_root_locus(fig: Figure, num: list[float], den: list[float],
                    k_max: float = 100.0, k_current: float = 0.0) -> None:
    fig.clear()
    ax = fig.add_subplot(1, 1, 1)

    k_values, roots_list = compute_root_locus(num, den, k_max)
    poles, zeros = compute_poles_zeros(num, den)

    # 궤적 그리기
    n_poles = len(poles)
    colors = plt.cm.tab10(np.linspace(0, 1, n_poles))
    for i in range(n_poles):
        real_parts = [r[i].real if i < len(r) else np.nan for r in roots_list]
        imag_parts = [r[i].imag if i < len(r) else np.nan for r in roots_list]
        # 안정/불안정 영역 색상 구분
        stable_mask = np.array(real_parts) < 0
        ax.plot(
            np.where(stable_mask, real_parts, np.nan),
            np.where(stable_mask, imag_parts, np.nan),
            color=colors[i], linewidth=1.5
        )
        ax.plot(
            np.where(~stable_mask, real_parts, np.nan),
            np.where(~stable_mask, imag_parts, np.nan),
            color="red", linewidth=1.5
        )

    # 현재 K의 극점 표시
    cl_den = np.polyadd(den, np.polymul([k_current], num))
    current_poles = np.roots(cl_den)
    label = stability_label(current_poles)
    ax.plot(current_poles.real, current_poles.imag, "D",
            color="orange", markersize=8, zorder=5, label=f"K={k_current:.2f}  →  {label}")

    # Open-loop 극점 / 영점
    ax.plot(poles.real, poles.imag, "x", color="black", markersize=10,
            markeredgewidth=2, label="OL Poles (×)")
    if len(zeros) > 0:
        ax.plot(zeros.real, zeros.imag, "o", color="black", markersize=10,
                fillstyle="none", markeredgewidth=2, label="OL Zeros (○)")

    # 허수축
    ax.axvline(0, color="gray", linewidth=0.8, linestyle="--")
    ax.axhline(0, color="gray", linewidth=0.8, linestyle="--")

    # 안정 영역 음영
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    ax.axvspan(xlim[0], 0, alpha=0.05, color="green")
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)

    ax.set_xlabel("Real Axis")
    ax.set_ylabel("Imaginary Axis")
    ax.set_title("Root Locus")
    ax.legend(fontsize=8)
    ax.grid(True, linestyle="--", linewidth=0.5)

    fig.tight_layout()
