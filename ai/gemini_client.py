"""
Gemini API Client Integration
Uses the official Google Gen AI Python SDK (google-genai) and gemini-3.5-flash model
to generate structured research briefs with Pydantic JSON schemas.
"""

import os
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

class ResearchBrief(BaseModel):
    executive_summary: str = Field(
        ..., 
        description="A concise executive summary synthesizing the core findings and context of the research topic and provided documents."
    )
    main_findings: List[str] = Field(
        ..., 
        description="Top high-impact key findings, insights, or arguments extracted from the source material."
    )
    key_facts: List[str] = Field(
        ..., 
        description="Critical factual data points, concrete statistics, metrics, or timeline events."
    )
    important_details: List[str] = Field(
        ..., 
        description="Specific contextual details, secondary points, or background information supporting the findings."
    )
    themes_patterns: List[str] = Field(
        ..., 
        description="Identified common themes, trends, concepts, or patterns across the documents or topic area."
    )
    risks_concerns: List[str] = Field(
        ..., 
        description="Identified risks, caveats, red flags, warning signs, contradictions, or concerns in the information."
    )
    open_questions: List[str] = Field(
        ..., 
        description="Unanswered questions, gaps in the source data, or areas requiring further investigation."
    )
    next_steps: List[str] = Field(
        ..., 
        description="Actionable, strategic recommended next steps for a human researcher based on this brief."
    )
    sources_reviewed: List[str] = Field(
        ..., 
        description="List of filenames or source descriptors that were reviewed. (e.g. 'company_earnings.pdf', 'Market Knowledge base')."
    )
    verification_checklist: List[str] = Field(
        ..., 
        description="A checklist of specific claims, numbers, names, or quotes from the text that a human MUST manually check and verify."
    )
    limitations: str = Field(
        ..., 
        description="Details on AI limitations, potential biases in sources, or context gaps. Must end with: 'AI-generated information requires human review and verification.'"
    )


class GeminiResearchClient:
    """Wrapper client for the Google Gen AI API using gemini-3.5-flash."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the Gemini Client.
        If api_key is not provided, the SDK will look for GEMINI_API_KEY in the environment.
        """
        # Set api_key in environment if provided manually to make sure the SDK reads it
        if api_key:
            os.environ["GEMINI_API_KEY"] = api_key
            
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "Gemini API Key is missing. Please set GEMINI_API_KEY in a .env file "
                "or input it manually in the application sidebar."
            )
            
        # Instantiate the official Client from google.genai
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = "gemini-3.5-flash"
        
    def generate_research_brief(self, topic: str, user_notes: str, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generates a structured research brief using gemini-3.5-flash.
        
        Args:
            topic: The user's research topic.
            user_notes: Optional context or specific instructions.
            documents: A list of dicts with {"name": str, "text": str}.
            
        Returns:
            A dictionary matching the ResearchBrief schema.
        """
        # Construct the prompt
        prompt = self._build_prompt(topic, user_notes, documents)
        
        try:
            # Set up the structured response configuration using the Pydantic model
            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ResearchBrief,
                temperature=0.2, # Lower temperature for analytical rigor
                system_instruction=(
                    "You are a professional, elite information synthesis and research assistant. "
                    "Your goal is to parse information objectively, analyze it deeply, and present structure "
                    "without fabricating details. Always call out what is missing or unverified."
                )
            )
            
            # Call the models API
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config
            )
            
            # Response text will be valid JSON conforming to ResearchBrief schema
            import json
            brief_dict = json.loads(response.text)
            return brief_dict
            
        except Exception as e:
            raise RuntimeError(f"Failed to generate brief from Gemini API: {str(e)}")
            
    def _build_prompt(self, topic: str, user_notes: str, documents: List[Dict[str, Any]]) -> str:
        """Helper to build a detailed and clean prompt for the AI model."""
        prompt = [
            f"# RESEARCH WORKSPACE TOPIC: {topic}",
            ""
        ]
        
        if user_notes.strip():
            prompt.append("## USER INSTRUCTIONS & GUIDELINES:")
            prompt.append(user_notes.strip())
            prompt.append("")
            
        prompt.append("## RAW DATA & DOCUMENT CONTENT FOR SYNTHESIS:")
        if not documents:
            prompt.append("No reference documents were uploaded. Synthesize using public domain knowledge for the topic.")
        else:
            for idx, doc in enumerate(documents):
                name = doc.get("name", f"Document_{idx+1}")
                text = doc.get("text", "").strip()
                prompt.append(f"--- START DOCUMENT {idx+1}: {name} ---")
                prompt.append(text if text else "[Empty Document]")
                prompt.append(f"--- END DOCUMENT {idx+1}: {name} ---")
                prompt.append("")
                
        prompt.append("---")
        prompt.append("Perform a thorough, multi-perspective synthesis of the material above.")
        prompt.append("Ensure the 'sources_reviewed' list matches the exact filenames uploaded.")
        prompt.append("Double-check that all facts and statistics are mapped in the 'verification_checklist'.")
        
        return "\n".join(prompt)
