"""
Towbar Size Matching Desk
A standalone Tkinter application for matching aircraft nose-gear pin sockets
to compatible towbar connector models.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import datetime

# ---------------------------------------------------------------------------
# Data Model
# ---------------------------------------------------------------------------

AIRCRAFT_DATA = {
    "Regional Jet (CRJ-200/700/900)": {
        "category": "Regional Jet",
        "examples": "CRJ-200, CRJ-700, CRJ-900",
        "nose_gear_pin_diameter_mm": 50.8,
        "nose_gear_pin_length_mm": 120,
        "max_tow_weight_kg": 24000,
        "socket_type": "Single-Pin NATO",
        "notes": "Light regional aircraft; compact towbar connector required.",
    },
    "Narrowbody (A320/B737 family)": {
        "category": "Narrowbody",
        "examples": "A319, A320, A321, B737-700/800/900",
        "nose_gear_pin_diameter_mm": 63.5,
        "nose_gear_pin_length_mm": 150,
        "max_tow_weight_kg": 78000,
        "socket_type": "Single-Pin ICAO Cat-B",
        "notes": "Most common commercial narrowbody; standard ICAO Cat-B socket.",
    },
    "Widebody (A330/B777 family)": {
        "category": "Widebody",
        "examples": "A330-200/300, B767, B777-200/300",
        "nose_gear_pin_diameter_mm": 88.9,
        "nose_gear_pin_length_mm": 200,
        "max_tow_weight_kg": 230000,
        "socket_type": "Dual-Pin ICAO Cat-C",
        "notes": "Wide-body twin-aisle; reinforced dual-pin connector required.",
    },
    "Heavy / VLA (A380/B747 family)": {
        "category": "Heavy / VLA",
        "examples": "A380, B747-400/8, B748F",
        "nose_gear_pin_diameter_mm": 114.3,
        "nose_gear_pin_length_mm": 250,
        "max_tow_weight_kg": 560000,
        "socket_type": "Dual-Pin ICAO Cat-D",
        "notes": "Very large aircraft; heavy-duty towhead with 114 mm pin required.",
    },
}

TOWBAR_DATA = {
    "TB-50 Compact (50 mm)": {
        "model": "TB-50 Compact",
        "pin_diameter_mm": 50.8,
        "pin_length_mm": 120,
        "max_tow_weight_kg": 30000,
        "socket_type": "Single-Pin NATO",
        "weight_kg": 38,
        "manufacturer": "Tronair",
        "notes": "Lightweight aluminium towbar for regional jets.",
    },
    "TB-63 Standard (63 mm)": {
        "model": "TB-63 Standard",
        "pin_diameter_mm": 63.5,
        "pin_length_mm": 150,
        "max_tow_weight_kg": 90000,
        "socket_type": "Single-Pin ICAO Cat-B",
        "weight_kg": 72,
        "manufacturer": "Lektro",
        "notes": "Industry-standard narrowbody towbar; ICAO Cat-B compliant.",
    },
    "TB-63 Heavy-Duty (63 mm+)": {
        "model": "TB-63 Heavy-Duty",
        "pin_diameter_mm": 63.5,
        "pin_length_mm": 155,
        "max_tow_weight_kg": 95000,
        "socket_type": "Single-Pin ICAO Cat-B",
        "weight_kg": 85,
        "manufacturer": "JBT AeroTech",
        "notes": "Reinforced variant for high-cycle narrowbody operations.",
    },
    "TB-89 Widebody (89 mm)": {
        "model": "TB-89 Widebody",
        "pin_diameter_mm": 88.9,
        "pin_length_mm": 200,
        "max_tow_weight_kg": 250000,
        "socket_type": "Dual-Pin ICAO Cat-C",
        "weight_kg": 145,
        "manufacturer": "Tronair",
        "notes": "Dual-pin connector for widebody twin-aisle aircraft.",
    },
    "TB-114 Super-Heavy (114 mm)": {
        "model": "TB-114 Super-Heavy",
        "pin_diameter_mm": 114.3,
        "pin_length_mm": 250,
        "max_tow_weight_kg": 600000,
        "socket_type": "Dual-Pin ICAO Cat-D",
        "weight_kg": 310,
        "manufacturer": "JBT AeroTech",
        "notes": "Heavy-duty towbar for VLA / super-heavy aircraft.",
    },
    "TB-Universal Adapter": {
        "model": "TB-Universal Adapter",
        "pin_diameter_mm": 63.5,
        "pin_length_mm": 150,
        "max_tow_weight_kg": 80000,
        "socket_type": "Single-Pin ICAO Cat-B",
        "weight_kg": 90,
        "manufacturer": "Malabar",
        "notes": "Adapter kit — fits Cat-B only despite 'universal' branding.",
    },
}

# Tolerance window (mm) for pin-diameter matching
PIN_DIAMETER_TOLERANCE_MM = 1.0
PIN_LENGTH_TOLERANCE_MM = 10.0


# ---------------------------------------------------------------------------
# Validation Engine
# ---------------------------------------------------------------------------

class CompatibilityEngine:
    """Checks whether a towbar is compatible with an aircraft's nose-gear spec."""

    @staticmethod
    def validate(aircraft_name: str, towbar_name: str) -> dict:
        aircraft = AIRCRAFT_DATA[aircraft_name]
        towbar = TOWBAR_DATA[towbar_name]

        checks = {}

        # 1. Pin diameter check
        d_diff = abs(towbar["pin_diameter_mm"] - aircraft["nose_gear_pin_diameter_mm"])
        checks["pin_diameter"] = {
            "label": "Pin Diameter",
            "aircraft_value": f"{aircraft['nose_gear_pin_diameter_mm']} mm",
            "towbar_value": f"{towbar['pin_diameter_mm']} mm",
            "pass": d_diff <= PIN_DIAMETER_TOLERANCE_MM,
            "detail": (
                f"Difference {d_diff:.1f} mm — within {PIN_DIAMETER_TOLERANCE_MM} mm tolerance."
                if d_diff <= PIN_DIAMETER_TOLERANCE_MM
                else f"Mismatch by {d_diff:.1f} mm — exceeds {PIN_DIAMETER_TOLERANCE_MM} mm tolerance."
            ),
        }

        # 2. Pin length check
        l_diff = abs(towbar["pin_length_mm"] - aircraft["nose_gear_pin_length_mm"])
        checks["pin_length"] = {
            "label": "Pin Length",
            "aircraft_value": f"{aircraft['nose_gear_pin_length_mm']} mm",
            "towbar_value": f"{towbar['pin_length_mm']} mm",
            "pass": l_diff <= PIN_LENGTH_TOLERANCE_MM,
            "detail": (
                f"Difference {l_diff:.1f} mm — within {PIN_LENGTH_TOLERANCE_MM} mm tolerance."
                if l_diff <= PIN_LENGTH_TOLERANCE_MM
                else f"Mismatch by {l_diff:.1f} mm — exceeds {PIN_LENGTH_TOLERANCE_MM} mm tolerance."
            ),
        }

        # 3. Socket type check
        socket_match = towbar["socket_type"] == aircraft["socket_type"]
        checks["socket_type"] = {
            "label": "Socket Type",
            "aircraft_value": aircraft["socket_type"],
            "towbar_value": towbar["socket_type"],
            "pass": socket_match,
            "detail": "Socket types match." if socket_match else "Socket type mismatch.",
        }

        # 4. Weight rating check
        weight_ok = towbar["max_tow_weight_kg"] >= aircraft["max_tow_weight_kg"]
        checks["weight_rating"] = {
            "label": "Weight Rating",
            "aircraft_value": f"{aircraft['max_tow_weight_kg']:,} kg",
            "towbar_value": f"{towbar['max_tow_weight_kg']:,} kg",
            "pass": weight_ok,
            "detail": (
                f"Towbar rated {towbar['max_tow_weight_kg']:,} kg ≥ aircraft {aircraft['max_tow_weight_kg']:,} kg."
                if weight_ok
                else f"Towbar underrated: {towbar['max_tow_weight_kg']:,} kg < aircraft {aircraft['max_tow_weight_kg']:,} kg."
            ),
        }

        all_pass = all(c["pass"] for c in checks.values())
        return {
            "aircraft_name": aircraft_name,
            "towbar_name": towbar_name,
            "overall": "COMPATIBLE" if all_pass else "INCOMPATIBLE",
            "checks": checks,
            "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        }


# ---------------------------------------------------------------------------
# UI Components
# ---------------------------------------------------------------------------

PALETTE = {
    "bg":          "#1e2228",
    "surface":     "#262c35",
    "surface2":    "#2e3540",
    "border":      "#3a4150",
    "accent":      "#3b82d4",
    "accent2":     "#7c5cd8",
    "text":        "#e8eaf0",
    "muted":       "#8892a4",
    "pass_bg":     "#1a3a2a",
    "pass_fg":     "#4ade80",
    "fail_bg":     "#3a1a1a",
    "fail_fg":     "#f87171",
    "warn_fg":     "#fbbf24",
    "header_bg":   "#1a1f26",
}

FONT_FAMILY = "Segoe UI"


class AircraftPanel(tk.Frame):
    """Left panel: aircraft category selector and detail card."""

    def __init__(self, parent, on_select, **kwargs):
        super().__init__(parent, bg=PALETTE["surface"], **kwargs)
        self._on_select = on_select
        self._selected_var = tk.StringVar(value="")
        self._buttons = {}
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=PALETTE["header_bg"])
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="✈  AIRCRAFT SELECTOR", bg=PALETTE["header_bg"],
            fg=PALETTE["accent"], font=(FONT_FAMILY, 10, "bold"), pady=10, padx=14
        ).pack(anchor="w")

        # Separator
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")

        # Scroll-able card list
        container = tk.Frame(self, bg=PALETTE["surface"])
        container.pack(fill="both", expand=True, padx=10, pady=10)

        for name, spec in AIRCRAFT_DATA.items():
            self._make_card(container, name, spec)

        # Detail area
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")
        self._detail_frame = tk.Frame(self, bg=PALETTE["surface2"], padx=12, pady=10)
        self._detail_frame.pack(fill="x")
        self._detail_label = tk.Label(
            self._detail_frame, text="Select an aircraft to view specs.",
            bg=PALETTE["surface2"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 9), wraplength=240, justify="left"
        )
        self._detail_label.pack(anchor="w")

    def _make_card(self, parent, name, spec):
        card = tk.Frame(
            parent, bg=PALETTE["surface2"], cursor="hand2",
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        card.pack(fill="x", pady=4)

        inner = tk.Frame(card, bg=PALETTE["surface2"], padx=10, pady=8)
        inner.pack(fill="x")

        cat_colors = {
            "Regional Jet":  "#06b6d4",
            "Narrowbody":    "#3b82d4",
            "Widebody":      "#7c5cd8",
            "Heavy / VLA":   "#f97316",
        }
        badge_color = cat_colors.get(spec["category"], PALETTE["accent"])

        tk.Label(
            inner, text=spec["category"].upper(), bg=PALETTE["surface2"],
            fg=badge_color, font=(FONT_FAMILY, 7, "bold")
        ).pack(anchor="w")

        tk.Label(
            inner, text=name, bg=PALETTE["surface2"],
            fg=PALETTE["text"], font=(FONT_FAMILY, 10, "bold"), wraplength=230, justify="left"
        ).pack(anchor="w")

        tk.Label(
            inner, text=f"Pin ⌀ {spec['nose_gear_pin_diameter_mm']} mm  ·  {spec['socket_type']}",
            bg=PALETTE["surface2"], fg=PALETTE["muted"], font=(FONT_FAMILY, 8)
        ).pack(anchor="w")

        self._buttons[name] = card
        for widget in (card, inner) + tuple(inner.winfo_children()):
            widget.bind("<Button-1>", lambda e, n=name: self._select(n))
        card.bind("<Enter>", lambda e, c=card: c.config(highlightbackground=PALETTE["accent"]))
        card.bind("<Leave>", lambda e, c=card, n=name: c.config(
            highlightbackground=PALETTE["accent"] if self._selected_var.get() == n else PALETTE["border"]
        ))

    def _select(self, name):
        # Reset all cards
        for n, card in self._buttons.items():
            card.config(
                bg=PALETTE["surface2"],
                highlightbackground=PALETTE["border"]
            )
            for w in card.winfo_children():
                w.config(bg=PALETTE["surface2"])
                for ww in w.winfo_children():
                    ww.config(bg=PALETTE["surface2"])

        # Highlight selected
        card = self._buttons[name]
        card.config(bg=PALETTE["surface"], highlightbackground=PALETTE["accent"])
        for w in card.winfo_children():
            w.config(bg=PALETTE["surface"])
            for ww in w.winfo_children():
                ww.config(bg=PALETTE["surface"])

        self._selected_var.set(name)
        self._show_detail(name)
        self._on_select(name)

    def _show_detail(self, name):
        spec = AIRCRAFT_DATA[name]
        text = (
            f"Examples: {spec['examples']}\n"
            f"Max Tow Weight: {spec['max_tow_weight_kg']:,} kg\n"
            f"Pin Ø: {spec['nose_gear_pin_diameter_mm']} mm  |  Length: {spec['nose_gear_pin_length_mm']} mm\n"
            f"Socket: {spec['socket_type']}\n\n"
            f"{spec['notes']}"
        )
        self._detail_label.config(text=text, fg=PALETTE["text"])

    def get_selected(self):
        return self._selected_var.get() or None

    def reset(self):
        self._selected_var.set("")
        for n, card in self._buttons.items():
            card.config(bg=PALETTE["surface2"], highlightbackground=PALETTE["border"])
            for w in card.winfo_children():
                w.config(bg=PALETTE["surface2"])
                for ww in w.winfo_children():
                    ww.config(bg=PALETTE["surface2"])
        self._detail_label.config(
            text="Select an aircraft to view specs.", fg=PALETTE["muted"]
        )


class TowbarPanel(tk.Frame):
    """Right sidebar: towbar model list with spec details."""

    def __init__(self, parent, on_select, **kwargs):
        super().__init__(parent, bg=PALETTE["surface"], **kwargs)
        self._on_select = on_select
        self._selected_var = tk.StringVar(value="")
        self._buttons = {}
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=PALETTE["header_bg"])
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="🔩  TOWBAR OPTIONS", bg=PALETTE["header_bg"],
            fg=PALETTE["accent2"], font=(FONT_FAMILY, 10, "bold"), pady=10, padx=14
        ).pack(anchor="w")

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")

        container = tk.Frame(self, bg=PALETTE["surface"])
        container.pack(fill="both", expand=True, padx=10, pady=10)

        for name, spec in TOWBAR_DATA.items():
            self._make_card(container, name, spec)

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")
        self._detail_frame = tk.Frame(self, bg=PALETTE["surface2"], padx=12, pady=10)
        self._detail_frame.pack(fill="x")
        self._detail_label = tk.Label(
            self._detail_frame, text="Select a towbar to view specs.",
            bg=PALETTE["surface2"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 9), wraplength=220, justify="left"
        )
        self._detail_label.pack(anchor="w")

    def _make_card(self, parent, name, spec):
        card = tk.Frame(
            parent, bg=PALETTE["surface2"], cursor="hand2",
            highlightthickness=1, highlightbackground=PALETTE["border"]
        )
        card.pack(fill="x", pady=4)

        inner = tk.Frame(card, bg=PALETTE["surface2"], padx=10, pady=8)
        inner.pack(fill="x")

        tk.Label(
            inner, text=spec["manufacturer"].upper(), bg=PALETTE["surface2"],
            fg=PALETTE["accent2"], font=(FONT_FAMILY, 7, "bold")
        ).pack(anchor="w")
        tk.Label(
            inner, text=name, bg=PALETTE["surface2"],
            fg=PALETTE["text"], font=(FONT_FAMILY, 10, "bold"), wraplength=200, justify="left"
        ).pack(anchor="w")
        tk.Label(
            inner, text=f"Pin ⌀ {spec['pin_diameter_mm']} mm  ·  Max {spec['max_tow_weight_kg']:,} kg",
            bg=PALETTE["surface2"], fg=PALETTE["muted"], font=(FONT_FAMILY, 8)
        ).pack(anchor="w")

        self._buttons[name] = card
        for widget in (card, inner) + tuple(inner.winfo_children()):
            widget.bind("<Button-1>", lambda e, n=name: self._select(n))
        card.bind("<Enter>", lambda e, c=card: c.config(highlightbackground=PALETTE["accent2"]))
        card.bind("<Leave>", lambda e, c=card, n=name: c.config(
            highlightbackground=PALETTE["accent2"] if self._selected_var.get() == n else PALETTE["border"]
        ))

    def _select(self, name):
        for n, card in self._buttons.items():
            card.config(bg=PALETTE["surface2"], highlightbackground=PALETTE["border"])
            for w in card.winfo_children():
                w.config(bg=PALETTE["surface2"])
                for ww in w.winfo_children():
                    ww.config(bg=PALETTE["surface2"])

        card = self._buttons[name]
        card.config(bg=PALETTE["surface"], highlightbackground=PALETTE["accent2"])
        for w in card.winfo_children():
            w.config(bg=PALETTE["surface"])
            for ww in w.winfo_children():
                ww.config(bg=PALETTE["surface"])

        self._selected_var.set(name)
        self._show_detail(name)
        self._on_select(name)

    def _show_detail(self, name):
        spec = TOWBAR_DATA[name]
        text = (
            f"Model: {spec['model']}\n"
            f"Manufacturer: {spec['manufacturer']}\n"
            f"Pin Ø: {spec['pin_diameter_mm']} mm  |  Length: {spec['pin_length_mm']} mm\n"
            f"Max Tow Weight: {spec['max_tow_weight_kg']:,} kg\n"
            f"Towbar Weight: {spec['weight_kg']} kg\n"
            f"Socket: {spec['socket_type']}\n\n"
            f"{spec['notes']}"
        )
        self._detail_label.config(text=text, fg=PALETTE["text"])

    def get_selected(self):
        return self._selected_var.get() or None

    def reset(self):
        self._selected_var.set("")
        for n, card in self._buttons.items():
            card.config(bg=PALETTE["surface2"], highlightbackground=PALETTE["border"])
            for w in card.winfo_children():
                w.config(bg=PALETTE["surface2"])
                for ww in w.winfo_children():
                    ww.config(bg=PALETTE["surface2"])
        self._detail_label.config(
            text="Select a towbar to view specs.", fg=PALETTE["muted"]
        )


