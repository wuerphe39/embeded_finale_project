import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
from matplotlib.figure import Figure


def compute_bode(num: list[float], den: list[float], w_start: float = -2, w_end: float = 4, n_points: int = 1000):
    sys = signal.TransferFunction(num, den)
    w = np.logspace(w_start, w_end, n_points)
    w_out, mag, phase = signal.bode(sys, w=w)
    return w_out, mag, phase


def compute_margins(num: list[float], den: list[float]):
    """이득여유(GM)와 위상여유(PM)를 Bode 데이터에서 직접 계산."""
    w, mag, phase = compute_bode(num, den)

    # Phase crossover frequency (위상 = -180°인 지점) → Gain Margin
    phase_shifted = phase + 180.0
    sign_changes = np.where(np.diff(np.sign(phase_shifted)))[0]
    if len(sign_changes) > 0:
        idx = sign_changes[0]
        wg = float(np.interp(0, [phase_shifted[idx], phase_shifted[idx + 1]], [w[idx], w[idx + 1]]))
        mag_at_wg = float(np.interp(wg, w, mag))
        gm = -mag_at_wg          # dB 단위 GM (양수면 안정)
        gm_ratio = 10 ** (-mag_at_wg / 20)  # 선형 비율
    else:
        wg, gm, gm_ratio = float("inf"), float("inf"), float("inf")

    # Gain crossover frequency (크기 = 0 dB인 지점) → Phase Margin
    sign_changes2 = np.where(np.diff(np.sign(mag)))[0]
    if len(sign_changes2) > 0:
        idx2 = sign_changes2[-1]
        wp = float(np.interp(0, [mag[idx2], mag[idx2 + 1]], [w[idx2], w[idx2 + 1]]))
        phase_at_wp = float(np.interp(wp, w, phase))
        pm = phase_at_wp + 180.0
    else:
        wp, pm = float("inf"), float("inf")

    return gm_ratio, pm, wg, wp


def plot_bode(fig: Figure, num: list[float], den: list[float]) -> None:
    fig.clear()
    ax1, ax2 = fig.subplots(2, 1)

    w, mag, phase = compute_bode(num, den)
    gm, pm, wg, wp = compute_margins(num, den)

    # Magnitude
    ax1.semilogx(w, mag, color="#2196F3", linewidth=2)
    ax1.axhline(0, color="gray", linewidth=0.8, linestyle="--")
    if np.isfinite(wg) and np.isfinite(gm):
        gm_db = 20 * np.log10(gm) if gm > 0 else float("inf")
        ax1.axvline(wg, color="#FF5722", linewidth=1, linestyle=":", label=f"GM = {gm_db:.2f} dB (ω={wg:.2f})")
        ax1.legend(fontsize=8)
    ax1.set_ylabel("Magnitude (dB)")
    ax1.set_title("Bode Plot")
    ax1.grid(True, which="both", linestyle="--", linewidth=0.5)

    # Phase
    ax2.semilogx(w, phase, color="#4CAF50", linewidth=2)
    ax2.axhline(-180, color="gray", linewidth=0.8, linestyle="--")
    if np.isfinite(wp) and np.isfinite(pm):
        ax2.axvline(wp, color="#FF5722", linewidth=1, linestyle=":", label=f"PM = {pm:.2f}° (ω={wp:.2f})")
        ax2.legend(fontsize=8)
    ax2.set_ylabel("Phase (deg)")
    ax2.set_xlabel("Frequency (rad/s)")
    ax2.grid(True, which="both", linestyle="--", linewidth=0.5)

    fig.tight_layout()
