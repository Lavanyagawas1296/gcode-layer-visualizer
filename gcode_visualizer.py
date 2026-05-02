import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import math

# ─────────────────────────────────────────
#  PART 1 — DATA EXTRACTION
# ─────────────────────────────────────────

def parse_gcode(filepath):
    """
    Parses a G-code file and extracts:
    - layers: dict of layer_number -> list of (x, y) points
    - z_heights: dict of layer_number -> z value
    """
    layers = {}
    z_heights = {}
    current_layer = None
    seen_z = []

    try:
        with open(filepath, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {filepath}")
    except Exception as e:
        raise Exception(f"Error reading file: {e}")

    for line in lines:
        line = line.strip()
        if not line or line.startswith(';') and not line.startswith(';LAYER:'):
            continue

        # Detect layer marker: ;LAYER:n
        layer_match = re.match(r';LAYER:(\d+)', line)
        if layer_match:
            current_layer = int(layer_match.group(1))
            if current_layer not in layers:
                layers[current_layer] = []
            continue

        if current_layer is None:
            continue

        # Detect Z height: Z<value>
        z_match = re.search(r'Z([-+]?\d*\.?\d+)', line)
        if z_match:
            z_val = float(z_match.group(1))
            if z_val not in seen_z:
                seen_z.append(z_val)
            z_heights[current_layer] = z_val
            continue

        # Detect G1 move with X Y coordinates
        if line.startswith('G1'):
            x_match = re.search(r'X([-+]?\d*\.?\d+)', line)
            y_match = re.search(r'Y([-+]?\d*\.?\d+)', line)
            if x_match and y_match:
                x = float(x_match.group(1))
                y = float(y_match.group(1))
                layers[current_layer].append((x, y))

    return layers, z_heights, seen_z


def print_summary(layers, z_heights, seen_z):
    print(f"\n{'='*40}")
    print(f"  PART 1 — DATA EXTRACTION SUMMARY")
    print(f"{'='*40}")
    print(f"  Total layers    : {len(layers)}")
    print(f"  Unique Z heights: {seen_z}")
    print(f"{'='*40}\n")


# ─────────────────────────────────────────
#  PART 2 — INTERACTIVE LAYER VIEWER
# ─────────────────────────────────────────

class GCodeViewer:
    def __init__(self, root, layers, z_heights):
        self.root = root
        self.layers = layers
        self.z_heights = z_heights
        self.layer_indices = sorted(layers.keys())
        self.current_index = 0

        self.root.title("G-Code Layer Visualizer")
        self.root.configure(bg="#0e0e10")
        self.root.resizable(True, True)

        self._build_ui()
        self._draw_layer()

    def _build_ui(self):
        # ── Header ──
        header = tk.Frame(self.root, bg="#0e0e10")
        header.pack(fill="x", padx=20, pady=(20, 10))

        tk.Label(header, text="G-Code Layer Visualizer",
                 font=("Courier", 16, "bold"),
                 bg="#0e0e10", fg="#afa9ec").pack(side="left")

        # ── Info bar ──
        self.info_frame = tk.Frame(self.root, bg="#1a1a1f", bd=0)
        self.info_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.layer_label = tk.Label(self.info_frame,
                                    text="", font=("Courier", 12),
                                    bg="#1a1a1f", fg="#f0f0f5", padx=16, pady=8)
        self.layer_label.pack(side="left")

        self.z_label = tk.Label(self.info_frame,
                                text="", font=("Courier", 12),
                                bg="#1a1a1f", fg="#5dcaa5", padx=16, pady=8)
        self.z_label.pack(side="left")

        self.points_label = tk.Label(self.info_frame,
                                     text="", font=("Courier", 12),
                                     bg="#1a1a1f", fg="#888899", padx=16, pady=8)
        self.points_label.pack(side="right")

        # ── Canvas ──
        self.canvas = tk.Canvas(self.root, width=560, height=460,
                                bg="#12121a", highlightthickness=1,
                                highlightbackground="#333340")
        self.canvas.pack(padx=20, pady=(0, 10))

        # ── Slider ──
        slider_frame = tk.Frame(self.root, bg="#0e0e10")
        slider_frame.pack(fill="x", padx=20, pady=(0, 8))

        tk.Label(slider_frame, text="Layer",
                 font=("Courier", 10), bg="#0e0e10",
                 fg="#888899").pack(side="left", padx=(0, 8))

        self.slider = ttk.Scale(slider_frame,
                                from_=0,
                                to=len(self.layer_indices) - 1,
                                orient="horizontal",
                                command=self._on_slider)
        self.slider.pack(side="left", fill="x", expand=True)

        # ── Buttons ──
        btn_frame = tk.Frame(self.root, bg="#0e0e10")
        btn_frame.pack(pady=(0, 20))

        btn_style = dict(font=("Courier", 11, "bold"),
                         bg="#1a1a1f", fg="#f0f0f5",
                         activebackground="#3c3489", activeforeground="#fff",
                         relief="flat", bd=0, padx=24, pady=10,
                         cursor="hand2")

        self.prev_btn = tk.Button(btn_frame, text="◀  Prev",
                                  command=self._prev, **btn_style)
        self.prev_btn.pack(side="left", padx=8)

        self.next_btn = tk.Button(btn_frame, text="Next  ▶",
                                  command=self._next, **btn_style)
        self.next_btn.pack(side="left", padx=8)

        # keyboard shortcuts
        self.root.bind("<Left>", lambda e: self._prev())
        self.root.bind("<Right>", lambda e: self._next())

    def _on_slider(self, val):
        idx = int(float(val))
        if idx != self.current_index:
            self.current_index = idx
            self._draw_layer()

    def _prev(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.slider.set(self.current_index)
            self._draw_layer()

    def _next(self):
        if self.current_index < len(self.layer_indices) - 1:
            self.current_index += 1
            self.slider.set(self.current_index)
            self._draw_layer()

    def _draw_layer(self):
        layer_num = self.layer_indices[self.current_index]
        points = self.layers[layer_num]
        z = self.z_heights.get(layer_num, "N/A")

        # update labels
        self.layer_label.config(text=f"Layer: {layer_num} / {self.layer_indices[-1]}")
        self.z_label.config(text=f"Z Height: {z} mm")
        self.points_label.config(text=f"Points: {len(points)}")

        self.canvas.delete("all")

        W = int(self.canvas['width'])
        H = int(self.canvas['height'])
        PAD = 60

        if not points:
            self.canvas.create_text(W // 2, H // 2,
                                    text="No coordinate data for this layer",
                                    fill="#888899", font=("Courier", 12))
            return

        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        range_x = max_x - min_x or 1
        range_y = max_y - min_y or 1

        def to_canvas(x, y):
            cx = PAD + (x - min_x) / range_x * (W - 2 * PAD)
            cy = H - PAD - (y - min_y) / range_y * (H - 2 * PAD)
            return cx, cy

        # draw grid lines (subtle)
        for i in range(5):
            x_line = PAD + i * (W - 2 * PAD) / 4
            y_line = PAD + i * (H - 2 * PAD) / 4
            self.canvas.create_line(x_line, PAD, x_line, H - PAD,
                                    fill="#1e1e2a", width=1)
            self.canvas.create_line(PAD, y_line, W - PAD, y_line,
                                    fill="#1e1e2a", width=1)

        # draw axis labels
        self.canvas.create_text(W // 2, H - 15,
                                 text="X", fill="#555566", font=("Courier", 10))
        self.canvas.create_text(15, H // 2,
                                 text="Y", fill="#555566", font=("Courier", 10))

        # draw path
        canvas_pts = [to_canvas(x, y) for x, y in points]

        for i in range(len(canvas_pts) - 1):
            x1, y1 = canvas_pts[i]
            x2, y2 = canvas_pts[i + 1]
            # color gradient: purple to teal
            ratio = i / max(len(canvas_pts) - 2, 1)
            r = int(127 + (93 - 127) * ratio)
            g = int(119 + (202 - 119) * ratio)
            b = int(221 + (165 - 221) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_line(x1, y1, x2, y2,
                                    fill=color, width=2.5, capstyle="round")

        # draw points
        for i, (cx, cy) in enumerate(canvas_pts):
            is_first = i == 0
            is_last = i == len(canvas_pts) - 1
            color = "#ef9f27" if is_first else ("#e24b4a" if is_last else "#7f77dd")
            r = 5 if (is_first or is_last) else 3
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                    fill=color, outline="")

        # legend
        legend_items = [
            ("#ef9f27", "Start"),
            ("#e24b4a", "End"),
            ("#7f77dd", "Path point"),
        ]
        for i, (color, label) in enumerate(legend_items):
            lx = W - 110
            ly = PAD + i * 22
            self.canvas.create_oval(lx, ly, lx + 8, ly + 8, fill=color, outline="")
            self.canvas.create_text(lx + 16, ly + 4, text=label,
                                     fill="#888899", font=("Courier", 9), anchor="w")

        # update button states
        self.prev_btn.config(state="normal" if self.current_index > 0 else "disabled")
        self.next_btn.config(state="normal" if self.current_index < len(self.layer_indices) - 1 else "disabled")


# ─────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────

def main():
    # Try to open file via dialog, fallback to hardcoded sample
    root_temp = tk.Tk()
    root_temp.withdraw()

    filepath = filedialog.askopenfilename(
        title="Select G-code file",
        filetypes=[("G-code files", "*.gcode *.txt *.nc"), ("All files", "*.*")]
    )
    root_temp.destroy()

    if not filepath:
        # Use bundled sample if user cancels
        import os
        filepath = os.path.join(os.path.dirname(__file__), "sample.gcode")
        if not os.path.exists(filepath):
            messagebox.showerror("Error", "No file selected and sample.gcode not found.")
            return

    try:
        layers, z_heights, seen_z = parse_gcode(filepath)
    except Exception as e:
        messagebox.showerror("Parse Error", str(e))
        return

    if not layers:
        messagebox.showerror("Error", "No layer data found in file.")
        return

    print_summary(layers, z_heights, seen_z)

    root = tk.Tk()
    app = GCodeViewer(root, layers, z_heights)
    root.mainloop()


if __name__ == "__main__":
    main()