class ResultPanel(tk.Frame):
    """Centre panel: displays compatibility check results."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=PALETTE["bg"], **kwargs)
        self._last_result = None
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=PALETTE["header_bg"])
        hdr.pack(fill="x")
        tk.Label(
            hdr, text="🔍  FIT RESULT VALIDATION", bg=PALETTE["header_bg"],
            fg=PALETTE["warn_fg"], font=(FONT_FAMILY, 10, "bold"), pady=10, padx=14
        ).pack(anchor="w")
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")

        # Verdict banner
        self._verdict_frame = tk.Frame(self, bg=PALETTE["bg"], pady=16)
        self._verdict_frame.pack(fill="x", padx=20)
        self._verdict_label = tk.Label(
            self._verdict_frame, text="— No Test Run —",
            bg=PALETTE["bg"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 18, "bold")
        )
        self._verdict_label.pack()
        self._verdict_sub = tk.Label(
            self._verdict_frame, text="Select an aircraft and towbar, then click Test Towbar.",
            bg=PALETTE["bg"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 9), wraplength=440
        )
        self._verdict_sub.pack()

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x", padx=20)

        # Check rows container
        self._checks_frame = tk.Frame(self, bg=PALETTE["bg"])
        self._checks_frame.pack(fill="both", expand=True, padx=20, pady=12)

        self._show_placeholder()

    def _show_placeholder(self):
        for w in self._checks_frame.winfo_children():
            w.destroy()
        tk.Label(
            self._checks_frame,
            text="Compatibility checks will appear here after running a test.",
            bg=PALETTE["bg"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 9), justify="center"
        ).pack(expand=True)

    def _check_row(self, parent, check, row):
        bg = PALETTE["pass_bg"] if check["pass"] else PALETTE["fail_bg"]
        fg = PALETTE["pass_fg"] if check["pass"] else PALETTE["fail_fg"]
        icon = "✔" if check["pass"] else "✘"

        row_frame = tk.Frame(parent, bg=bg, highlightthickness=1,
                             highlightbackground=PALETTE["border"])
        row_frame.grid(row=row, column=0, columnspan=4, sticky="ew", pady=3)

        tk.Label(row_frame, text=icon, bg=bg, fg=fg,
                 font=(FONT_FAMILY, 13, "bold"), width=3).grid(row=0, column=0, padx=(10, 4), pady=8)

        tk.Label(row_frame, text=check["label"], bg=bg, fg=PALETTE["text"],
                 font=(FONT_FAMILY, 9, "bold"), width=14, anchor="w").grid(row=0, column=1, padx=4)

        vals = tk.Frame(row_frame, bg=bg)
        vals.grid(row=0, column=2, padx=8, sticky="w")
        tk.Label(vals, text=f"Aircraft: {check['aircraft_value']}", bg=bg,
                 fg=PALETTE["muted"], font=(FONT_FAMILY, 8)).pack(anchor="w")
        tk.Label(vals, text=f"Towbar:   {check['towbar_value']}", bg=bg,
                 fg=PALETTE["muted"], font=(FONT_FAMILY, 8)).pack(anchor="w")

        tk.Label(row_frame, text=check["detail"], bg=bg, fg=fg,
                 font=(FONT_FAMILY, 8), wraplength=200, justify="left").grid(row=0, column=3, padx=(4, 10))

        parent.columnconfigure(3, weight=1)

    def show_result(self, result: dict):
        self._last_result = result
        overall = result["overall"]
        is_ok = overall == "COMPATIBLE"

        # Verdict
        v_bg = PALETTE["pass_bg"] if is_ok else PALETTE["fail_bg"]
        v_fg = PALETTE["pass_fg"] if is_ok else PALETTE["fail_fg"]
        icon = "✔  COMPATIBLE" if is_ok else "✘  INCOMPATIBLE"
        self._verdict_label.config(text=icon, fg=v_fg)
        self._verdict_sub.config(
            text=f"{result['aircraft_name']}  ←→  {result['towbar_name']}",
            fg=PALETTE["muted"]
        )

        # Check rows
        for w in self._checks_frame.winfo_children():
            w.destroy()
        for i, (key, check) in enumerate(result["checks"].items()):
            self._check_row(self._checks_frame, check, i)

    def get_last_result(self):
        return self._last_result

    def reset(self):
        self._last_result = None
        self._verdict_label.config(text="— No Test Run —", fg=PALETTE["muted"])
        self._verdict_sub.config(
            text="Select an aircraft and towbar, then click Test Towbar.",
            fg=PALETTE["muted"]
        )
        self._show_placeholder()


class ControlBar(tk.Frame):
    """Bottom control bar with action buttons."""

    def __init__(self, parent, cmd_test, cmd_reset, cmd_export, **kwargs):
        super().__init__(parent, bg=PALETTE["header_bg"], pady=10, padx=16, **kwargs)
        self._build(cmd_test, cmd_reset, cmd_export)

    def _make_btn(self, text, color, command):
        btn = tk.Button(
            self, text=text, command=command,
            bg=color, fg=PALETTE["text"],
            font=(FONT_FAMILY, 9, "bold"),
            relief="flat", cursor="hand2",
            padx=16, pady=7,
            activebackground=PALETTE["border"],
            activeforeground=PALETTE["text"],
        )
        btn.pack(side="left", padx=6)
        return btn

    def _build(self, cmd_test, cmd_reset, cmd_export):
        self._make_btn("▶  Test Towbar", PALETTE["accent"], cmd_test)
        self._make_btn("↺  Reset Desk", PALETTE["surface2"], cmd_reset)
        self._make_btn("⬇  Export Report", PALETTE["accent2"], cmd_export)

        tk.Label(
            self, text="Towbar Size Matching Desk  v1.0",
            bg=PALETTE["header_bg"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 8)
        ).pack(side="right", padx=8)


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------

class TowbarMatchingDesk(tk.Tk):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.title("Towbar Size Matching Desk")
        self.configure(bg=PALETTE["bg"])
        self.minsize(1100, 680)
        self.geometry("1200x740")
        self._engine = CompatibilityEngine()
        self._build_ui()
        self._center_window()

    def _center_window(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        ww = self.winfo_width()
        wh = self.winfo_height()
        self.geometry(f"{ww}x{wh}+{(sw - ww) // 2}+{(sh - wh) // 2}")

    def _build_ui(self):
        # Title bar
        title_bar = tk.Frame(self, bg=PALETTE["header_bg"], pady=0)
        title_bar.pack(fill="x")

        logo_frame = tk.Frame(title_bar, bg=PALETTE["header_bg"], padx=18, pady=12)
        logo_frame.pack(side="left")
        tk.Label(
            logo_frame, text="⚙", bg=PALETTE["header_bg"],
            fg=PALETTE["accent"], font=(FONT_FAMILY, 18)
        ).pack(side="left", padx=(0, 8))
        tk.Label(
            logo_frame, text="Towbar Size Matching Desk",
            bg=PALETTE["header_bg"], fg=PALETTE["text"],
            font=(FONT_FAMILY, 14, "bold")
        ).pack(side="left")
        tk.Label(
            logo_frame, text="Ground Support Equipment Compatibility Tool",
            bg=PALETTE["header_bg"], fg=PALETTE["muted"],
            font=(FONT_FAMILY, 9)
        ).pack(side="left", padx=(12, 0))

        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")

        # Main 3-column layout
        main = tk.Frame(self, bg=PALETTE["bg"])
        main.pack(fill="both", expand=True)

        # Left: Aircraft panel (fixed width)
        self._aircraft_panel = AircraftPanel(
            main, on_select=self._on_aircraft_select, width=270
        )
        self._aircraft_panel.pack(side="left", fill="y")
        tk.Frame(main, bg=PALETTE["border"], width=1).pack(side="left", fill="y")

        # Centre: Result panel (expands)
        self._result_panel = ResultPanel(main)
        self._result_panel.pack(side="left", fill="both", expand=True)
        tk.Frame(main, bg=PALETTE["border"], width=1).pack(side="right", fill="y")

        # Right: Towbar panel (fixed width)
        self._towbar_panel = TowbarPanel(
            main, on_select=self._on_towbar_select, width=255
        )
        self._towbar_panel.pack(side="right", fill="y")

        # Bottom control bar
        tk.Frame(self, bg=PALETTE["border"], height=1).pack(fill="x")
        self._control_bar = ControlBar(
            self,
            cmd_test=self._cmd_test,
            cmd_reset=self._cmd_reset,
            cmd_export=self._cmd_export,
        )
        self._control_bar.pack(fill="x", side="bottom")

    # ------------------------------------------------------------------
    # Event Handlers
    # ------------------------------------------------------------------

    def _on_aircraft_select(self, name: str):
        """Auto-run validation if both selections are present."""
        if self._towbar_panel.get_selected():
            self._run_validation()

    def _on_towbar_select(self, name: str):
        """Auto-run validation if both selections are present."""
        if self._aircraft_panel.get_selected():
            self._run_validation()

    def _run_validation(self):
        aircraft = self._aircraft_panel.get_selected()
        towbar = self._towbar_panel.get_selected()
        if aircraft and towbar:
            result = self._engine.validate(aircraft, towbar)
            self._result_panel.show_result(result)

    def _cmd_test(self):
        aircraft = self._aircraft_panel.get_selected()
        towbar = self._towbar_panel.get_selected()
        if not aircraft:
            messagebox.showwarning("No Aircraft Selected",
                                   "Please select an aircraft from the left panel.")
            return
        if not towbar:
            messagebox.showwarning("No Towbar Selected",
                                   "Please select a towbar from the right sidebar.")
            return
        self._run_validation()

    def _cmd_reset(self):
        self._aircraft_panel.reset()
        self._towbar_panel.reset()
        self._result_panel.reset()

    def _cmd_export(self):
        result = self._result_panel.get_last_result()
        if not result:
            messagebox.showwarning("No Results",
                                   "Run a compatibility test first before exporting.")
            return

        # Build structured report
        report = {
            "report_title": "Towbar Size Matching Desk — Compatibility Report",
            "generated_at": result["timestamp"],
            "aircraft": result["aircraft_name"],
            "towbar": result["towbar_name"],
            "overall_result": result["overall"],
            "checks": {
                key: {
                    "label": chk["label"],
                    "aircraft_value": chk["aircraft_value"],
                    "towbar_value": chk["towbar_value"],
                    "result": "PASS" if chk["pass"] else "FAIL",
                    "detail": chk["detail"],
                }
                for key, chk in result["checks"].items()
            },
            "aircraft_specs": AIRCRAFT_DATA.get(result["aircraft_name"], {}),
            "towbar_specs": TOWBAR_DATA.get(result["towbar_name"], {}),
        }

        default_name = (
            f"compatibility_report_"
            f"{result['aircraft_name'].split('(')[0].strip().replace(' ', '_').lower()}_"
            f"{result['towbar_name'].split(' ')[0].lower()}_"
            f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )

        path = filedialog.asksaveasfilename(
            title="Export Compatibility Report",
            initialfile=default_name,
            defaultextension=".json",
            filetypes=[("JSON Report", "*.json"), ("All Files", "*.*")],
        )
        if not path:
            return

        with open(path, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)

        messagebox.showinfo("Report Exported",
                            f"Compatibility report saved to:\n{path}")


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app = TowbarMatchingDesk()
    app.mainloop()
