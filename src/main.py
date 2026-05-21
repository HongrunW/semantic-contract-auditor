import argparse
import json
import os
import sys
import logging
from datetime import datetime

from pdf_parser import extract_text_from_pdf
from auditor import ConfirmationAuditor
from report_builder import build_html_report

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("MainOrchestrator")

def load_dotenv(dotenv_path=".env"):
    """Natively load environment variables from a .env file if present."""
    if os.path.exists(dotenv_path):
        with open(dotenv_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, val = line.split("=", 1)
                    key = key.strip()
                    val = val.strip().strip("'\"")
                    os.environ[key] = val

def main():
    load_dotenv()
    parser = argparse.ArgumentParser(
        description="Audit executed customer PDF transaction confirmations against master bank templates."
    )
    parser.add_argument(
        "--template", 
        required=True, 
        help="Path to the Bank Master Template PDF file."
    )
    parser.add_argument(
        "--confirmation", 
        required=True, 
        help="Path to the Executed Customer Confirmation PDF file."
    )
    parser.add_argument(
        "--output-dir", 
        default="output", 
        help="Directory path where results will be saved."
    )

    args = parser.parse_args()
    
    print("\n==================================================")
    print("🏛️  PDF TRANSACTION AUDIT PIPELINE INITIALIZED")
    print("==================================================\n")
    
    # 1. Ingest documents
    try:
        print(f"Step 1: Parsing Bank Master Template PDF...")
        template_path = os.path.abspath(args.template)
        template_text = extract_text_from_pdf(template_path)
        
        print(f"Step 2: Parsing Executed Customer Confirmation PDF...")
        confirmation_path = os.path.abspath(args.confirmation)
        confirmation_text = extract_text_from_pdf(confirmation_path)
        
    except FileNotFoundError as fnf:
        print(f"\n❌ Ingestion Error: {fnf}", file=sys.stderr)
        sys.exit(1)
    except Exception as ex:
        print(f"\n❌ Ingestion Failure: {ex}", file=sys.stderr)
        sys.exit(1)
        
    # 2. Establish connection credentials
    try:
        print(f"Step 3: Initializing Google GenAI Client via Gemini Enterprise Agent Platform...")
        auditor = ConfirmationAuditor()
    except Exception as ex:
        print(f"\n❌ Authentication Failure: {ex}", file=sys.stderr)
        sys.exit(1)
        
    # 3. Perform comparison
    print(f"Step 4: Executing Deep Audit via Gemini 3...")
    try:
        report = auditor.audit_documents(
            template_text=template_text,
            confirmation_text=confirmation_text,
            template_name=os.path.basename(args.template),
            confirmation_name=os.path.basename(args.confirmation)
        )
    except Exception as ex:
        print(f"\n❌ Audit Engine Failure: {ex}", file=sys.stderr)
        sys.exit(1)
        
    # 4. Compile reports and artifacts
    print(f"Step 5: Saving artifacts to folder '{args.output_dir}'...")
    try:
        output_dir = os.path.abspath(args.output_dir)
        os.makedirs(output_dir, exist_ok=True)
        
        base_name = os.path.splitext(os.path.basename(args.confirmation))[0]
        
        # A. Save raw JSON Report
        json_path = os.path.join(output_dir, f"{base_name}_audit.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, indent=2)
        print(f"  💾 Saved JSON Report: {json_path}")
        
        # B. Generate Visual HTML Dashboard
        html_path = os.path.join(output_dir, f"{base_name}_audit.html")
        build_html_report(report.model_dump(), html_path)
        print(f"  💾 Generated Visual Dashboard: {html_path}")
        
        # C. Save Markdown Summary
        md_path = os.path.join(output_dir, f"{base_name}_audit.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# Audit Summary: {report.confirmation_name}\n\n")
            f.write(f"- **Audit Timestamp:** {report.audit_timestamp}\n")
            f.write(f"- **Master Template:** {report.template_name}\n")
            f.write(f"- **Total Modifications:** {report.total_changes}\n")
            f.write(f"- **Critical High-Risk Items:** {report.critical_risks_count}\n\n")
            f.write(f"## Executive Summary\n{report.summary_analysis}\n\n")
            f.write(f"## Detailed Modifications Table\n\n")
            f.write("| Section | Severity | Type | Wording Shift |\n")
            f.write("|---|---|---|---|\n")
            for diff in report.differences:
                f.write(f"| {diff.section_title} | **{diff.severity}** | {diff.diff_type} | {diff.description} |\n")
            f.write(f"\n\n*For details, side-by-side code changes, and financial risks, please open the [Interactive HTML Dashboard](./{os.path.basename(html_path)}).*")
        print(f"  💾 Saved Markdown Summary: {md_path}")
        
    except Exception as ex:
        print(f"\n❌ Report Generation Failure: {ex}", file=sys.stderr)
        sys.exit(1)
        
    print("\n==================================================")
    print("🎉 AUDIT SUCCESSFULLY COMPLETED")
    print(f"Detected {report.total_changes} changes. {report.critical_risks_count} are High Risk.")
    print("==================================================\n")
    
    # Exits with 1 if critical risks are found to support pipeline automation (e.g., flagging for human reviewers)
    if report.critical_risks_count > 0:
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
