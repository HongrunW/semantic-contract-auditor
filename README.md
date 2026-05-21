# Transaction Confirmation Audit System

A high-fidelity, start-from-scratch Python system designed to parse, semantically audit, and visually report risk-rated differences between incoming customer transaction confirmations and standard bank templates.

---

## 🌟 Key Features

- **Semantic Contract Auditing**: Leverages Gemini's advanced language understanding to identify legal, financial, and operational wording shifts (e.g., changed day count fractions, added caps, or deleted default events) rather than simple text diffs.
- **Strict Schema Enforcement**: Guarantees 100% valid, predictable, and machine-readable audit reports by validating AI outputs against a strict Pydantic schema.
- **Premium Interactive Dashboards**: Compiles structured outputs into dark-themed visual HTML interfaces featuring HSL-tailored severity indicators, dynamic tabs, and collapsible side-by-side difference panes.
- **Enterprise Integration**: Ready for enterprise deployment via corporate Gemini Enterprise Agent Platform (using standard Application Default Credentials).

---

## ⚙️ Document Processing Workflow

The system processes your documents through four distinct, secure execution phases:

```mermaid
flowchart TD
    A[Bank Template PDF] -->|pypdf Ingestion| C(Template Plain Text)
    B[Customer Confirmation PDF] -->|pypdf Ingestion| D(Confirmation Plain Text)
    C & D -->|Gemini 2.5 / 3 Audit| E{Structured GenAI Core}
    E -->|Pydantic Validation| F[Structured JSON Report]
    F -->|Report Builder| G[Interactive Visual HTML]
    F -->|Report Builder| H[Executive Markdown Brief]
```

1. **PDF Text Ingestion (`src/pdf_parser.py`)**:
   * Extracts text page-by-page using the lightweight, pure-Python `pypdf` library.
   * Preserves text alignment, logs page counts, and gracefully flags scanned/blank pages.
2. **Semantic Audit (`src/auditor.py`)**:
   * Combines the template text and customer confirmation text into a specialized auditing prompt.
   * Instructs the LLM to act as a meticulous contract auditor, comparing payment terms, legal clauses, schedules, and operational thresholds.
3. **Structured Validation (`src/auditor.py`)**:
   * Enforces Gemini to reply *only* in JSON conforming to the custom `AuditReportSchema` using Pydantic validation.
   * Overrides audit timestamps and document identifiers programmatically to ensure exact input alignment.
4. **Report Compilation (`src/report_builder.py`)**:
   * Renders three distinct outputs inside your chosen output directory:
     * **JSON (`_audit.json`)**: For programmatic database storage or backend API ingestion.
     * **Markdown (`_audit.md`)**: For copy-pasting quick summaries directly into team emails or chats.
     * **HTML (`_audit.html`)**: For browser-based human review with interactive filters and side-by-side panels.

---

## 🧠 Model Selection & Rationale

Depending on the chosen authentication method, the system automatically selects the most reliable, high-performance model:

| Provider | Model | Use Case | Rationale |
| :--- | :--- | :--- | :--- |
| **Gemini Enterprise Agent Platform** | `gemini-2.5-flash` | Enterprise Production | Fully GA (Generally Available) model with high throughput and excellent structural reliability. |

### Core Model Configuration:
* **Temperature (`0.0`)**: Set to absolute zero to ensure maximum factual objectivity, consistency, and predictability (minimizing creative hallucination).
* **System Instructions**: Embedded system prompt establishing the persona of an expert financial contract auditor specializing in derivatives and risk assessment.

---

## 📋 Pydantic Structured Schema

To prevent parsing failures, the audit results are mapped to the following strict structures:

```python
from typing import List, Optional
from pydantic import BaseModel, Field

class DifferenceItem(BaseModel):
    section_title: str = Field(description="The section or clause name where the difference is located.")
    diff_type: str = Field(description="Type: 'Added Clause', 'Modified Definition', 'Value Mismatch', 'Deleted Clause', 'Other'")
    severity: str = Field(description="Risk Level: 'High Risk', 'Medium Risk', 'Low Risk', 'Informational'")
    template_text: Optional[str] = Field(description="Wording from the bank's template. Null if added.")
    confirmation_text: Optional[str] = Field(description="Wording in the customer's confirmation. Null if deleted.")
    description: str = Field(description="Detailed explanation of what changed.")
    risk_assessment: str = Field(description="Operational, legal, or financial risk this change introduces to the bank.")

class AuditReportSchema(BaseModel):
    template_name: str = Field(description="Name of the template file.")
    confirmation_name: str = Field(description="Name of the customer file.")
    audit_timestamp: str = Field(description="ISO execution timestamp.")
    summary_analysis: str = Field(description="Executive summary of overall findings and key takeaways.")
    total_changes: int = Field(description="Total count of modifications.")
    critical_risks_count: int = Field(description="Count of High Risk differences.")
    differences: List[DifferenceItem] = Field(description="Detailed list of differences.")
```

---

## 🚀 Setup & Execution

### 1. Prerequisites
Initialize the project environment and install the standard packages:
```bash
# Initialize virtual environment & install dependencies
uv sync
```

### 2. Execution (Gemini Enterprise Agent Platform)
Authenticate your system with standard Google Cloud **Application Default Credentials (ADC)**:
```bash
# Run the standard gcloud login (GCP Project is linked automatically via your local settings or ADC)
gcloud auth application-default login

# Execute the audit
uv run python src/main.py \
  --template synthetic/pair1_bank_template.pdf \
  --confirmation synthetic/pair1_customer_confirmation.pdf \
  --output-dir output/pair1
```



---

## 📊 Output Structure

Executing an audit creates a tailored folder structure:
```
output/pair1/
├── pair1_customer_confirmation_audit.json  # Structured raw data
├── pair1_customer_confirmation_audit.md    # Quick executive summary
└── pair1_customer_confirmation_audit.html  # Interactive browser portal
```

---

## 🔒 License & Proprietary Notice

This repository and all its contents are **proprietary**. All rights reserved. Unauthorized copying, distribution, or modification of this system or its source code via any medium is strictly prohibited.

