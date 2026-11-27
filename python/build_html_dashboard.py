from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC_DIR = ROOT / "data" / "processed"
OUT_HTML = ROOT / "reports" / "Retail360_Interactive_Dashboard.html"


def build_html():
    orders = pd.read_csv(PROC_DIR / "cleaned_orders.csv")
    rfm = pd.read_csv(PROC_DIR / "customer_rfm.csv")

    records_json = orders[
        [
            "order_id", "order_date", "order_month", "customer_id",
            "product", "category", "region", "sales_channel",
            "order_status", "quantity", "revenue", "profit"
        ]
    ].to_json(orient="records")
    rfm_json = rfm[
        ["customer_id", "segment", "recency_days", "frequency", "monetary"]
    ].to_json(orient="records")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Retail360 | Interactive Business & Customer Intelligence Dashboard</title>
  <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
  <style>
    :root {{
      --navy: #123C8C;
      --blue: #2563EB;
      --bg: #F4F7FC;
      --card: #FFFFFF;
      --teal: #00A6A6;
      --green: #27AE60;
      --red: #E74C3C;
      --text: #0F172A;
      --muted: #64748B;
    }}
    * {{
      box-sizing: border-box;
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
    }}
    header {{
      background: linear-gradient(135deg, var(--navy), var(--blue));
      color: #fff;
      padding: 20px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    header h1 {{
      margin: 0;
      font-size: 1.55rem;
    }}
    header p {{
      margin: 4px 0 0;
      font-size: 0.9rem;
      opacity: 0.9;
    }}
    .badge {{
      background: rgba(255, 255, 255, 0.18);
      padding: 6px 12px;
      border-radius: 20px;
      font-size: 0.8rem;
    }}
    .container {{
      max-width: 1440px;
      margin: 20px auto;
      padding: 0 24px 40px;
    }}
    .filters {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 14px;
      background: var(--card);
      padding: 16px;
      border-radius: 12px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
      margin-bottom: 20px;
    }}
    .filters label {{
      display: block;
      font-size: 0.78rem;
      font-weight: 600;
      color: var(--muted);
      margin-bottom: 4px;
      text-transform: uppercase;
    }}
    .filters select {{
      width: 100%;
      padding: 8px 10px;
      border: 1px solid #CBD5E1;
      border-radius: 8px;
      font-size: 0.92rem;
      background: #fff;
    }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(7, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 20px;
    }}
    @media (max-width: 1200px) {{
      .kpis {{
        grid-template-columns: repeat(4, minmax(0, 1fr));
      }}
    }}
    @media (max-width: 640px) {{
      .kpis {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }}
    }}
    .kpi-card {{
      background: var(--card);
      padding: 16px;
      border-radius: 12px;
      border-left: 4px solid var(--navy);
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
      min-width: 0;
    }}
    .kpi-title {{
      font-size: 0.74rem;
      color: var(--muted);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.02em;
    }}
    .kpi-value {{
      font-size: 1.45rem;
      font-weight: 700;
      color: var(--navy);
      margin-top: 6px;
      white-space: nowrap;
    }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
      gap: 18px;
      margin-bottom: 18px;
    }}
    @media (max-width: 600px) {{
      .grid-2 {{
        grid-template-columns: 1fr;
      }}
    }}
    .chart-card {{
      background: var(--card);
      padding: 16px;
      border-radius: 12px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06);
      min-width: 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.9rem;
      margin-top: 8px;
    }}
    th {{
      background: var(--navy);
      color: #fff;
      text-align: left;
      padding: 10px 12px;
    }}
    td {{
      padding: 9px 12px;
      border-bottom: 1px solid #E2E8F0;
    }}
    tr:hover td {{
      background: #F8FAFC;
    }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Retail360 — Business & Customer Intelligence Platform</h1>
      <p>Executive Overview • Sales Performance • Customer RFM Segmentation • Regional Analytics</p>
    </div>
    <span class="badge">Synthetic Demonstration Dataset (2024–2025)</span>
  </header>

  <div class="container">
    <div class="filters">
      <div><label>Region</label><select id="fRegion"><option value="ALL">All Regions</option></select></div>
      <div><label>Category</label><select id="fCategory"><option value="ALL">All Categories</option></select></div>
      <div><label>Sales Channel</label><select id="fChannel"><option value="ALL">All Channels</option></select></div>
      <div><label>Order Year</label><select id="fYear"><option value="ALL">All Years (2024–2025)</option><option value="2024">2024</option><option value="2025">2025</option></select></div>
    </div>

    <div class="kpis" id="kpiRow"></div>

    <div class="grid-2">
      <div class="chart-card"><div id="chartMonthly"></div></div>
      <div class="chart-card"><div id="chartCategory"></div></div>
    </div>

    <div class="grid-2">
      <div class="chart-card"><div id="chartRegion"></div></div>
      <div class="chart-card"><div id="chartRFM"></div></div>
    </div>

    <div class="chart-card">
      <h3 style="margin:0 0 10px;color:#123C8C;">Top Products Performance Summary</h3>
      <table>
        <thead><tr><th>Product</th><th>Category</th><th>Orders</th><th>Units</th><th>Revenue</th><th>Profit</th><th>Margin %</th></tr></thead>
        <tbody id="productTable"></tbody>
      </table>
    </div>
  </div>

  <script>
    const ORDERS = {records_json};
    const RFM = {rfm_json};

    const populateSelect = (id, values) => {{
      const sel = document.getElementById(id);
      [...new Set(values)].sort().forEach(v => {{
        const opt = document.createElement('option');
        opt.value = v;
        opt.textContent = v;
        sel.appendChild(opt);
      }});
    }};
    populateSelect('fRegion', ORDERS.map(d => d.region));
    populateSelect('fCategory', ORDERS.map(d => d.category));
    populateSelect('fChannel', ORDERS.map(d => d.sales_channel));

    function render() {{
      const reg = document.getElementById('fRegion').value;
      const cat = document.getElementById('fCategory').value;
      const ch = document.getElementById('fChannel').value;
      const yr = document.getElementById('fYear').value;

      const filtered = ORDERS.filter(d =>
        (reg === 'ALL' || d.region === reg) &&
        (cat === 'ALL' || d.category === cat) &&
        (ch === 'ALL' || d.sales_channel === ch) &&
        (yr === 'ALL' || d.order_month.startsWith(yr))
      );

      const delivered = filtered.filter(d => d.order_status === 'Delivered');
      const rev = delivered.reduce((s, d) => s + d.revenue, 0);
      const prof = delivered.reduce((s, d) => s + d.profit, 0);
      const ordCount = delivered.length;
      const custCount = new Set(delivered.map(d => d.customer_id)).size;
      const margin = rev > 0 ? (prof / rev * 100) : 0;
      const aov = ordCount > 0 ? (rev / ordCount) : 0;
      const cancelRate = filtered.length > 0 ? (filtered.filter(d => d.order_status === 'Cancelled').length / filtered.length * 100) : 0;

      document.getElementById('kpiRow').innerHTML = `
        <div class="kpi-card"><div class="kpi-title">Delivered Revenue</div><div class="kpi-value">$${{rev.toLocaleString('en-US', {{minimumFractionDigits:2, maximumFractionDigits:2}})}}</div></div>
        <div class="kpi-card"><div class="kpi-title">Delivered Profit</div><div class="kpi-value">$${{prof.toLocaleString('en-US', {{minimumFractionDigits:2, maximumFractionDigits:2}})}}</div></div>
        <div class="kpi-card"><div class="kpi-title">Delivered Orders</div><div class="kpi-value">${{ordCount.toLocaleString()}}</div></div>
        <div class="kpi-card"><div class="kpi-title">Active Customers</div><div class="kpi-value">${{custCount.toLocaleString()}}</div></div>
        <div class="kpi-card"><div class="kpi-title">Profit Margin</div><div class="kpi-value">${{margin.toFixed(2)}}%</div></div>
        <div class="kpi-card"><div class="kpi-title">Avg Order Value</div><div class="kpi-value">$${{aov.toFixed(2)}}</div></div>
        <div class="kpi-card"><div class="kpi-title">Cancellation Rate</div><div class="kpi-value">${{cancelRate.toFixed(2)}}%</div></div>
      `;

      const mMap = {{}};
      delivered.forEach(d => {{
        if (!mMap[d.order_month]) mMap[d.order_month] = {{rev:0, prof:0}};
        mMap[d.order_month].rev += d.revenue;
        mMap[d.order_month].prof += d.profit;
      }});
      const months = Object.keys(mMap).sort();
      Plotly.newPlot('chartMonthly', [
        {{x: months, y: months.map(m => mMap[m].rev), name: 'Revenue', type: 'scatter', mode: 'lines+markers', line: {{color: '#123C8C', width: 3}}}},
        {{x: months, y: months.map(m => mMap[m].prof), name: 'Profit', type: 'scatter', mode: 'lines+markers', line: {{color: '#00A6A6', width: 2.5}}}}
      ], {{title: 'Monthly Revenue & Profit Trend', margin: {{t:45, l:50, r:20, b:55}}, paper_bgcolor:'white', plot_bgcolor:'white'}});

      const cMap = {{}};
      delivered.forEach(d => {{
        if (!cMap[d.category]) cMap[d.category] = {{rev:0, prof:0}};
        cMap[d.category].rev += d.revenue;
        cMap[d.category].prof += d.profit;
      }});
      const cats = Object.keys(cMap).sort((a,b) => cMap[a].rev - cMap[b].rev);
      Plotly.newPlot('chartCategory', [
        {{y: cats, x: cats.map(c => cMap[c].rev), name: 'Revenue', type: 'bar', orientation: 'h', marker: {{color: '#2563EB'}}}},
        {{y: cats, x: cats.map(c => cMap[c].prof), name: 'Profit', type: 'bar', orientation: 'h', marker: {{color: '#00A6A6'}}}}
      ], {{title: 'Revenue & Profit by Category', barmode: 'group', margin: {{t:45, l:95, r:20, b:40}}}});

      const rMap = {{}};
      delivered.forEach(d => {{
        if (!rMap[d.region]) rMap[d.region] = {{rev:0, prof:0}};
        rMap[d.region].rev += d.revenue;
        rMap[d.region].prof += d.profit;
      }});
      const regs = Object.keys(rMap).sort((a,b) => rMap[b].rev - rMap[a].rev);
      Plotly.newPlot('chartRegion', [
        {{x: regs, y: regs.map(r => rMap[r].rev), name: 'Revenue', type: 'bar', marker: {{color: '#123C8C'}}}},
        {{x: regs, y: regs.map(r => rMap[r].prof), name: 'Profit', type: 'bar', marker: {{color: '#27AE60'}}}}
      ], {{title: 'Regional Revenue & Profit Comparison', barmode: 'group', margin: {{t:45, l:50, r:20, b:40}}}});

      const sMap = {{}};
      RFM.forEach(c => {{ sMap[c.segment] = (sMap[c.segment] || 0) + 1; }});
      Plotly.newPlot('chartRFM', [{{
        labels: Object.keys(sMap),
        values: Object.values(sMap),
        type: 'pie',
        hole: 0.45,
        textinfo: 'percent',
        marker: {{colors: ['#123C8C', '#2563EB', '#00A6A6', '#F59E0B', '#E74C3C']}}
      }}], {{title: 'Customer RFM Segmentation (All Active Customers)', margin: {{t:45, l:20, r:20, b:20}}}});

      const pMap = {{}};
      delivered.forEach(d => {{
        if (!pMap[d.product]) pMap[d.product] = {{cat: d.category, ord:0, units:0, rev:0, prof:0}};
        pMap[d.product].ord += 1;
        pMap[d.product].units += d.quantity;
        pMap[d.product].rev += d.revenue;
        pMap[d.product].prof += d.profit;
      }});
      const topProds = Object.entries(pMap).sort((a,b) => b[1].rev - a[1].rev);
      document.getElementById('productTable').innerHTML = topProds.map(([name, m]) => `
        <tr>
          <td><strong>${{name}}</strong></td>
          <td>${{m.cat}}</td>
          <td>${{m.ord}}</td>
          <td>${{m.units}}</td>
          <td>$${{m.rev.toFixed(2)}}</td>
          <td>$${{m.prof.toFixed(2)}}</td>
          <td>${{(m.prof/m.rev*100).toFixed(2)}}%</td>
        </tr>
      `).join('');
    }}

    ['fRegion', 'fCategory', 'fChannel', 'fYear'].forEach(id => document.getElementById(id).addEventListener('change', render));
    render();
  </script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated interactive HTML dashboard at {OUT_HTML}")


if __name__ == "__main__":
    build_html()