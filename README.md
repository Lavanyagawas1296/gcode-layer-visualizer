# G-Code Layer Visualizer

## Overview
A Python-based tool that parses G-code files and provides an interactive 2D layer viewer. Built for the assessment task.

## Features
- Extracts total number of layers and unique Z heights (Part 1)
- Interactive 2D cross-section viewer per layer (Part 2)
- Slider + Prev/Next buttons + keyboard arrow keys to navigate layers
- Displays current layer number and Z height
- Color-coded path: start point (amber), end point (red), path (purple → teal gradient)
- Graceful error handling for malformed or missing lines

## Requirements
- Python 3.x (tkinter is included in standard library)
- No external libraries needed

## How to Run
```bash
python gcode_visualizer.py
```
A file dialog will open — select your `.gcode` or `.txt` file.
To use the bundled sample, just cancel the dialog (requires `sample.gcode` in same folder).

## Libraries Used
- `tkinter` — GUI and canvas rendering (standard library)
- `re` — regex for parsing G-code lines (standard library)

## Approach
1. Read the file line by line
2. Detect `;LAYER:n` markers to identify layer boundaries
3. Extract `Z` values for height, `X Y` coordinates from `G1` move commands
4. Render each layer's XY path on a tkinter canvas
5. Normalize coordinates to canvas size with padding

## Assumptions
- Layer markers follow `;LAYER:n` format exactly
- Z height appears as the first `G1 Z<value>` line after a layer marker
- Only `G1` commands with both X and Y are treated as coordinate data
- Lines without recognized patterns are silently skipped