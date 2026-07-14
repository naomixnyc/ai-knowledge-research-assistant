# AI Knowledge Research Assistant

An enterprise-grade, polished AI Research Assistant application designed to streamline information retrieval, document parsing, and knowledge synthesis. Built using **Streamlit** and the official **Google Gen AI Python SDK** with the `gemini-3.5-flash` model.

> [!IMPORTANT]
> **Core Principle**: This tool accelerates information organization and research workflows. Human judgment remains essential when evaluating AI-generated information.

---

## Problem Being Solved
Modern knowledge workers, analysts, and engineers are constantly overwhelmed by information silos, sprawling documentations, and lengthy multi-page source materials (PDFs, DOCX files, raw meeting notes, transcripts). Extracting cohesive, cross-referenced findings, identifying key facts, mapping potential risks, and constructing actionable next steps typically takes hours of manual work. 

The **AI Knowledge Research Assistant** automates document parsing and semantic analysis, presenting a unified dashboard where information from multiple disparate documents is structured into a clean, professional research brief in seconds.

---

## Features
- **Multi-source Document Parsing**: Automatic text extraction from **PDF**, **DOCX**, and **TXT** files.
- **Unified Session State**: Streamlit state management ensures uploaded files and generated briefs remain active during view switching, tab exploration, or keyword searches.
- **Structured Knowledge Output**: Synthesizes structured data conforming to a strict JSON schema containing:
  - Executive Summary
  - Main Findings
  - Key Facts & Statistics
  - Themes and Patterns
  - Risks or Concerns
  - Open Questions & Research Gaps
  - Recommended Next Steps
  - Document Verification Checklist
- **Export Capabilities**: Download the complete report as standard Markdown (`.md`) format.
- **API Status Indicator & Key Security**: Allows configuring API key via environment variables or manual runtime overrides in a secure, non-persistent session state.

---

## System Architecture

```mermaid
graph TD
    User([User]) --> UI[Streamlit Frontend App - app.py]
    UI --> Uploads[Files: PDF, DOCX, TXT]
    UI --> Inputs[Research Topic & Notes]
    
    Uploads --> Parser[Document Parser - utils/document_parser.py]
    Parser --> State[(Streamlit Session State)]
    Inputs --> State
    
    State --> Gemini[Gemini Client - ai/gemini_client.py]
    Gemini -->|google.genai SDK| GeminiAPI[Gemini 3.5 Flash Model]
    
    GeminiAPI -->|Structured Brief JSON| Gemini
    Gemini --> State
    State --> Output[Dashboard UI Tabs & Export]
    Output --> MD[Download Markdown]
```

---

## Technology Stack
- **Core Framework**: [Streamlit](https://streamlit.io/) (1.30.0+)
- **LLM Integration**: [Google Gen AI Python SDK](https://github.com/google/generative-ai-python) (`google-genai` using `gemini-3.5-flash`)
- **Document Extractors**:
  - `PyPDF2` (for PDF text layout extraction)
  - `python-docx` (for Word paragraph and table extraction)
- **Environment Management**: `python-dotenv`

---

## Setup & Local Run Instructions

### 1. Prerequisites
Ensure you have **Python 3.10+** installed on your system.

### 2. Clone and Setup Environment
Navigate to your project folder and create a virtual environment:

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Open `.env` and fill in your Gemini API Key:
```text
GEMINI_API_KEY=AIzaSy...your_gemini_api_key...
```
*Note: If no API key is specified in the `.env` file, you can also paste your key directly in the sidebar interface.*

### 4. Running the Application Locally
Run the Streamlit application:

```bash
streamlit run app.py
```
This will start the server and open the application in your browser, typically at `http://localhost:8501`.

---

## Example Workflow
1. **Define the Topic**: Set the topic to *"Next-Generation Battery Technologies"*.
2. **Add Guidelines**: Enter *"Focus on manufacturing scalability, raw material constraints, and environmental impacts."*
3. **Upload Documents**: Drag and drop `solid_state_battery_brief.txt` from the `sample_documents/` folder.
4. **Generate**: Click **Generate Structured Research Brief**.
5. **Analyze & Export**: Review the organized tabs on the right side and click **Download Markdown** to save a copy.

---

## Limitations & AI Guardrails
- **File Limits**: Extremely large files (e.g. books > 1,000 pages) may exceed local file uploader buffers or require chunking.
- **Non-Textual Data**: Scanned PDF images require OCR (Optical Character Recognition) and will not be parsed by the lightweight text parser.
- **Model Constraints**: While `gemini-3.5-flash` features a 1M context window and low latency, it can occasionally experience hallucinations. Critical data points, metrics, and dates should be validated using the provided **AI Verification Checklist** tab.
