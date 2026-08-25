# Helix Telemetry Visualization Changes

This note documents the repository changes made to support immersive telemetry
analysis from VS Code or a browser.

## Purpose

The original repository provided the simulator logic and CLI telemetry stream.
new changes add a local visual analysis path so generated telemetry can be
reviewed as a dashboard with route, attitude, sensor, fuel, navigation, and
timeline views.

## Changes Made

### Visual dashboard

- Added `tools/telemetry_dashboard.html`.
- Purpose: render JSONL telemetry as an interactive browser dashboard.
- Behavior:
  - Auto-loads `telemetry.jsonl` or `telemetry_10s.jsonl` when served from the
    repository root.
  - Provides a file picker for any exported JSONL telemetry file.
  - Highlights the flight path after the default `t >= 10s` threshold.
  - Shows route map, attitude horizon, sensor confidence, fuel, waypoint,
    radar, wind, and timeline charts.

### VS Code-friendly dashboard runner

- Added `tools/run_dashboard.py`.
- Purpose: provide one safe script to generate telemetry and serve the visual
  dashboard locally.
- Behavior:
  - Generates `telemetry.jsonl` using `HelixSimulator`.
  - Serves the repository through Python's built-in HTTP server.
  - Prints the dashboard URL immediately.
  - Keeps the server alive until stopped with `Ctrl+C`.
  - Chooses the requested port if available, otherwise tries nearby ports.

### VS Code launch configuration

- Added `.vscode/launch.json`.
- Purpose: make common workflows available through VS Code Run and Debug.
- Configurations:
  - `Helix: Dashboard`
  - `Helix: CLI telemetry`
  - `Helix: Generate telemetry JSONL`

### Direct simulator guard

- Updated `helix/simulator.py`.
- Purpose: prevent confusing crashes when VS Code runs the internal package
  module directly.
- Behavior: if launched directly, it now prints the correct entry points:
  `python main.py` or `python tools/run_dashboard.py`.

### README updates

- Updated `README.md`.
- Purpose: document the visual telemetry workflow and update the project layout.

### Git ignore update

- Updated `.gitignore`.
- Purpose: ignore the local `.vs/` folder created by Visual Studio tooling.
  This is machine-local workspace state and shoudlnt be  pushed.

## Verification Performed

The following checks passed after the changes:

```powershell
python -m unittest discover tests -v
python -m py_compile tools\run_dashboard.py helix\simulator.py
```

The dashboard runner was also smoke-tested by serving the dashboard and
confirming both of these returned HTTP 200:

```text
http://localhost:<port>/tools/telemetry_dashboard.html
http://localhost:<port>/telemetry.jsonl
```

## Local Usage

From the repository root:

```powershell
python tools\run_dashboard.py
```

Then open the URL printed in the terminal, usually:

```text
http://localhost:8765/tools/telemetry_dashboard.html
```

Stop the server with `Ctrl+C`.

## Push Workflow

Use this workflow to publish the changes to GitHub.

```powershell
cd C:\Users\Pavilion\source\repos\helix
git status --short
git add .gitignore README.md helix\simulator.py tools\run_dashboard.py tools\telemetry_dashboard.html .vscode\launch.json docs\telemetry_visualization_changes.md
git status --short
git commit -m "Add VS Code telemetry dashboard"
git push origin main
```

If Git asks you to authenticate, follow the GitHub browser or token prompt.

The configured remote is:

```text
origin https://github.com/Ayesha-A-Malik-ee/helix
```
