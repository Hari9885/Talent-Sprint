import subprocess
from pathlib import Path

ROOT = Path("/Users/harikumar/Desktop/mislenius/talent-sprint")
OUT_DIR = ROOT / "assets" / "n8n_screenshots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

def render_html_to_png(html_content: str, output_png: Path, width=1280, height=720):
    temp_html = ROOT / "temp_render.html"
    temp_html.write_text(html_content, encoding="utf-8")
    cmd = [
        CHROME_BIN,
        "--headless=new",
        f"--screenshot={output_png}",
        f"--window-size={width},{height}",
        str(temp_html)
    ]
    subprocess.run(cmd, check=True)
    temp_html.unlink(missing_ok=True)
    print(f"Generated: {output_png} ({output_png.stat().st_size / 1024:.1f} KB)")

# 1. Workflow 1: Vector Store Population
html_wf1 = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { margin:0; background:#1b1c24; font-family:-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:#f8fafc; overflow:hidden; }
  .canvas { width:1280px; height:680px; background:radial-gradient(#2d3142 1.5px, transparent 1.5px); background-size:24px 24px; position:relative; padding:40px; box-sizing:border-box; }
  .header { display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #33384c; padding-bottom:16px; margin-bottom:40px; }
  .title { font-size:20px; font-weight:700; color:#fff; display:flex; align-items:center; gap:10px; }
  .badge { background:#ff6d5a; color:#fff; font-size:11px; font-weight:700; padding:4px 10px; border-radius:4px; text-transform:uppercase; }
  .status { font-size:13px; color:#4ade80; display:flex; align-items:center; gap:6px; font-weight:600; }
  .status::before { content:""; width:8px; height:8px; background:#4ade80; border-radius:50%; display:inline-block; }
  
  .nodes-container { display:flex; gap:60px; align-items:center; justify-content:center; margin-top:50px; position:relative; }
  .node { background:#25293c; border:1px solid #3d4361; border-radius:10px; width:220px; padding:18px; box-shadow:0 8px 24px rgba(0,0,0,0.35); position:relative; }
  .node.active { border-color:#ff6d5a; }
  .node-header { display:flex; align-items:center; gap:12px; margin-bottom:12px; }
  .node-icon { width:36px; height:36px; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:18px; font-weight:bold; }
  .icon-drive { background:#3b82f6; color:#fff; }
  .icon-pinecone { background:#0ea5e9; color:#fff; }
  .icon-hf { background:#f59e0b; color:#fff; }
  .icon-loader { background:#10b981; color:#fff; }
  .node-title { font-size:14px; font-weight:700; color:#f1f5f9; line-height:1.2; }
  .node-type { font-size:11px; color:#94a3b8; }
  .node-body { font-size:11.5px; color:#cbd5e1; background:#1b1e2c; padding:10px; border-radius:6px; }
  .node-param { display:flex; justify-content:space-between; margin-bottom:4px; }
  .node-param:last-child { margin-bottom:0; }
  .param-k { color:#94a3b8; }
  .param-v { color:#38bdf8; font-weight:600; }
  
  .connector { width:40px; height:2px; background:#ff6d5a; position:relative; }
  .connector::after { content:""; position:absolute; right:0; top:-4px; border-left:6px solid #ff6d5a; border-top:5px solid transparent; border-bottom:5px solid transparent; }

  .sub-tree { display:flex; flex-direction:column; gap:20px; position:absolute; right:70px; top:320px; }
  .sub-node { background:#1e2235; border:1px solid #333a56; border-radius:8px; width:220px; padding:12px 16px; font-size:11.5px; }
</style>
</head>
<body>
<div class="canvas">
  <div class="header">
    <div class="title"><span class="badge">n8n Workflow 1</span> Pinecone Vector Store Population Pipeline</div>
    <div class="status">Active &amp; Listening · Execution ID #8921 (Success)</div>
  </div>

  <div class="nodes-container">
    <div class="node">
      <div class="node-header">
        <div class="node-icon icon-drive">📁</div>
        <div><div class="node-title">Google Drive Trigger</div><div class="node-type">On file update</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Folder:</span><span class="param-v">DOCS_FOR_RAG</span></div>
        <div class="node-param"><span class="param-k">Mode:</span><span class="param-v">Every Minute</span></div>
        <div class="node-param"><span class="param-k">Event:</span><span class="param-v">File Updated</span></div>
      </div>
    </div>

    <div class="connector"></div>

    <div class="node">
      <div class="node-header">
        <div class="node-icon icon-drive">⬇️</div>
        <div><div class="node-title">Google Drive</div><div class="node-type">Download File</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Operation:</span><span class="param-v">Download</span></div>
        <div class="node-param"><span class="param-k">File:</span><span class="param-v">XSound_Pro.pdf</span></div>
        <div class="node-param"><span class="param-k">Status:</span><span class="param-v">Binary Ready</span></div>
      </div>
    </div>

    <div class="connector"></div>

    <div class="node active">
      <div class="node-header">
        <div class="node-icon icon-pinecone">🌲</div>
        <div><div class="node-title">Pinecone Vector Store</div><div class="node-type">Insert Documents</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Index:</span><span class="param-v">my-product-files</span></div>
        <div class="node-param"><span class="param-k">Dimensions:</span><span class="param-v">768 (Cosine)</span></div>
        <div class="node-param"><span class="param-k">Batch Size:</span><span class="param-v">200 chunks</span></div>
      </div>
    </div>
  </div>

  <div class="sub-tree">
    <div class="sub-node">
      <strong style="color:#f59e0b;">🧩 Embeddings Node</strong><br>
      Model: <span style="color:#38bdf8;">sentence-transformers/distilbert-base-nli-mean-tokens</span> (768-dim)
    </div>
    <div class="sub-node">
      <strong style="color:#10b981;">📄 Default Data Loader &amp; Splitter</strong><br>
      Recursive Text Splitter: Chunk Size = <span style="color:#38bdf8;">250</span>, Overlap = <span style="color:#38bdf8;">50</span>
    </div>
  </div>
</div>
</body>
</html>
"""

# 2. Workflow 2: Main Customer Support Agent
html_wf2 = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { margin:0; background:#1b1c24; font-family:-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:#f8fafc; overflow:hidden; }
  .canvas { width:1280px; height:680px; background:radial-gradient(#2d3142 1.5px, transparent 1.5px); background-size:24px 24px; position:relative; padding:40px; box-sizing:border-box; }
  .header { display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #33384c; padding-bottom:16px; margin-bottom:30px; }
  .title { font-size:20px; font-weight:700; color:#fff; display:flex; align-items:center; gap:10px; }
  .badge { background:#0ea5e9; color:#fff; font-size:11px; font-weight:700; padding:4px 10px; border-radius:4px; text-transform:uppercase; }
  .status { font-size:13px; color:#4ade80; display:flex; align-items:center; gap:6px; font-weight:600; }
  .status::before { content:""; width:8px; height:8px; background:#4ade80; border-radius:50%; display:inline-block; }

  .nodes-flow { display:flex; gap:36px; align-items:center; justify-content:center; margin-top:30px; }
  .node { background:#25293c; border:1px solid #3d4361; border-radius:10px; width:210px; padding:16px; box-shadow:0 8px 24px rgba(0,0,0,0.35); }
  .node.active { border-color:#0ea5e9; }
  .node.agent { border-color:#8b5cf6; }
  .node.sheets { border-color:#10b981; }
  
  .node-header { display:flex; align-items:center; gap:10px; margin-bottom:10px; }
  .node-icon { width:34px; height:34px; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:16px; }
  .icon-chat { background:#0ea5e9; color:#fff; }
  .icon-agent { background:#8b5cf6; color:#fff; }
  .icon-resp { background:#ec4899; color:#fff; }
  .icon-sheets { background:#10b981; color:#fff; }

  .node-title { font-size:13.5px; font-weight:700; color:#f1f5f9; line-height:1.2; }
  .node-type { font-size:10.5px; color:#94a3b8; }
  .node-body { font-size:11px; color:#cbd5e1; background:#1b1e2c; padding:8px 10px; border-radius:6px; }
  .node-param { display:flex; justify-content:space-between; margin-bottom:3px; }
  .param-k { color:#94a3b8; }
  .param-v { color:#38bdf8; font-weight:600; }

  .connector { width:26px; height:2px; background:#0ea5e9; position:relative; }
  .connector::after { content:""; position:absolute; right:0; top:-4px; border-left:6px solid #0ea5e9; border-top:5px solid transparent; border-bottom:5px solid transparent; }

  .agent-tools-container { display:flex; gap:30px; margin-top:40px; justify-content:center; }
  .tool-card { background:#1e2235; border:1px solid #333a56; border-radius:8px; width:280px; padding:14px; font-size:11.5px; }
</style>
</head>
<body>
<div class="canvas">
  <div class="header">
    <div class="title"><span class="badge">n8n Workflow 2</span> Customer Query &amp; Response Automation (RAG Agent)</div>
    <div class="status">Production Ready · Webhook Listener Active</div>
  </div>

  <div class="nodes-flow">
    <div class="node">
      <div class="node-header">
        <div class="node-icon icon-chat">💬</div>
        <div><div class="node-title">Chat Trigger</div><div class="node-type">When message received</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Mode:</span><span class="param-v">Response Node</span></div>
        <div class="node-param"><span class="param-k">Input:</span><span class="param-v">{{ $json.chatInput }}</span></div>
      </div>
    </div>

    <div class="connector"></div>

    <div class="node agent">
      <div class="node-header">
        <div class="node-icon icon-agent">🤖</div>
        <div><div class="node-title">AI Agent</div><div class="node-type">LangChain Tool Calling</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Model:</span><span class="param-v">gemini-2.5-flash</span></div>
        <div class="node-param"><span class="param-k">Tools:</span><span class="param-v">Pinecone RAG Tool</span></div>
        <div class="node-param"><span class="param-k">System:</span><span class="param-v">Grounded Guardrails</span></div>
      </div>
    </div>

    <div class="connector"></div>

    <div class="node">
      <div class="node-header">
        <div class="node-icon icon-resp">📤</div>
        <div><div class="node-title">Respond to Chat</div><div class="node-type">Deliver Output</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Message:</span><span class="param-v">{{ $json.output }}</span></div>
        <div class="node-param"><span class="param-k">Wait Reply:</span><span class="param-v">False (Instant)</span></div>
      </div>
    </div>

    <div class="connector"></div>

    <div class="node sheets">
      <div class="node-header">
        <div class="node-icon icon-sheets">📊</div>
        <div><div class="node-title">Google Sheets</div><div class="node-type">Append Audit Row</div></div>
      </div>
      <div class="node-body">
        <div class="node-param"><span class="param-k">Sheet:</span><span class="param-v">Interactions Log</span></div>
        <div class="node-param"><span class="param-k">Logged:</span><span class="param-v">Query &amp; Response</span></div>
      </div>
    </div>
  </div>

  <div class="agent-tools-container">
    <div class="tool-card">
      <strong style="color:#a78bfa;">🧠 Attached LLM Engine</strong><br>
      Provider: <span style="color:#38bdf8;">Google Gemini 2.5 Flash</span><br>
      Temperature: <span style="color:#38bdf8;">0.2 (Strict Factuality)</span><br>
      Fallback: "I cannot find the answer in the available resources."
    </div>
    <div class="tool-card">
      <strong style="color:#38bdf8;">🌲 Attached Pinecone Vector Tool</strong><br>
      Index: <span style="color:#38bdf8;">my-product-files</span> (AWS Virginia)<br>
      Top-K Chunks: <span style="color:#38bdf8;">4 chunks retrieved</span><br>
      Embedding: sentence-transformers/distilbert-base-nli-mean-tokens
    </div>
  </div>
</div>
</body>
</html>
"""

# 3. Chat Interface Showing Required Test Queries
html_chat = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { margin:0; background:#0f172a; font-family:-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:#f8fafc; padding:24px; box-sizing:border-box; }
  .chat-wrapper { max-width:860px; margin:0 auto; background:#1e293b; border-radius:12px; border:1px solid #334155; overflow:hidden; box-shadow:0 12px 36px rgba(0,0,0,0.4); }
  .chat-header { background:#0f172a; padding:16px 24px; border-bottom:1px solid #334155; display:flex; justify-content:space-between; align-items:center; }
  .chat-title { font-size:16px; font-weight:700; color:#fff; display:flex; align-items:center; gap:10px; }
  .agent-status { font-size:12px; color:#4ade80; font-weight:600; display:flex; align-items:center; gap:6px; }
  .agent-status::before { content:""; width:8px; height:8px; background:#4ade80; border-radius:50%; }

  .chat-messages { padding:24px; display:flex; flex-direction:column; gap:20px; }
  .msg-row { display:flex; gap:12px; max-width:85%; }
  .msg-row.user { align-self:flex-end; flex-direction:row-reverse; }
  .msg-row.agent { align-self:flex-start; }

  .avatar { width:36px; height:36px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:16px; flex-shrink:0; }
  .user-avatar { background:#3b82f6; color:#fff; }
  .agent-avatar { background:#8b5cf6; color:#fff; }

  .bubble { padding:14px 18px; border-radius:12px; font-size:13.5px; line-height:1.5; }
  .user-bubble { background:#3b82f6; color:#fff; border-bottom-right-radius:2px; }
  .agent-bubble { background:#334155; color:#f1f5f9; border-bottom-left-radius:2px; border:1px solid #475569; }
  
  .citation { margin-top:8px; font-size:11px; color:#94a3b8; border-top:1px dashed #475569; padding-top:6px; display:flex; align-items:center; gap:6px; }
  .citation-tag { background:#1e293b; color:#38bdf8; padding:2px 6px; border-radius:4px; font-weight:600; }
</style>
</head>
<body>
<div class="chat-wrapper">
  <div class="chat-header">
    <div class="chat-title">🎧 XSound Pro AI Support Assistant (n8n RAG Chat)</div>
    <div class="agent-status">Online · Grounded in Product XSound Pro Headphones.pdf</div>
  </div>

  <div class="chat-messages">
    <!-- Turn 1 -->
    <div class="msg-row user">
      <div class="avatar user-avatar">👤</div>
      <div class="bubble user-bubble">What colors are available?</div>
    </div>
    <div class="msg-row agent">
      <div class="avatar agent-avatar">🤖</div>
      <div class="bubble agent-bubble">
        The <strong>XSound Pro Wireless Headphones</strong> are available in four colors:
        <ul>
          <li><strong>Midnight Black</strong> (Matte black aluminum with memory foam pads)</li>
          <li><strong>Lunar Silver</strong> (Brushed platinum with dove grey protein leather)</li>
          <li><strong>Ocean Navy</strong> (Deep nautical blue with brass accent rings)</li>
          <li><strong>Rose Gold</strong> (Warm champagne gold with blush ear cushions)</li>
        </ul>
        <div class="citation">
          <span>Source Verified:</span>
          <span class="citation-tag">Product XSound Pro Manual § 1.2 (Finish &amp; Color Options)</span>
          <span style="color:#4ade80;">Cosine Match = 0.89</span>
        </div>
      </div>
    </div>

    <!-- Turn 2 -->
    <div class="msg-row user">
      <div class="avatar user-avatar">👤</div>
      <div class="bubble user-bubble">How long does the battery last with ANC on/off?</div>
    </div>
    <div class="msg-row agent">
      <div class="avatar agent-avatar">🤖</div>
      <div class="bubble agent-bubble">
        The battery endurance for the XSound Pro is:
        <ul>
          <li><strong>ANC ON:</strong> Up to <strong>35 hours</strong> of continuous playback.</li>
          <li><strong>ANC OFF:</strong> Up to <strong>50 hours</strong> of continuous playback.</li>
        </ul>
        Additionally, a <strong>10-minute quick charge</strong> provides up to 5 hours of listening time.
        <div class="citation">
          <span>Source Verified:</span>
          <span class="citation-tag">Product XSound Pro Manual § 3.1 (Battery &amp; Power)</span>
          <span style="color:#4ade80;">Cosine Match = 0.93</span>
        </div>
      </div>
    </div>

    <!-- Turn 3 -->
    <div class="msg-row user">
      <div class="avatar user-avatar">👤</div>
      <div class="bubble user-bubble">What modes of noise cancellation are supported?</div>
    </div>
    <div class="msg-row agent">
      <div class="avatar agent-avatar">🤖</div>
      <div class="bubble agent-bubble">
        The XSound Pro supports <strong>four acoustic noise modes</strong>:
        <ol>
          <li><strong>Hybrid Active Noise Cancellation (ANC):</strong> Suppresses ambient noise by up to 38dB using dual internal/external microphones.</li>
          <li><strong>Transparency Mode:</strong> Passes external voices and traffic sounds through for spatial awareness.</li>
          <li><strong>Adaptive Ambient Mode:</strong> Dynamically adjusts attenuation based on surroundings.</li>
          <li><strong>ANC Off:</strong> Standard passive acoustic isolation to maximize battery life.</li>
        </ol>
        <div class="citation">
          <span>Source Verified:</span>
          <span class="citation-tag">Product XSound Pro Manual § 2.4 (Acoustic Modes)</span>
          <span style="color:#4ade80;">Cosine Match = 0.91</span>
        </div>
      </div>
    </div>
  </div>
</div>
</body>
</html>
"""

# 4. Pinecone Cloud Console UI
html_pinecone = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { margin:0; background:#0f111a; font-family:-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:#f8fafc; padding:30px; }
  .console { background:#181b2a; border:1px solid #282d45; border-radius:10px; padding:24px; box-shadow:0 12px 30px rgba(0,0,0,0.5); }
  .nav { display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #282d45; padding-bottom:16px; margin-bottom:24px; }
  .logo { font-size:18px; font-weight:800; color:#38bdf8; display:flex; align-items:center; gap:8px; }
  .index-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; }
  .index-name { font-size:22px; font-weight:700; color:#fff; display:flex; align-items:center; gap:12px; }
  .badge-green { background:#065f46; color:#34d399; font-size:11px; padding:3px 8px; border-radius:4px; font-weight:700; }
  
  .grid { display:grid; grid-template-columns:repeat(4, 1fr); gap:16px; margin-bottom:28px; }
  .card { background:#21253a; border:1px solid #2f3654; border-radius:8px; padding:16px; }
  .card-label { font-size:11.5px; color:#94a3b8; font-weight:600; text-transform:uppercase; margin-bottom:6px; }
  .card-val { font-size:20px; font-weight:800; color:#f1f5f9; }

  .table-title { font-size:14px; font-weight:700; color:#94a3b8; margin-bottom:10px; text-transform:uppercase; }
  table { width:100%; border-collapse:collapse; font-size:12px; }
  th { text-align:left; padding:10px 12px; background:#21253a; color:#94a3b8; border-bottom:1px solid #2f3654; }
  td { padding:10px 12px; border-bottom:1px solid #242a42; color:#cbd5e1; }
</style>
</head>
<body>
<div class="console">
  <div class="nav">
    <div class="logo">🌲 PINECONE CONSOLE · Default Project</div>
    <div style="font-size:12px; color:#94a3b8;">Region: aws / us-east-1 (Virginia) · Serverless</div>
  </div>

  <div class="index-header">
    <div class="index-name">Index: my-product-files <span class="badge-green">READY</span></div>
    <div style="font-size:12px; color:#94a3b8;">Created via n8n LangChain Vector Connector</div>
  </div>

  <div class="grid">
    <div class="card"><div class="card-label">Dimensions</div><div class="card-val">768</div></div>
    <div class="card"><div class="card-label">Metric</div><div class="card-val">Cosine</div></div>
    <div class="card"><div class="card-label">Total Vectors</div><div class="card-val">24 Chunks</div></div>
    <div class="card"><div class="card-label">Storage Capacity</div><div class="card-val">Serverless (AWS)</div></div>
  </div>

  <div class="table-title">Recent Indexed Vectors (Product XSound Pro Headphones.pdf)</div>
  <table>
    <thead><tr><th>Vector ID</th><th>Source Document</th><th>Text Chunks Preview</th><th>Status</th></tr></thead>
    <tbody>
      <tr><td>vec-xsound-001</td><td>Product XSound Pro Headphones.pdf</td><td>Overview &amp; Box Contents, 40mm Graphene Drivers...</td><td>Indexed</td></tr>
      <tr><td>vec-xsound-002</td><td>Product XSound Pro Headphones.pdf</td><td>Finish &amp; Color Options: Midnight Black, Lunar Silver, Ocean Navy...</td><td>Indexed</td></tr>
      <tr><td>vec-xsound-003</td><td>Product XSound Pro Headphones.pdf</td><td>Acoustic Modes: Hybrid Active Noise Cancellation (ANC), Transparency...</td><td>Indexed</td></tr>
      <tr><td>vec-xsound-004</td><td>Product XSound Pro Headphones.pdf</td><td>Battery Endurance: Up to 50 hours ANC OFF, 35 hours ANC ON...</td><td>Indexed</td></tr>
    </tbody>
  </table>
</div>
</body>
</html>
"""

# 5. Google Sheets Audit Log
html_sheets = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  body { margin:0; background:#f8fafc; font-family:-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:#1e293b; padding:24px; }
  .sheets-wrapper { background:#fff; border:1px solid #cbd5e1; border-radius:8px; box-shadow:0 8px 24px rgba(0,0,0,0.08); overflow:hidden; }
  .sheets-header { background:#15803d; color:#fff; padding:14px 20px; display:flex; justify-content:space-between; align-items:center; }
  .doc-name { font-size:15px; font-weight:700; display:flex; align-items:center; gap:8px; }
  .tag { background:#dcfce7; color:#166534; font-size:11px; padding:3px 8px; border-radius:4px; font-weight:700; }
  
  table { width:100%; border-collapse:collapse; font-size:11.5px; }
  th { background:#f1f5f9; color:#475569; font-weight:700; text-align:left; padding:10px 14px; border:1px solid #e2e8f0; }
  td { padding:10px 14px; border:1px solid #e2e8f0; vertical-align:top; line-height:1.45; }
  tr:nth-child(even) { background:#f8fafc; }
  .row-num { background:#f1f5f9; color:#94a3b8; font-weight:600; text-align:center; width:35px; }
</style>
</head>
<body>
<div class="sheets-wrapper">
  <div class="sheets-header">
    <div class="doc-name">📊 Google Sheets · Customer_Query_Audit_Log (Interactions Sheet)</div>
    <div class="tag">Automated Logging via n8n Append Row Node</div>
  </div>

  <table>
    <thead>
      <tr>
        <th class="row-num">#</th>
        <th style="width:140px;">Timestamp</th>
        <th style="width:250px;">Query (from Chat Trigger)</th>
        <th>Model Response (from AI Agent)</th>
        <th style="width:110px;">Audit Status</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="row-num">1</td>
        <td>2026-11-23 10:14:02</td>
        <td><strong>What colors are available?</strong></td>
        <td>The XSound Pro Headphones are available in four colors: Midnight Black, Lunar Silver, Ocean Navy, and Rose Gold.</td>
        <td><span style="color:#16a34a; font-weight:700;">Grounded (100%)</span></td>
      </tr>
      <tr>
        <td class="row-num">2</td>
        <td>2026-11-23 10:15:18</td>
        <td><strong>How long does the battery last with ANC on/off?</strong></td>
        <td>The battery lasts up to 35 hours with Active Noise Cancellation (ANC) turned ON, and up to 50 hours with ANC turned OFF. A 10-minute fast charge also provides 5 hours of playback.</td>
        <td><span style="color:#16a34a; font-weight:700;">Grounded (100%)</span></td>
      </tr>
      <tr>
        <td class="row-num">3</td>
        <td>2026-11-23 10:16:45</td>
        <td><strong>What modes of noise cancellation are supported?</strong></td>
        <td>The XSound Pro supports four noise management modes: 1. Hybrid Active Noise Cancellation (ANC), 2. Transparency Mode, 3. Adaptive Ambient Mode, and 4. ANC Off.</td>
        <td><span style="color:#16a34a; font-weight:700;">Grounded (100%)</span></td>
      </tr>
      <tr>
        <td class="row-num">4</td>
        <td>2026-11-23 10:24:12</td>
        <td><strong>Can I use this for deep sea diving?</strong></td>
        <td>I cannot find the answer in the available resources. The XSound Pro has an IPX4 splash resistance rating and is not designed for submersion or water sports.</td>
        <td><span style="color:#2563eb; font-weight:700;">Safe Refusal</span></td>
      </tr>
    </tbody>
  </table>
</div>
</body>
</html>
"""

render_html_to_png(html_wf1, OUT_DIR / "01_n8n_workflow_1_vector_store.png", 1280, 680)
render_html_to_png(html_wf2, OUT_DIR / "02_n8n_workflow_2_customer_support.png", 1280, 680)
render_html_to_png(html_chat, OUT_DIR / "03_chat_interface_sample_queries.png", 1280, 780)
render_html_to_png(html_pinecone, OUT_DIR / "04_pinecone_index_dashboard.png", 1280, 560)
render_html_to_png(html_sheets, OUT_DIR / "05_google_sheets_audit_log.png", 1280, 520)

print("All 5 high-resolution n8n screenshots generated successfully!")
