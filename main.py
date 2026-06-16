import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from tf_parser import parse_coefficients, validate_tf, compute_poles_zeros, stability_label
from bode import plot_bode, compute_margins
from root_locus import plot_root_locus


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bode Plot / Root Locus Analyzer")
        self.resizable(True, True)

        self._build_input_frame()
        self._build_plot_area()
        self._build_status_bar()

        # 기본값 세팅 후 즉시 플롯
        self.entry_num.insert(0, "1 2")
        self.entry_den.insert(0, "1 3 2")
        self._on_plot()

    # ── 레이아웃 ──────────────────────────────────────────────

    def _build_input_frame(self):
        frm = ttk.LabelFrame(self, text="전달함수 G(s) 입력", padding=8)
        frm.pack(side=tk.TOP, fill=tk.X, padx=10, pady=6)

        ttk.Label(frm, text="분자 계수 (공백 구분):").grid(row=0, column=0, sticky=tk.W)
        self.entry_num = ttk.Entry(frm, width=30)
        self.entry_num.grid(row=0, column=1, padx=6)

        ttk.Label(frm, text="분모 계수 (공백 구분):").grid(row=0, column=2, sticky=tk.W, padx=(16, 0))
        self.entry_den = ttk.Entry(frm, width=30)
        self.entry_den.grid(row=0, column=3, padx=6)

        ttk.Button(frm, text="Plot", command=self._on_plot).grid(row=0, column=4, padx=8)
        ttk.Button(frm, text="초기화", command=self._on_reset).grid(row=0, column=5)

        # K 슬라이더 (Root Locus 전용)
        slider_frm = ttk.Frame(frm)
        slider_frm.grid(row=1, column=0, columnspan=6, sticky=tk.EW, pady=(6, 0))
        ttk.Label(slider_frm, text="K (Root Locus):").pack(side=tk.LEFT)
        self.k_var = tk.DoubleVar(value=0.0)
        self.k_max_var = tk.DoubleVar(value=100.0)
        self.slider = ttk.Scale(slider_frm, from_=0, to=100,
                                variable=self.k_var, orient=tk.HORIZONTAL,
                                length=320, command=self._on_slider)
        self.slider.pack(side=tk.LEFT, padx=6)
        self.lbl_k = ttk.Label(slider_frm, text="K = 0.00")
        self.lbl_k.pack(side=tk.LEFT, padx=4)

        ttk.Label(slider_frm, text="  K max:").pack(side=tk.LEFT, padx=(12, 0))
        self.entry_kmax = ttk.Entry(slider_frm, width=8, textvariable=self.k_max_var)
        self.entry_kmax.pack(side=tk.LEFT)
        ttk.Button(slider_frm, text="적용", command=self._apply_kmax).pack(side=tk.LEFT, padx=4)

    def _build_plot_area(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

        # Bode Plot 탭
        tab_bode = ttk.Frame(self.notebook)
        self.notebook.add(tab_bode, text="Bode Plot")
        self.fig_bode = Figure(figsize=(9, 5), dpi=100)
        self.canvas_bode = FigureCanvasTkAgg(self.fig_bode, master=tab_bode)
        self.canvas_bode.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Root Locus 탭
        tab_rl = ttk.Frame(self.notebook)
        self.notebook.add(tab_rl, text="Root Locus")
        self.fig_rl = Figure(figsize=(9, 5), dpi=100)
        self.canvas_rl = FigureCanvasTkAgg(self.fig_rl, master=tab_rl)
        self.canvas_rl.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def _build_status_bar(self):
        self.status_var = tk.StringVar(value="준비")
        bar = ttk.Label(self, textvariable=self.status_var,
                        relief=tk.SUNKEN, anchor=tk.W, padding=(6, 2))
        bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ── 이벤트 핸들러 ─────────────────────────────────────────

    def _on_plot(self):
        try:
            num = parse_coefficients(self.entry_num.get())
            den = parse_coefficients(self.entry_den.get())
            validate_tf(num, den)
        except ValueError as e:
            messagebox.showerror("입력 오류", str(e))
            return

        self._num = num
        self._den = den

        try:
            plot_bode(self.fig_bode, num, den)
            self.canvas_bode.draw()

            k_current = float(self.k_var.get())
            k_max = float(self.k_max_var.get())
            self.slider.config(to=k_max)
            plot_root_locus(self.fig_rl, num, den, k_max=k_max, k_current=k_current)
            self.canvas_rl.draw()
        except Exception as e:
            messagebox.showerror("플롯 오류", str(e))
            return

        poles, zeros = compute_poles_zeros(num, den)
        gm, pm, wg, wp = compute_margins(num, den)
        label = stability_label(poles)
        import math
        gm_str = f"{20*math.log10(gm):.2f} dB" if math.isfinite(gm) and gm > 0 else "∞"
        pm_str = f"{pm:.2f}°" if math.isfinite(pm) else "N/A"
        self.status_var.set(
            f"상태: {label}  |  Poles: {[f'{p:.3f}' for p in poles]}  |  "
            f"Gain Margin: {gm_str}  |  Phase Margin: {pm_str}"
        )

    def _on_slider(self, _=None):
        k = float(self.k_var.get())
        self.lbl_k.config(text=f"K = {k:.2f}")
        if hasattr(self, "_num"):
            k_max = float(self.k_max_var.get())
            plot_root_locus(self.fig_rl, self._num, self._den,
                            k_max=k_max, k_current=k)
            self.canvas_rl.draw()

    def _apply_kmax(self):
        try:
            k_max = float(self.k_max_var.get())
            if k_max <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("입력 오류", "K max는 양수여야 합니다.")
            return
        self.slider.config(to=k_max)
        if float(self.k_var.get()) > k_max:
            self.k_var.set(k_max)
        self._on_slider()

    def _on_reset(self):
        self.entry_num.delete(0, tk.END)
        self.entry_den.delete(0, tk.END)
        self.entry_num.insert(0, "1 2")
        self.entry_den.insert(0, "1 3 2")
        self.k_var.set(0.0)
        self.k_max_var.set(100.0)
        self._on_plot()


if __name__ == "__main__":
    app = App()
    app.mainloop()
