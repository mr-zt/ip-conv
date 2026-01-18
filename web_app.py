from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from ip_conv import convert


def page(content: str, mode: str = "single", single_value: str = "", batch_value: str = "", target: str = "range") -> bytes:
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>IP地址与IP段转换</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    :root {{
      --primary: #1677ff;
      --primary-hover: #0f5fd6;
      --border: #e5e7eb;
      --bg: #f7f9fc;
      --text: #2b2f36;
      --muted: #667085;
      --success-bg: #f6ffed;
      --success-border: #b7eb8f;
      --error-bg: #fff2e8;
      --error-border: #ffd8bf;
      --error-text: #d4380d;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
      margin: 0;
      background: linear-gradient(180deg, #ffffff 0%, var(--bg) 100%);
      color: var(--text);
    }}
    .container {{ max-width: 860px; margin: 0 auto; padding: 24px; }}
    .card {{
      padding: 24px;
      border: 1px solid var(--border);
      border-radius: 12px;
      background: #fff;
      box-shadow: 0 6px 24px rgba(0,0,0,0.06);
    }}
    h1 {{ font-size: 22px; margin: 0 0 12px; }}
    .subtitle {{ color: var(--muted); margin-bottom: 16px; }}
    form {{ display: block; margin-bottom: 16px; }}
    .section {{ margin-bottom: 16px; }}
    .modes, .targets {{ display: flex; gap: 12px; flex-wrap: wrap; }}
    .seg {{ display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px; border: 1px solid var(--border); border-radius: 999px; background: #fafafa; }}
    .seg input {{ margin-right: 6px; }}
    textarea {{ width: 100%; min-height: 160px; padding: 12px; font-size: 14px; border: 1px solid var(--border); border-radius: 10px; resize: vertical; }}
    input[type="text"] {{ width: 100%; padding: 12px; font-size: 14px; border: 1px solid var(--border); border-radius: 10px; }}
    .actions {{ display: flex; gap: 8px; }}
    .btn {{ padding: 10px 16px; font-size: 14px; border: none; border-radius: 10px; cursor: pointer; }}
    .btn-primary {{ background: var(--primary); color: #fff; }}
    .btn-primary:hover {{ background: var(--primary-hover); }}
    .tip {{ color: var(--muted); font-size: 13px; margin-top: 8px; }}
    .error {{ color: var(--error-text); background: var(--error-bg); border: 1px solid var(--error-border); padding: 12px; border-radius: 10px; }}
    .result {{ background: var(--success-bg); border: 1px solid var(--success-border); padding: 12px; border-radius: 10px; }}
    .row {{ display: flex; gap: 8px; margin: 6px 0; }}
    .key {{ width: 92px; color: var(--muted); }}
    .val {{ flex: 1; font-weight: 600; }}
    .copy-row {{ display: grid; grid-template-columns: 1fr auto; gap: 8px; align-items: center; margin-top: 10px; }}
    .copy-row input, .copy-row textarea {{ width: 100%; border: 1px solid var(--border); border-radius: 10px; padding: 10px; font-size: 14px; }}
    .toast {{ position: fixed; right: 16px; bottom: 16px; background: #111827; color: #fff; padding: 10px 14px; border-radius: 8px; box-shadow: 0 6px 24px rgba(0,0,0,0.18); opacity: 0; transform: translateY(12px); transition: all .2s ease; pointer-events: none; }}
    .toast.show {{ opacity: 1; transform: translateY(0); }}
  </style>
  <script>
    function updateMode() {{
      var m = document.querySelector('input[name="mode"]:checked').value;
      document.getElementById('single-box').style.display = m === 'single' ? 'block' : 'none';
      document.getElementById('batch-box').style.display = m === 'batch' ? 'block' : 'none';
    }}
    var toastTimer = null;
    function showToast(msg) {{
      var t = document.getElementById('toast');
      t.textContent = msg;
      t.classList.add('show');
      clearTimeout(toastTimer);
      toastTimer = setTimeout(function() {{ t.classList.remove('show'); }}, 1800);
    }}
    function copyById(id) {{
      var el = document.getElementById(id);
      var text = el.value || el.textContent || '';
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        navigator.clipboard.writeText(text);
        showToast('已复制到剪贴板');
      }} else {{
        var ta = document.createElement('textarea');
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try {{ document.execCommand('copy'); }} catch (e) {{}}
        document.body.removeChild(ta);
        showToast('已复制到剪贴板');
      }}
    }}
    document.addEventListener('DOMContentLoaded', function() {{
      updateMode();
      document.querySelectorAll('input[name="mode"]').forEach(function(r) {{
        r.addEventListener('change', updateMode);
      }});
    }});
  </script>
</head>
<body>
  <div class="container">
    <div class="card">
      <h1>IP地址与IP段转换</h1>
      <div class="subtitle">支持 IPv4 与 IPv6，如 125.76.82.*、180.114.*、125.76.82.1~125.76.82.255、125.76.82.1/24、2001:db8::1/64</div>
      <form action="/" method="post">
        <div class="section">
          <div class="modes">
            <label class="seg"><input type="radio" name="mode" value="single" {"checked" if mode == "single" else ""}> 单个转换</label>
            <label class="seg"><input type="radio" name="mode" value="batch" {"checked" if mode == "batch" else ""}> 批量转换</label>
          </div>
        </div>
        <div class="section">
          <div class="targets">
            <span class="seg" style="background:#fff;border-color:transparent;">转换目标：</span>
            <label class="seg"><input type="radio" name="target" value="range" {"checked" if target == "range" else ""}> 范围</label>
            <label class="seg"><input type="radio" name="target" value="wildcard" {"checked" if target == "wildcard" else ""}> 通配符</label>
            <label class="seg"><input type="radio" name="target" value="cidr" {"checked" if target == "cidr" else ""}> CIDR</label>
          </div>
        </div>
        <div class="section" id="single-box">
          <input type="text" name="q_single" placeholder="请输入单个IP地址或IP段" value="{single_value}">
        </div>
        <div class="section" id="batch-box">
          <textarea name="q" placeholder="每行一条：&#10;125.76.82.*&#10;180.114.*&#10;125.76.82.1~125.76.82.255&#10;125.76.82.1/24">{batch_value}</textarea>
          <div class="tip">批量转换会只输出所选目标格式，并在下方汇总以便复制。</div>
        </div>
        <div class="actions">
          <button class="btn btn-primary" type="submit">转换</button>
        </div>
      </form>
      {content}
    </div>
  </div>
  <div id="toast" class="toast"></div>
</body>
</html>"""
    return html.encode("utf-8")


def value_for_target(res: dict, target: str) -> str:
    if target == "wildcard":
        v = res.get("通配符", "")
        rng = res.get("范围", "")
        if "无法用" in v and "~" not in rng and rng:
            return rng
        return v
    if target == "cidr":
        return res.get("CIDR", "")
    return res.get("范围", "")


def render_batch(s: str, target: str) -> bytes:
    lines = [ln.strip() for ln in s.splitlines()]
    has_any = any(ln for ln in lines)
    if not has_any:
        return page("", "batch", "", s, target)
    out_lines = []
    error_lines = []
    for idx, ln in enumerate(lines, 1):
        if not ln:
            continue
        try:
            res = convert(ln)
            target_val = value_for_target(res, target)
            out_lines.append(target_val)
        except Exception as e:
            error_lines.append(f"条目 {idx}：错误：{e}（原始输入：{ln}）")
    summary_id = "copy_all"
    summary = "\n".join(out_lines)
    content = (
        f'<div class="result"><div class="copy-row"><textarea id="{summary_id}" rows="8">{summary}</textarea>'
        f'<button type="button" onclick="copyById(\'{summary_id}\')">复制全部</button></div></div>'
    )
    if error_lines:
        content += f'<div class="error">{"<br>".join(error_lines)}</div>'
    return page(content, "batch", "", s, target)


def render_single(s: str, target: str) -> bytes:
    if not s.strip():
        return page("", "single", s, "", target)
    try:
        res = convert(s)
        rows = "".join(
            f'<div class="row"><div class="key">{k}</div><div class="val">{res[k]}</div></div>'
            for k in ("原始输入", "输入类型", "范围", "通配符", "CIDR")
        )
        target_val = value_for_target(res, target)
        copy_input_id = "copy_single"
        content = (
            f'<div class="result">{rows}</div>'
            f'<div class="copy-row"><input id="{copy_input_id}" type="text" value="{target_val}">'
            f'<button type="button" onclick="copyById(\'{copy_input_id}\')">复制</button></div>'
        )
        return page(content, "single", s, "", target)
    except Exception as e:
        return page(f'<div class="error">错误：{e}</div><div class="row"><div class="key">原始输入</div><div class="val">{s}</div></div>', "single", s, "", target)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page("", "single", "", "", "range"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length).decode("utf-8")
        params = parse_qs(data)
        mode = params.get("mode", ["single"])[0]
        target = params.get("target", ["range"])[0]
        if mode == "batch":
            q = params.get("q", [""])[0].strip()
            content = render_batch(q, target)
        else:
            q_single = params.get("q_single", [""])[0].strip()
            content = render_single(q_single, target)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(content)


def run():
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    server.serve_forever()


if __name__ == "__main__":
    run()
