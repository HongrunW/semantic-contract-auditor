import json
import os
import html
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ReportBuilder")

def build_html_report(report_data: dict, output_path: str) -> None:
    """Generates a visually stunning responsive HTML report dashboard for the audit.
    
    Args:
        report_data: The dictionary output representing the AuditReportSchema.
        output_path: The target file path where the HTML should be written.
    """
    logger.info(f"Generating visual HTML report: {output_path}")
    
    # Helper to escape text for HTML safety
    def safe_html(val) -> str:
        if val is None:
            return ""
        return html.escape(str(val))

    def get_severity_class(severity: str) -> str:
        sev = severity.lower()
        if "high" in sev or "critical" in sev:
            return "risk-high"
        elif "medium" in sev:
            return "risk-medium"
        elif "low" in sev:
            return "risk-low"
        return "risk-info"

    diffs_html = ""
    differences = report_data.get("differences", [])
    
    if not differences:
        diffs_html = """
        <div class="no-changes">
            <h3>🎉 No modifications detected!</h3>
            <p>The incoming customer confirmation perfectly matches the bank template.</p>
        </div>
        """
    else:
        for idx, diff in enumerate(differences):
            sev_class = get_severity_class(diff.get('severity', 'Informational'))
            
            # Format values
            temp_text = safe_html(diff.get('template_text'))
            conf_text = safe_html(diff.get('confirmation_text'))
            
            temp_display = f"<pre>{temp_text}</pre>" if temp_text else "<i>[None - New Clause Added by Customer]</i>"
            conf_display = f"<pre>{conf_text}</pre>" if conf_text else "<i>[None - Clause Removed by Customer]</i>"
            
            diffs_html += f"""
            <div class="diff-card card" data-severity="{safe_html(diff.get('severity', 'Informational').lower())}">
                <div class="card-header" onclick="toggleDetails({idx})">
                    <div class="header-left">
                        <span class="badge {sev_class}">{safe_html(diff.get('severity'))}</span>
                        <span class="badge-type">{safe_html(diff.get('diff_type'))}</span>
                        <h3 class="section-title">{safe_html(diff.get('section_title'))}</h3>
                    </div>
                    <button class="toggle-btn" id="btn-{idx}">View Details</button>
                </div>
                <div class="card-body" id="details-{idx}" style="display: none;">
                    <p class="diff-desc"><strong>Description:</strong> {safe_html(diff.get('description'))}</p>
                    
                    <div class="side-by-side">
                        <div class="pane original">
                            <h4>🏛️ Original Bank Template</h4>
                            <div class="pane-content">{temp_display}</div>
                        </div>
                        <div class="pane confirmation">
                            <h4>✍️ Executed Customer Confirmation</h4>
                            <div class="pane-content">{conf_display}</div>
                        </div>
                    </div>
                    
                    <div class="risk-box">
                        <strong>💡 Risk Assessment:</strong>
                        <p>{safe_html(diff.get('risk_assessment'))}</p>
                    </div>
                </div>
            </div>
            """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Audit Report: {safe_html(report_data.get('confirmation_name'))}</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-main: #0b0f19;
            --bg-card: #111827;
            --bg-card-hover: #1f2937;
            --border: #374151;
            --text-main: #f3f4f6;
            --text-muted: #9ca3af;
            
            /* High-end tailored colors */
            --accent-high: #f43f5e;      /* vibrant coral red */
            --accent-medium: #fbbf24;    /* warm amber yellow */
            --accent-low: #34d399;       /* minty emerald */
            --accent-info: #22d3ee;      /* soft cyan */
            --primary: #60a5fa;          /* smooth blue */
        }}
        
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        
        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg-main);
            color: var(--text-main);
            padding: 3rem 2rem;
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1100px;
            margin: 0 auto;
        }}
        
        h1, h2, h3, h4 {{
            font-family: 'Outfit', sans-serif;
            font-weight: 600;
            letter-spacing: -0.02em;
        }}
        
        header {{
            margin-bottom: 3rem;
            border-bottom: 1px solid var(--border);
            padding-bottom: 2rem;
        }}
        
        .header-title-wrapper {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            flex-wrap: wrap;
            gap: 1rem;
        }}
        
        header h1 {{
            font-size: 2.5rem;
            background: linear-gradient(to right, #60a5fa, #a78bfa);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.8rem;
        }}
        
        .meta-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.2rem;
            font-size: 0.95rem;
            color: var(--text-muted);
        }}
        
        .meta-item {{
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid rgba(255, 255, 255, 0.05);
            padding: 0.8rem 1.2rem;
            border-radius: 8px;
        }}
        
        .meta-item strong {{
            color: var(--text-main);
            display: block;
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.2rem;
        }}
        
        .dashboard {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1.5rem;
            margin-bottom: 3rem;
        }}
        
        .stat-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 2rem;
            position: relative;
            overflow: hidden;
            box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.3);
            transition: transform 0.3s ease, border-color 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-4px);
            border-color: var(--primary);
        }}
        
        .stat-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
        }}
        
        .stat-card.changes::before {{ background-color: var(--primary); }}
        .stat-card.risks::before {{ background-color: var(--accent-high); }}
        
        .stat-num {{
            font-size: 3.5rem;
            font-weight: 700;
            font-family: 'Outfit', sans-serif;
            line-height: 1;
            margin-bottom: 0.5rem;
        }}
        
        .stat-num.blue {{ color: var(--primary); }}
        .stat-num.red {{ color: var(--accent-high); }}
        
        .stat-label {{
            color: var(--text-muted);
            font-size: 0.95rem;
            font-weight: 500;
        }}
        
        .summary-box {{
            background: linear-gradient(135deg, rgba(17, 24, 39, 0.8), rgba(31, 41, 55, 0.5));
            backdrop-filter: blur(12px);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 2.5rem;
            margin-bottom: 3rem;
        }}
        
        .summary-box h2 {{
            font-size: 1.6rem;
            margin-bottom: 1rem;
            color: var(--primary);
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        .summary-box p {{
            font-size: 1.05rem;
            color: #e5e7eb;
            line-height: 1.7;
        }}
        
        .section-header-bar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2rem;
            flex-wrap: wrap;
            gap: 1rem;
        }}
        
        .section-header-bar h2 {{
            font-size: 1.8rem;
        }}
        
        .filter-tabs {{
            display: flex;
            gap: 0.6rem;
            background: #111827;
            padding: 0.3rem;
            border-radius: 8px;
            border: 1px solid var(--border);
        }}
        
        .tab {{
            background: transparent;
            border: none;
            color: var(--text-muted);
            padding: 0.5rem 1.2rem;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9rem;
            font-weight: 500;
            transition: all 0.2s ease;
        }}
        
        .tab:hover {{
            color: var(--text-main);
        }}
        
        .tab.active {{
            background: var(--primary);
            color: #0b0f19;
            font-weight: 600;
        }}
        
        .diff-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 14px;
            margin-bottom: 1.5rem;
            overflow: hidden;
            transition: all 0.3s ease;
        }}
        
        .diff-card:hover {{
            border-color: #4b5563;
            box-shadow: 0 8px 16px -4px rgb(0 0 0 / 0.4);
        }}
        
        .card-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1.5rem 2rem;
            cursor: pointer;
            background: rgba(255, 255, 255, 0.01);
            transition: background 0.2s ease;
            user-select: none;
        }}
        
        .card-header:hover {{
            background: rgba(255, 255, 255, 0.03);
        }}
        
        .header-left {{
            display: flex;
            align-items: center;
            gap: 1rem;
            flex-wrap: wrap;
            flex: 1;
        }}
        
        .badge {{
            padding: 0.3rem 0.8rem;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        
        .risk-high {{ background-color: rgba(244, 63, 94, 0.15); color: var(--accent-high); border: 1px solid rgba(244, 63, 94, 0.3); }}
        .risk-medium {{ background-color: rgba(251, 191, 36, 0.15); color: var(--accent-medium); border: 1px solid rgba(251, 191, 36, 0.3); }}
        .risk-low {{ background-color: rgba(52, 211, 153, 0.15); color: var(--accent-low); border: 1px solid rgba(52, 211, 153, 0.3); }}
        .risk-info {{ background-color: rgba(34, 211, 238, 0.15); color: var(--accent-info); border: 1px solid rgba(34, 211, 238, 0.3); }}
        
        .badge-type {{
            background: rgba(255, 255, 255, 0.08);
            color: #e5e7eb;
            padding: 0.25rem 0.7rem;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 500;
            border: 1px solid rgba(255, 255, 255, 0.05);
        }}
        
        .section-title {{
            font-size: 1.2rem;
            color: var(--text-main);
            font-family: 'Outfit', sans-serif;
        }}
        
        .toggle-btn {{
            background: transparent;
            border: 1px solid var(--border);
            color: var(--text-muted);
            padding: 0.5rem 1rem;
            border-radius: 8px;
            cursor: pointer;
            font-size: 0.85rem;
            font-weight: 500;
            transition: all 0.2s ease;
            margin-left: 1rem;
        }}
        
        .diff-card.expanded {{
            border-color: #4b5563;
        }}
        
        .diff-card.expanded .toggle-btn {{
            background: var(--primary);
            color: #0b0f19;
            border-color: var(--primary);
        }}
        
        .card-body {{
            padding: 2rem;
            border-top: 1px solid var(--border);
            background: rgba(0, 0, 0, 0.2);
        }}
        
        .diff-desc {{
            font-size: 1.05rem;
            color: #e5e7eb;
            margin-bottom: 1.8rem;
            padding-bottom: 1rem;
            border-bottom: 1px dashed var(--border);
        }}
        
        .side-by-side {{
            display: grid;
            grid-template-columns: 1fr;
            gap: 1.5rem;
            margin-bottom: 1.8rem;
        }}
        
        @media (min-width: 850px) {{
            .side-by-side {{
                grid-template-columns: 1fr 1fr;
            }}
        }}
        
        .pane {{
            background: #070a13;
            border: 1px solid var(--border);
            border-radius: 10px;
            overflow: hidden;
        }}
        
        .pane h4 {{
            font-size: 0.85rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 0.8rem 1.2rem;
            background: rgba(255, 255, 255, 0.02);
            border-bottom: 1px solid var(--border);
            color: var(--text-muted);
        }}
        
        .pane-content {{
            padding: 1.2rem;
            max-height: 300px;
            overflow-y: auto;
        }}
        
        .pane pre {{
            white-space: pre-wrap;
            word-wrap: break-word;
            font-family: 'Fira Code', monospace, Courier;
            font-size: 0.85rem;
            color: #cbd5e1;
            line-height: 1.5;
        }}
        
        .pane i {{
            color: var(--text-muted);
            font-size: 0.9rem;
        }}
        
        .risk-box {{
            background: rgba(251, 191, 36, 0.04);
            border-left: 4px solid var(--accent-medium);
            padding: 1.5rem;
            border-radius: 0 12px 12px 0;
            border-top: 1px solid rgba(251, 191, 36, 0.1);
            border-right: 1px solid rgba(251, 191, 36, 0.1);
            border-bottom: 1px solid rgba(251, 191, 36, 0.1);
        }}
        
        .risk-box strong {{
            color: var(--accent-medium);
            font-family: 'Outfit', sans-serif;
            font-size: 1.1rem;
            display: block;
            margin-bottom: 0.5rem;
        }}
        
        .risk-box p {{
            color: #e5e7eb;
            font-size: 0.98rem;
            line-height: 1.6;
        }}
        
        .no-changes {{
            background: var(--bg-card);
            border: 1px dashed var(--border);
            border-radius: 16px;
            padding: 4rem 2rem;
            text-align: center;
        }}
        
        .no-changes h3 {{
            font-size: 1.5rem;
            margin-bottom: 0.5rem;
        }}
        
        .no-changes p {{
            color: var(--text-muted);
        }}
    </style>
    <script>
        function toggleDetails(idx) {{
            const body = document.getElementById('details-' + idx);
            const btn = document.getElementById('btn-' + idx);
            const card = body.parentElement;
            
            if (body.style.display === 'none') {{
                body.style.display = 'block';
                btn.textContent = 'Hide Details';
                card.classList.add('expanded');
            }} else {{
                body.style.display = 'none';
                btn.textContent = 'View Details';
                card.classList.remove('expanded');
            }}
        }}
        
        function filterSeverity(sev, event) {{
            const cards = document.querySelectorAll('.diff-card');
            const tabs = document.querySelectorAll('.tab');
            
            tabs.forEach(tab => tab.classList.remove('active'));
            event.target.classList.add('active');
            
            cards.forEach(card => {{
                if (sev === 'all' || card.getAttribute('data-severity') === sev) {{
                    card.style.display = 'block';
                }} else {{
                    card.style.display = 'none';
                }}
            }});
        }}
    </script>
</head>
<body>
    <div class="container">
        <header>
            <div class="header-title-wrapper">
                <div>
                    <h1>🏛️ Transaction Confirmation Audit</h1>
                    <p style="color: var(--text-muted); font-size: 1.05rem;">Semantic Risk Analysis & Visual Difference Dashboard</p>
                </div>
            </div>
            
            <div class="meta-grid" style="margin-top: 2rem;">
                <div class="meta-item">
                    <strong>🏛️ Original Template</strong>
                    {safe_html(report_data.get('template_name'))}
                </div>
                <div class="meta-item">
                    <strong>✍️ Executed Confirmation</strong>
                    {safe_html(report_data.get('confirmation_name'))}
                </div>
                <div class="meta-item">
                    <strong>📅 Audit Timestamp</strong>
                    {safe_html(report_data.get('audit_timestamp'))}
                </div>
            </div>
        </header>
        
        <section class="dashboard">
            <div class="stat-card changes">
                <div class="stat-num blue">{safe_html(report_data.get('total_changes', 0))}</div>
                <div class="stat-label">Total Modifications Detected</div>
            </div>
            <div class="stat-card risks">
                <div class="stat-num red">{safe_html(report_data.get('critical_risks_count', 0))}</div>
                <div class="stat-label">High/Critical Risk Shifts</div>
            </div>
        </section>
        
        <section class="summary-box">
            <h2>
                <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                </svg>
                Executive Summary
            </h2>
            <p>{safe_html(report_data.get('summary_analysis'))}</p>
        </section>
        
        <section class="section-header-bar">
            <h2>Modification Audit List</h2>
            <div class="filter-tabs">
                <button class="tab active" onclick="filterSeverity('all', event)">All</button>
                <button class="tab" onclick="filterSeverity('high risk', event)">High Risk</button>
                <button class="tab" onclick="filterSeverity('medium risk', event)">Medium Risk</button>
                <button class="tab" onclick="filterSeverity('low risk', event)">Low Risk</button>
            </div>
        </section>
        
        <section class="diffs-list">
            {diffs_html}
        </section>
    </div>
</body>
</html>
"""
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    logger.info("Visual HTML report successfully written.")
