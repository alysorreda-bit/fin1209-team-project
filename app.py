"""Launch the local TrendLens desktop dashboard with ``python app.py``."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk

import matplotlib.dates as mdates
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

from trendlens.market_data import MarketSnapshot, load_market_data
from trendlens.signal import Signal, add_indicators, compute_signal

BG = "#0B1220"
CARD = "#131D2E"
CARD_ALT = "#172338"
BORDER = "#29384E"
TEXT = "#F3F6FA"
MUTED = "#9EADC1"
GREEN = "#35D39A"
RED = "#FF8179"
BLUE = "#81B8FF"
GOLD = "#F3C969"


class TrendLensApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("TrendLens | Candle Crew")
        self.root.geometry("1160x790")
        self.root.minsize(980, 700)
        self.root.configure(bg=BG)
        self.busy = False
        self._build_ui()
        self.refresh(force=False)

    def _build_ui(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Refresh.TButton",
            background=BLUE,
            foreground="#0B1220",
            font=("Segoe UI", 10, "bold"),
            padding=(16, 9),
            borderwidth=0,
        )
        style.map("Refresh.TButton", background=[("disabled", "#52627A")])

        header = tk.Frame(self.root, bg=BG, padx=30, pady=22)
        header.pack(fill="x")
        tk.Label(
            header, text="CANDLE CREW   /   FIN1209", bg=BG, fg=BLUE,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        title_row = tk.Frame(header, bg=BG)
        title_row.pack(fill="x", pady=(4, 0))
        title = tk.Frame(title_row, bg=BG)
        title.pack(side="left", fill="x", expand=True)
        tk.Label(
            title, text="TrendLens", bg=BG, fg=TEXT,
            font=("Segoe UI", 25, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title, text="AAPL next-session direction · rule-based signal monitor",
            bg=BG, fg=MUTED, font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(1, 0))
        self.refresh_button = ttk.Button(
            title_row, text="Refresh prices", style="Refresh.TButton",
            command=lambda: self.refresh(force=True),
        )
        self.refresh_button.pack(side="right", anchor="center", padx=(14, 0))

        main = tk.Frame(self.root, bg=BG, padx=30)
        main.pack(fill="both", expand=True, pady=(0, 20))
        top = tk.Frame(main, bg=BG)
        top.pack(fill="x")

        self.signal_card = self._card(top, padx=22, pady=18)
        self.signal_card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(
            self.signal_card, text="LATEST COMPLETED SESSION", bg=CARD, fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.call_label = tk.Label(
            self.signal_card, text="CONNECTING…", bg=CARD, fg=BLUE,
            font=("Segoe UI", 24, "bold"),
        )
        self.call_label.pack(anchor="w", pady=(8, 0))
        self.as_of_label = tk.Label(
            self.signal_card, text="Loading completed daily prices…", bg=CARD,
            fg=MUTED, font=("Segoe UI", 10),
        )
        self.as_of_label.pack(anchor="w", pady=(3, 0))
        self.explanation_label = tk.Label(
            self.signal_card, text="", bg=CARD, fg=TEXT, justify="left",
            wraplength=580, font=("Segoe UI", 10),
        )
        self.explanation_label.pack(anchor="w", pady=(15, 0))
        tk.Label(
            self.signal_card,
            text="Signal only — not a trade instruction or a claim of profitability.",
            bg=CARD, fg=GOLD, font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(15, 0))

        rules = self._card(top, width=340, padx=19, pady=18)
        rules.pack(side="right", fill="y")
        tk.Label(
            rules, text="THE TWO PRE-SET FILTERS", bg=CARD, fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 10))
        self.rs_status = self._rule_row(rules, "10-session relative strength")
        self.sma_status = self._rule_row(rules, "20-session trend filter")
        tk.Label(
            rules,
            text="BUY only when AAPL's adjusted 10-session return is above SPY's\nand its adjusted close is above its 20-session average.",
            bg=CARD, fg=MUTED, justify="left", wraplength=290,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(10, 0))

        metrics = tk.Frame(main, bg=BG)
        metrics.pack(fill="x", pady=(14, 14))
        self.metric_values: dict[str, tk.Label] = {}
        for key, title_text in (
            ("aapl_return", "AAPL · LAST 10 SESSIONS"),
            ("spy_return", "SPY · LAST 10 SESSIONS"),
            ("sma_gap", "AAPL CLOSE vs. SMA20"),
        ):
            metric = self._card(metrics, padx=17, pady=13)
            metric.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(
                metric, text=title_text, bg=CARD, fg=MUTED,
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w")
            value = tk.Label(
                metric, text="—", bg=CARD, fg=TEXT,
                font=("Segoe UI", 18, "bold"),
            )
            value.pack(anchor="w", pady=(5, 0))
            self.metric_values[key] = value

        chart_card = self._card(main, padx=16, pady=13)
        chart_card.pack(fill="both", expand=True)
        chart_title = tk.Frame(chart_card, bg=CARD)
        chart_title.pack(fill="x", pady=(0, 6))
        tk.Label(
            chart_title, text="AAPL adjusted close", bg=CARD, fg=TEXT,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")
        tk.Label(
            chart_title, text="Recent sessions · 20-session average", bg=CARD,
            fg=MUTED, font=("Segoe UI", 9),
        ).pack(side="right")
        self.figure = Figure(figsize=(9, 2.35), dpi=100, facecolor=CARD)
        self.axis = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_card)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._draw_empty_chart()

        footer = tk.Frame(main, bg=BG)
        footer.pack(fill="x", pady=(8, 4), before=chart_card)
        self.data_status = tk.Label(
            footer, text="Data status: waiting for Yahoo Finance…", bg=BG,
            fg=MUTED, anchor="w", font=("Segoe UI", 8),
        )
        self.data_status.pack(side="left", fill="x", expand=True)
        tk.Label(
            footer, text="No backtest results are shown in this first-signal app.",
            bg=BG, fg=MUTED, anchor="e", font=("Segoe UI", 8),
        ).pack(side="right", padx=(12, 0))

    @staticmethod
    def _card(parent: tk.Widget, **kwargs: object) -> tk.Frame:
        return tk.Frame(
            parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
            **kwargs,
        )

    def _rule_row(self, parent: tk.Widget, title: str) -> tk.Label:
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", pady=4)
        tk.Label(row, text=title, bg=CARD, fg=TEXT, font=("Segoe UI", 9)).pack(
            side="left", anchor="w"
        )
        status = tk.Label(
            row, text="WAIT", bg=CARD_ALT, fg=MUTED,
            font=("Segoe UI", 8, "bold"), padx=8, pady=3,
        )
        status.pack(side="right")
        return status

    def _draw_empty_chart(self) -> None:
        self.axis.clear()
        self.axis.set_facecolor(CARD)
        self.axis.text(
            0.5, 0.5, "Waiting for price history", color=MUTED,
            ha="center", va="center", transform=self.axis.transAxes,
            fontsize=11,
        )
        self.axis.set_axis_off()
        self.figure.tight_layout(pad=1.2)
        self.canvas.draw_idle()

    def refresh(self, force: bool = True) -> None:
        if self.busy:
            return
        self.busy = True
        self.refresh_button.configure(state="disabled")
        self.data_status.configure(text="Data status: fetching adjusted daily prices…", fg=BLUE)
        threading.Thread(target=self._load, args=(force,), daemon=True).start()

    def _load(self, force: bool) -> None:
        try:
            snapshot = load_market_data(force_refresh=force)
            signal = compute_signal(snapshot.prices)
            indicators = add_indicators(snapshot.prices)
            self.root.after(0, self._render, snapshot, signal, indicators)
        except (RuntimeError, ValueError, KeyError, OSError) as error:
            # Show data/validation failures in the window instead of a traceback.
            self.root.after(0, self._show_error, str(error))

    def _show_error(self, message: str) -> None:
        self.busy = False
        self.refresh_button.configure(state="normal")
        self.call_label.configure(text="NO CURRENT SIGNAL", fg=GOLD)
        self.as_of_label.configure(text="Price data is unavailable.")
        self.explanation_label.configure(text=message)
        self.data_status.configure(text="Data status: refresh unavailable", fg=GOLD)
        self._draw_empty_chart()

    def _render(self, snapshot: MarketSnapshot, signal: Signal, indicators) -> None:
        self.busy = False
        self.refresh_button.configure(state="normal")
        self.call_label.configure(
            text=signal.label,
            fg=GREEN if signal.buy else RED,
        )
        self.as_of_label.configure(
            text=f"Signal after {signal.as_of.strftime('%A, %d %b %Y')} close · target: next U.S. trading session"
        )
        self.explanation_label.configure(text=signal.explanation)
        self._set_rule(self.rs_status, signal.relative_strength_pass)
        self._set_rule(self.sma_status, signal.trend_filter_pass)
        gap = (signal.aapl_close / signal.sma20) - 1
        self.metric_values["aapl_return"].configure(
            text=f"{signal.aapl_return_10:+.2%}",
            fg=GREEN if signal.aapl_return_10 >= 0 else RED,
        )
        self.metric_values["spy_return"].configure(
            text=f"{signal.spy_return_10:+.2%}",
            fg=GREEN if signal.spy_return_10 >= 0 else RED,
        )
        self.metric_values["sma_gap"].configure(
            text=f"{gap:+.2%}", fg=GREEN if gap > 0 else RED
        )
        self._draw_price_chart(indicators)
        local_time = snapshot.fetched_at.astimezone().strftime("%d %b %Y, %I:%M %p %Z")
        status = f"Data retrieved {local_time} · {len(snapshot.prices)} shared completed sessions · {snapshot.note}"
        color = GOLD if snapshot.stale else MUTED
        if snapshot.stale:
            status = "Saved data may be stale. " + status
        self.data_status.configure(text=status, fg=color)

    @staticmethod
    def _set_rule(label: tk.Label, passed: bool) -> None:
        label.configure(
            text="PASS" if passed else "NOT MET",
            bg="#12392F" if passed else "#3B242C",
            fg=GREEN if passed else RED,
        )

    def _draw_price_chart(self, indicators) -> None:
        view = indicators.tail(90)
        self.axis.clear()
        self.axis.set_axis_on()
        self.figure.set_facecolor(CARD)
        self.axis.set_facecolor(CARD)
        self.axis.plot(
            view.index, view["AAPL_Close"], color=BLUE, linewidth=2,
            label="AAPL adjusted close",
        )
        self.axis.plot(
            view.index, view["AAPL_SMA20"], color=GOLD, linewidth=1.6,
            label="20-session SMA",
        )
        self.axis.grid(axis="y", color=BORDER, linewidth=0.7)
        self.axis.tick_params(colors=MUTED, labelsize=8)
        for spine in self.axis.spines.values():
            spine.set_color(BORDER)
        self.axis.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
        self.axis.xaxis.set_major_locator(mdates.AutoDateLocator(maxticks=7))
        self.axis.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        legend = self.axis.legend(
            loc="upper left", frameon=False, fontsize=8,
            labelcolor=TEXT, ncol=2,
        )
        if legend:
            legend.get_frame().set_facecolor(CARD)
        self.figure.tight_layout(pad=1.1)
        self.canvas.draw_idle()


def main() -> None:
    root = tk.Tk()
    TrendLensApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
