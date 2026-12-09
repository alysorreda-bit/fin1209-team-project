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
CARD = "#111D30"
CARD_ALT = "#182941"
BORDER = "#263B56"
TEXT = "#F3F6FA"
MUTED = "#B0BED0"
GREEN = "#55E0B0"
RED = "#FF928C"
BLUE = "#79B8FF"
TEAL = "#49D5D0"
GOLD = "#F4D17A"


class TrendLensApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("TrendLens | Candle Crew")
        self.root.geometry("1180x820")
        self.root.minsize(900, 660)
        self.root.configure(bg=BG)
        self.busy = False
        self._resize_job: str | None = None
        self._build_ui()
        self.root.bind("<Configure>", self._schedule_responsive_layout)
        self.refresh(force=False)

    def _build_ui(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Refresh.TButton",
            background=TEAL,
            foreground=BG,
            font=("Segoe UI", 10, "bold"),
            padding=(20, 11),
            borderwidth=0,
        )
        style.map(
            "Refresh.TButton",
            background=[("disabled", "#33465D"), ("active", "#70E5DF")],
            foreground=[("disabled", "#B0BED0")],
        )

        header = tk.Frame(self.root, bg=BG, padx=32, pady=24)
        header.pack(fill="x")
        tk.Label(
            header, text="CANDLE CREW     ·     FIN1209", bg=BG, fg=TEAL,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        title_row = tk.Frame(header, bg=BG)
        title_row.pack(fill="x", pady=(4, 0))
        title = tk.Frame(title_row, bg=BG)
        title.pack(side="left", fill="x", expand=True)
        tk.Label(
            title, text="TrendLens", bg=BG, fg=TEXT,
            font=("Segoe UI", 28, "bold"),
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

        main = tk.Frame(self.root, bg=BG, padx=32)
        self.main = main
        main.pack(fill="both", expand=True, pady=(0, 18))
        top = tk.Frame(main, bg=BG)
        top.pack(fill="x")

        self.signal_card = self._card(top, padx=24, pady=21)
        self.signal_card.pack(side="left", fill="both", expand=True, padx=(0, 14))
        tk.Label(
            self.signal_card, text="LATEST COMPLETED SESSION", bg=CARD, fg=MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")
        self.call_label = tk.Label(
            self.signal_card, text="CONNECTING…", bg=CARD, fg=BLUE,
            font=("Segoe UI", 27, "bold"),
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

        rules = self._card(top, width=320, padx=19, pady=20)
        rules.pack(side="right", fill="y")
        rules.pack_propagate(False)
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


        tk.Label(
            rules, text="HOW TO READ THE CALL", bg=CARD, fg=TEAL,
            font=("Segoe UI", 8, "bold"),
        ).pack(anchor="w", pady=(12, 3))
        tk.Label(
            rules,
            text="UP / BUY means both filters passed. NOT UP / NO BUY means a filter failed; it does not predict a fall or mean short the stock.",
            bg=CARD, fg=TEXT, justify="left", wraplength=290,
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        metrics = tk.Frame(main, bg=BG)
        metrics.pack(fill="x", pady=(16, 16))
        self.metric_values: dict[str, tk.Label] = {}
        self.metric_details: dict[str, tk.Label] = {}
        for key, title_text in (
            ("aapl_return", "AAPL · LAST 10 SESSIONS"),
            ("spy_return", "SPY · LAST 10 SESSIONS"),
            ("sma_gap", "AAPL CLOSE vs. SMA20"),
        ):
            metric = self._card(metrics, padx=19, pady=16)
            metric.pack(side="left", fill="x", expand=True, padx=(0, 12))
            tk.Label(
                metric, text=title_text, bg=CARD, fg=MUTED,
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w")
            value = tk.Label(
                metric, text="—", bg=CARD, fg=TEXT,
                font=("Segoe UI", 21, "bold"),
            )
            value.pack(anchor="w", pady=(5, 0))
            self.metric_values[key] = value
            detail = tk.Label(metric, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8))
            detail.pack(anchor="w", pady=(2, 0))
            self.metric_details[key] = detail

        chart_card = self._card(main, padx=19, pady=16)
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
        self.figure = Figure(figsize=(9, 2.6), dpi=100, facecolor=CARD)
        self.axis = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_card)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self._draw_empty_chart()

        footer = tk.Frame(main, bg=BG)
        footer.pack(fill="x", pady=(8, 4), before=chart_card)
        self.data_status = tk.Label(
            footer, text="Data status: waiting for Yahoo Finance…", bg=BG,
            fg=MUTED, anchor="w", font=("Segoe UI", 9),
        )
        self.data_status.pack(side="left", fill="x", expand=True)
        tk.Label(
            footer, text="No backtest results are shown in this first-signal app.",
            bg=BG, fg=MUTED, anchor="e", font=("Segoe UI", 8),
        ).pack(side="right", padx=(12, 0))
        self._responsive_labels = (self.explanation_label, self.data_status)

    def _schedule_responsive_layout(self, event: tk.Event) -> None:
        if event.widget is not self.root:
            return
        if self._resize_job is not None:
            self.root.after_cancel(self._resize_job)
        self._resize_job = self.root.after(120, self._apply_responsive_layout)

    def _apply_responsive_layout(self) -> None:
        self._resize_job = None
        width = max(self.root.winfo_width(), 900)
        self.main.configure(padx=22 if width < 1040 else 32)
        self._responsive_labels[0].configure(wraplength=max(360, width - 440))
        self._responsive_labels[1].configure(wraplength=max(420, width - 430))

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
        self.call_label.configure(text="UPDATING…", fg=BLUE)
        self.as_of_label.configure(text="Checking the latest completed session…")
        self.explanation_label.configure(text="The signal will refresh when the data check finishes.")
        self.data_status.configure(text="DATA STATUS · FETCHING ADJUSTED DAILY PRICES", fg=BLUE)
        threading.Thread(target=self._load, args=(force,), daemon=True).start()

    def _load(self, force: bool) -> None:
        try:
            snapshot = load_market_data(force_refresh=force)
            signal = compute_signal(snapshot.prices)
            indicators = add_indicators(snapshot.prices)
            self.root.after(0, self._render, snapshot, signal, indicators)
        except (RuntimeError, OSError) as error:
            # Provider/network failures are distinct from unusable price history.
            self.root.after(0, self._show_error, str(error), "ERROR")
        except (ValueError, KeyError) as error:
            self.root.after(0, self._show_error, str(error), "UNAVAILABLE")

    def _show_error(self, message: str, state: str) -> None:
        self.busy = False
        self.refresh_button.configure(state="normal")
        is_error = state == "ERROR"
        color = RED if is_error else GOLD
        headline = "DATA ERROR" if is_error else "DATA UNAVAILABLE"
        detail = (
            "The price request failed; no signal was calculated."
            if is_error
            else "The returned price history was not usable; no signal was calculated."
        )
        self.call_label.configure(text=headline, fg=color)
        self.as_of_label.configure(text=detail)
        self.explanation_label.configure(text=message)
        for value in self.metric_values.values():
            value.configure(text="—", fg=MUTED)
        for metric_detail in self.metric_details.values():
            metric_detail.configure(text="")
        self.rs_status.configure(text="N/A", bg=CARD_ALT, fg=MUTED)
        self.sma_status.configure(text="N/A", bg=CARD_ALT, fg=MUTED)
        self.data_status.configure(
            text=f"DATA STATUS · {state} · Check the connection or data, then refresh",
            fg=color,
        )
        self._draw_empty_chart()

    def _render(self, snapshot: MarketSnapshot, signal: Signal, indicators) -> None:
        self.busy = False
        self.refresh_button.configure(state="normal")
        self.call_label.configure(
            text=signal.label,
            fg=GOLD if snapshot.stale else (GREEN if signal.buy else RED),
        )
        freshness = "STALE SAVED DATA · " if snapshot.stale else ""
        self.as_of_label.configure(
            text=f"{freshness}Signal after {signal.as_of.strftime('%A, %d %b %Y')} close · applies to the next U.S. trading session"
        )
        self.explanation_label.configure(text=signal.explanation)
        self._set_rule(self.rs_status, signal.relative_strength_pass)
        self._set_rule(self.sma_status, signal.trend_filter_pass)
        gap = (signal.aapl_close / signal.sma20) - 1
        self.metric_values["aapl_return"].configure(
            text=f"{signal.aapl_return_10:+.2%}",
            fg=GREEN if signal.aapl_return_10 >= 0 else RED,
        )
        self.metric_details["aapl_return"].configure(text="AAPL adjusted return over 10 sessions")
        self.metric_values["spy_return"].configure(
            text=f"{signal.spy_return_10:+.2%}",
            fg=GREEN if signal.spy_return_10 >= 0 else RED,
        )
        self.metric_details["spy_return"].configure(text="SPY adjusted return over 10 sessions")
        self.metric_values["sma_gap"].configure(
            text=f"{gap:+.2%}", fg=GREEN if gap > 0 else RED
        )
        self.metric_details["sma_gap"].configure(
            text=f"Close ${signal.aapl_close:,.2f} · SMA20 ${signal.sma20:,.2f}"
        )
        self._draw_price_chart(indicators)
        local_time = snapshot.fetched_at.astimezone().strftime("%d %b %Y, %I:%M %p %Z")
        if snapshot.stale:
            state, color = "STALE CACHE", GOLD
        elif "cache" in snapshot.note.lower():
            state, color = "CACHED", BLUE
        else:
            state, color = "FETCHED", GREEN
        status = (
            f"DATA STATUS · {state} · Yahoo Finance · retrieved {local_time} · "
            f"{len(snapshot.prices)} completed shared sessions · {snapshot.note}"
        )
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
            view.index, view["AAPL_Close"], color=BLUE, linewidth=2.35,
            label="AAPL adjusted close",
        )
        self.axis.plot(
            view.index, view["AAPL_SMA20"], color=TEAL, linewidth=1.8,
            label="20-session SMA",
        )
        self.axis.grid(axis="y", color=BORDER, linewidth=0.75, alpha=0.75)
        self.axis.tick_params(colors=MUTED, labelsize=9, length=0, pad=8)
        for spine in self.axis.spines.values():
            spine.set_color(BORDER)
        self.axis.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
        self.axis.margins(x=0.015, y=0.12)
        self.axis.xaxis.set_major_locator(mdates.AutoDateLocator(maxticks=7))
        self.axis.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
        legend = self.axis.legend(
            loc="upper left", frameon=False, fontsize=9,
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
