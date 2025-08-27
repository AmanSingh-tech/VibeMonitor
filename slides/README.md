Slides for VibeMontior Observability Demo

Files:
- index.html — Reveal.js slide deck (open in browser)
- speaker_notes.md — Full script and speaker notes for the 5-minute Loom

How to open the slides:

1) Open directly in browser (double-click `index.html`) or:

2) Serve locally and open (recommended to enable speaker notes in presenter mode):

```bash
cd /home/pendulum/vibemonitor/slides
python3 -m http.server 8001
# then open http://localhost:8001/index.html in your browser
```

Presenter notes: Press `s` in the Reveal.js deck to open speaker notes / presenter view (works with Reveal's built-in notes plugin).

Recording tips:
- Run the short traffic generator before switching to Grafana so panels populate quickly.
- Paste commands into the terminal before running so viewers can read them.
- Zoom the panel when highlighting p95 or a specific trace span.

If you want, I can also export these slides as a PDF or produce PNG images of each slide — say which format you prefer and I will generate them.
