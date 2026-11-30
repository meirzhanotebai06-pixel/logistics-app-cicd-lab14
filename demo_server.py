from __future__ import annotations

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote

BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "есептер_мен_нәтижелер"
ARTIFACTS_DIR = BASE_DIR / "ci_artifacts"
PORT = 8014

sys.path.insert(0, str(BASE_DIR))
from ci_engine.pipeline_runner import execute_pipeline

HTML_PAGE = """<!DOCTYPE html>
<html lang="kk">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>№14 ЛАБ — LogisticsApp CI/CD & Continuous Testing Demo</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { margin: 0; background: #0f172a; color: #e2e8f0; padding: 24px; }
    .container { max-width: 1200px; margin: 0 auto; }
    header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; border-bottom: 1px solid #334155; padding-bottom: 16px; margin-bottom: 18px; }
    h1 { margin: 0; font-size: 22px; color: #f8fafc; }
    .subtitle { color: #94a3b8; font-size: 14px; margin-top: 4px; }
    .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 18px; }
    .kpi { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 13px 15px; }
    .kpi .label { font-size: 11px; color: #94a3b8; text-transform: uppercase; }
    .kpi .val { font-size: 24px; font-weight: 700; margin-top: 5px; color: #38bdf8; }
    .controls { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 18px; }
    button { border: none; border-radius: 8px; padding: 11px 16px; font-size: 14px; font-weight: 600; cursor: pointer; color: #0f172a; background: #38bdf8; }
    button.green { background: #4ade80; }
    button.red { background: #f87171; color: #fff; }
    button.purple { background: #c084fc; }
    button:disabled { opacity: 0.5; cursor: wait; }
    .stages { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 10px; margin-bottom: 18px; }
    .stage-card { background: #1e293b; border: 1px solid #334155; border-radius: 9px; padding: 12px; }
    .stage-card.SUCCESS { border-color: #22c55e; background: #052e16; }
    .stage-card.FAILED { border-color: #ef4444; background: #450a0a; }
    .stage-card.BLOCKED { border-color: #f59e0b; background: #451a03; }
    .stage-title { font-size: 13px; font-weight: 700; }
    .stage-meta { font-size: 12px; color: #cbd5e1; margin-top: 4px; }
    .panel { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 16px; margin-bottom: 18px; }
    pre { margin: 0; background: #020617; color: #e2e8f0; padding: 14px; border-radius: 8px; overflow-x: auto; font-family: "SF Mono", Menlo, monospace; font-size: 12.5px; line-height: 1.45; max-height: 400px; overflow-y: auto; }
    .charts { display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; }
    .chart-card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 14px; text-align: center; }
    .chart-card img { max-width: 100%; border-radius: 6px; background: #fff; }
    .chart-card p { margin: 8px 0 0; font-size: 13px; color: #cbd5e1; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>LogisticsApp — Практикалық жұмыс №14 (CI/CD & Continuous Testing)</h1>
        <div class="subtitle">Орындаған: Өтебай Мейржан (АЖ-47) | Интерактивті CI/CD Конвейер панелі</div>
      </div>
    </header>

    <div class="kpi-grid">
      <div class="kpi"><div class="label">Pipeline Мәртебесі</div><div class="val" id="k-status">SUCCESS</div></div>
      <div class="kpi"><div class="label">Unit Тесттер</div><div class="val" id="k-tests">15 / 15</div></div>
      <div class="kpi"><div class="label">Test Coverage</div><div class="val" id="k-cov">98.61%</div></div>
      <div class="kpi"><div class="label">Pylint / Ruff</div><div class="val" id="k-sa">10.0 / 0 err</div></div>
      <div class="kpi"><div class="label">Quality Gate</div><div class="val" id="k-qg">PASSED</div></div>
    </div>

    <div class="controls">
      <button class="green" onclick="triggerPipeline('clean')">1. Run #1 / #3 — Таза Pipeline іске қосу (SUCCESS)</button>
      <button class="red" onclick="triggerPipeline('bug')">2. Run #2 — Әдейі қатемен іске қосу (FAILED & Deploy Blocked)</button>
      <button class="purple" onclick="loadArtifacts()">3. Сақталған CI Артефактілері мен Workflow көру</button>
    </div>

    <div class="stages" id="stages-box"></div>

    <div class="panel">
      <strong id="log-title" style="display:block;margin-bottom:8px;">CI/CD Конвейер логы</strong>
      <pre id="log-box">Жоғарыдағы батырманы басып, Git -> Build -> Test & Coverage -> Static Analysis -> Quality Gate -> Deploy конвейерін тікелей мұғалім алдында іске қосыңыз.</pre>
    </div>

    <div class="charts">
      <div class="chart-card">
        <img src="/charts/19_тапсырма_схема_continuous_testing.png" alt="Continuous Testing Diagram" />
        <p>Continuous Testing блок-схемасы</p>
      </div>
      <div class="chart-card">
        <img src="/charts/14_16_тапсырма_график_pipeline_runs.png" alt="Pipeline Runs Comparison" />
        <p>Run #1, Run #2 (Failed) және Run #3 салыстыру графигі</p>
      </div>
    </div>
  </div>

  <script>
    async function triggerPipeline(mode) {
      document.querySelectorAll("button").forEach(b => b.disabled = true);
      document.getElementById("log-box").textContent = "CI/CD Pipeline орындалуда (Build -> PyTest -> Coverage -> Ruff/Bandit/Pylint -> Quality Gate)...";
      try {
        const res = await fetch("/api/pipeline?mode=" + mode);
        const d = await res.json();
        document.getElementById("k-status").textContent = d.overall_status;
        document.getElementById("k-status").style.color = d.overall_status === "SUCCESS" ? "#4ade80" : "#f87171";
        const qg = d.quality_gate;
        document.getElementById("k-tests").textContent = (qg.total_tests - qg.failed_tests) + " / " + qg.total_tests;
        document.getElementById("k-cov").textContent = qg.coverage_percent + "%";
        document.getElementById("k-sa").textContent = qg.pylint_score + " / " + qg.ruff_errors + " err";
        document.getElementById("k-qg").textContent = qg.quality_gate_status;
        document.getElementById("k-qg").style.color = qg.quality_gate_status === "PASSED" ? "#4ade80" : "#f87171";

        const sb = document.getElementById("stages-box");
        sb.innerHTML = "";
        let fullLog = "";
        d.stages.forEach(s => {
          const div = document.createElement("div");
          div.className = "stage-card " + s.status;
          div.innerHTML = "<div class='stage-title'>" + s.stage + "</div><div class='stage-meta'>" + s.status + " • " + s.duration_ms + " мс</div>";
          sb.appendChild(div);
          fullLog += "==================== " + s.stage + " [" + s.status + "] ====================\n" + s.log + "\n\n";
        });
        document.getElementById("log-title").textContent = d.run_label + " (" + d.total_duration_ms + " мс)";
        document.getElementById("log-box").textContent = fullLog;
      } finally {
        document.querySelectorAll("button").forEach(b => b.disabled = false);
      }
    }

    async function loadArtifacts() {
      const res = await fetch("/api/artifacts");
      const d = await res.json();
      document.getElementById("log-title").textContent = "CI Artifacts (ci_artifacts/) және GitHub Actions Workflow";
      document.getElementById("log-box").textContent = d.text;
    }
  </script>
</body>
</html>
"""


class CICDDemoHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/api/pipeline"):
            bug = "mode=bug" in self.path
            label = "Run #2 — Әдейі енгізілген қате (Failed Pipeline)" if bug else "Run #1 / #3 — Таза коммит (Clean Pipeline)"
            summary = execute_pipeline(run_label=label, intentional_bug=bug)
            body = json.dumps(summary, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/api/artifacts"):
            files = [f"{p.name} ({p.stat().st_size} bytes)" for p in sorted(ARTIFACTS_DIR.glob("*")) if p.is_file()]
            wf = (BASE_DIR / ".github" / "workflows" / "ci_cd_pipeline.yml").read_text(encoding="utf-8")
            text = "=== САҚТАЛҒАН АРТЕФАКТІЛЕР (ci_artifacts/) ===\n" + "\n".join(files) + "\n\n=== .github/workflows/ci_cd_pipeline.yml ===\n" + wf
            body = json.dumps({"text": text}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path.startswith("/charts/"):
            fname = os.path.basename(unquote(self.path))
            fpath = REPORTS_DIR / fname
            if fpath.exists() and fpath.suffix == ".png":
                data = fpath.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def log_message(self, format: str, *args: Any) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), CICDDemoHandler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"Lab 14 CI/CD Demo running at {url}")
    print("Тоқтату үшін Ctrl+C басыңыз.")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
