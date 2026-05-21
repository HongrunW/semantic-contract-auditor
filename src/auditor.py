import os
import logging
import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("Auditor")

class DifferenceItem(BaseModel):
    section_title: str = Field(
        description="The section or clause name where the difference is located (e.g., 'Dispute Resolution', 'Disruption Event')."
    )
    diff_type: str = Field(
        description="Type of difference: 'Added Clause', 'Modified Definition', 'Value Mismatch', 'Deleted Clause', 'Other'"
    )
    severity: str = Field(
        description="Severity/Risk level: 'High Risk' (significant shift in legal/financial liability), 'Medium Risk' (moderate shift), 'Low Risk' (minor details), 'Informational' (formatting, harmless updates)"
    )
    template_text: Optional[str] = Field(
        description="Wording or value from the bank's template. Null/None if the entire clause was added by the customer."
    )
    confirmation_text: Optional[str] = Field(
        description="Wording or value in the customer's confirmation. Null/None if the entire clause was deleted from the template."
    )
    description: str = Field(
        description="Clear, objective, and detailed explanation of what was added, removed, or changed."
    )
    risk_assessment: str = Field(
        description="Detailed explanation of the legal, operational, or financial risk this change introduces to the bank. Be professional and specific."
    )

class AuditReportSchema(BaseModel):
    template_name: str = Field(description="Name of the master template file audited.")
    confirmation_name: str = Field(description="Name of the customer confirmation file audited.")
    audit_timestamp: str = Field(description="ISO timestamp representing when the audit was conducted.")
    summary_analysis: str = Field(
        description="A robust executive summary highlighting key findings, the overall risk rating, and action items."
    )
    total_changes: int = Field(description="Total count of modifications detected.")
    critical_risks_count: int = Field(description="Count of 'High Risk' differences detected.")
    differences: List[DifferenceItem] = Field(description="Detailed list of differences found.")

class ConfirmationAuditor:
    def __init__(
        self, 
        project_id: Optional[str] = None, 
        location: Optional[str] = None, 
        model_name: Optional[str] = None
    ):
        """Initializes the official Google GenAI client via Gemini Enterprise Agent Platform.
        
        Args:
            project_id: The GCP project ID (defaults to GEAP_PROJECT_ID env var or 'your-gcp-project').
            location: The GCP location (defaults to GEAP_LOCATION env var or 'us-central1').
            model_name: The optional model name override (defaults to 'gemini-2.5-flash').
        """
        self.model_name = model_name or "gemini-2.5-flash"
        project_id = project_id or os.environ.get("GEAP_PROJECT_ID", "your-gcp-project")
        location = location or os.environ.get("GEAP_LOCATION", "us-central1")
            
        try:
            logger.info(f"Initializing Google GenAI Client via Gemini Enterprise Agent Platform (Project: {project_id}, Location: {location})...")
            self.client = genai.Client(vertexai=True, project=project_id, location=location)
            logger.info(f"GenAI Client successfully initialized using model: {self.model_name}")
        except Exception as e:
            logger.error(f"Failed to initialize GenAI Client via Gemini Enterprise Agent Platform: {e}")
            raise

    def audit_documents(self, template_text: str, confirmation_text: str, template_name: str, confirmation_name: str) -> AuditReportSchema:
        """Audits the confirmation text against the template text using Gemini with a structured Pydantic schema.
        
        Args:
            template_text: Extracted text of the bank master template.
            confirmation_text: Extracted text of the incoming customer confirmation.
            template_name: Filename of the template.
            confirmation_name: Filename of the confirmation.
            
        Returns:
            AuditReportSchema: The validated structured audit report.
        """
        logger.info(f"Initiating document audit for: {confirmation_name} vs {template_name}")
        
        prompt = f"""
        You are an expert financial contract auditor specializing in derivatives and transaction order confirmations.
        
        Your task is to audit an incoming Executed Customer Confirmation document against the Bank's Master Template.
        Identify all differences where the customer has made changes. This includes:
        1. Added new clauses, sections, or provisions not present in the template.
        2. Modified definitions or legal wordings (e.g., payment terms, calculation rules, dispute periods, disruption definitions).
        3. Value mismatches (e.g., different interest rates, trade dates, calculation amounts, premium amounts, trade IDs, counterparty names).
        4. Deleted clauses, sections, or provisions that were present in the template.
        
        Carefully read both texts. Provide a professional and precise risk assessment for every single difference, explaining why it matters to the bank and rating the severity of each change.
        
        Master Template Filename: {template_name}
        Executed Customer Confirmation Filename: {confirmation_name}
        
        Master Template Text:
        \"\"\"{template_text}\"\"\"
        
        Executed Customer Confirmation Text:
        \"\"\"{confirmation_text}\"\"\"
        """
        
        # Enforce a low temperature to ensure high objectivity, consistency and accuracy
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AuditReportSchema,
            system_instruction=(
                "You are a meticulous contract auditor. Your audit must be fully factual and objective. "
                "Do not miss any differences. Assess risk based on financial liability, operational overhead, and legal exposures."
            ),
            temperature=0.0,
        )
        
        logger.info(f"Sending audit request to Gemini ({self.model_name})...")
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config
            )
            
            logger.info("Received response from Gemini. Validating Pydantic structure...")
            
            # Parse the JSON response into Pydantic model
            report = AuditReportSchema.model_validate_json(response.text)
            
            # Override timestamp and names to ensure absolute consistency with inputs
            report.template_name = template_name
            report.confirmation_name = confirmation_name
            report.audit_timestamp = datetime.datetime.now().isoformat()
            
            logger.info(f"Audit successfully completed. Total changes detected: {report.total_changes}")
            return report
            
        except Exception as e:
            logger.error(f"Error during Gemini document audit: {e}")
            raise
