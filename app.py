"""
AI Knowledge Research Assistant
A professional, enterprise-grade Streamlit application for information synthesis.
Collects, parses, and analyzes files (PDF, DOCX, TXT) and structured inputs to generate
in-depth research briefs using the official google.genai SDK and gemini-3.5-flash.
"""

import os
import streamlit as nn  # Standard import, but let's use 'import streamlit as st' for typical readability.
import streamlit as st
from dotenv import load_dotenv

from utils.document_parser import parse_document
from utils.exporters import format_brief_as_markdown
from ai.gemini_client import GeminiResearchClient

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Knowledge Research Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Typography and global styling */
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    .app-header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 2.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
    }
    
    .app-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.025em;
    }
    
    .app-subtitle {
        font-size: 1.1rem;
        color: #94a3b8;
        margin-top: 0.5rem;
        margin-bottom: 0;
        font-weight: 400;
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1e293b;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
        border-bottom: 1px solid #e2e8f0;
        padding-bottom: 0.25rem;
    }
    
    /* Document badges */
    .doc-badge {
        background-color: #f1f5f9;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 0.5rem 0.75rem;
        margin-bottom: 0.5rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .doc-badge-name {
        font-weight: 500;
        font-size: 0.875rem;
        color: #334155;
    }
    
    .doc-badge-meta {
        font-size: 0.75rem;
        color: #64748b;
    }
    
    /* Disclaimer footer */
    .disclaimer-text {
        font-size: 0.85rem;
        color: #64748b;
        text-align: center;
        padding: 1.5rem;
        border-top: 1px solid #e2e8f0;
        margin-top: 3rem;
    }
    
    /* Styled metric counts */
    .stat-card {
        background-color: #f8fafc;
        border: 1px solid #f1f5f9;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    
    .stat-val {
        font-size: 1.8rem;
        font-weight: 700;
        color: #0f172a;
    }
    
    .stat-lbl {
        font-size: 0.75rem;
        text-transform: uppercase;
        color: #64748b;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ----------------- SESSION STATE SETUP -----------------
if "parsed_documents" not in st.session_state:
    st.session_state.parsed_documents = {}  # filename -> {name, text, size}

if "research_brief" not in st.session_state:
    st.session_state.research_brief = None

if "research_topic" not in st.session_state:
    st.session_state.research_topic = ""

if "user_notes" not in st.session_state:
    st.session_state.user_notes = ""

# ----------------- SIDEBAR CONFIG -----------------
with st.sidebar:
    # st.image("https://img.icons8.com/fluency/96/search-database.png", width=64)
    # st.markdown("### Assistant Configuration")
    st.markdown(
    "<div style='font-size: 48px; text-align: center;'>🔍</div>",
    unsafe_allow_html=True
    )

    # API Key Configuration
    env_api_key = os.environ.get("GEMINI_API_KEY", "")
    
    if env_api_key:
        st.success("🔑 API Key loaded from environment (.env)")
        api_key = env_api_key
    else:
        st.warning("⚠️ No API Key found in environment (.env)")
        user_key = st.text_input(
            "Enter Gemini API Key:",
            type="password",
            help="Get an API key from Google AI Studio",
            placeholder="AIzaSy..."
        )
        if user_key:
            st.success("🔑 Temporary API Key configured.")
            api_key = user_key
        else:
            api_key = None
            
    st.markdown("---")
    
    # Stats & Status
    st.markdown("### Session Statistics")
    col_stat1, col_stat2 = st.columns(2)
    with col_stat1:
        st.markdown(
            f'<div class="stat-card"><div class="stat-val">{len(st.session_state.parsed_documents)}</div><div class="stat-lbl">Documents</div></div>',
            unsafe_allow_html=True
        )
    with col_stat2:
        words = sum(len(doc["text"].split()) for doc in st.session_state.parsed_documents.values())
        st.markdown(
            f'<div class="stat-card"><div class="stat-val">{words:,}</div><div class="stat-lbl">Total Words</div></div>',
            unsafe_allow_html=True
        )
        
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🗑️ Reset Application State", use_container_width=True):
        st.session_state.parsed_documents = {}
        st.session_state.research_brief = None
        st.session_state.research_topic = ""
        st.session_state.user_notes = ""
        st.success("Reset completed!")
        st.rerun()

# ----------------- MAIN LAYOUT -----------------

# Application Header Banner
st.markdown(
    """
    <div class="app-header">
        <h1 class="app-title">AI Knowledge Research Assistant</h1>
        <p class="app-subtitle">Compile, analyze, and synthesize professional research briefs from multi-source data documents.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Split Workspace layout (Control Panel on Left, Brief Dashboard on Right)
col_left, col_right = st.columns([2, 3], gap="large")

# ----------------- LEFT COLUMN: INPUTS & COLLECTION -----------------
with col_left:
    st.markdown("### 🛠️ Research Input Control Panel")
    
    # Topic Input
    st.session_state.research_topic = st.text_input(
        "Research Topic / Objective:",
        value=st.session_state.research_topic,
        placeholder="e.g. Next-Generation Battery Technologies: Sodium-ion vs Lithium-sulfur",
        help="Specify the primary subject matter or research question you want to synthesize."
    )
    
    # Text notes input
    st.session_state.user_notes = st.text_area(
        "Additional Guidelines & Research Context:",
        value=st.session_state.user_notes,
        height=120,
        placeholder="e.g. Focus on manufacturing scalability, raw material scarcity, and patent trends over the last 3 years.",
        help="Add secondary context, specific sections to highlight, or formatting requirements."
    )
    
    # File Uploader
    st.markdown("##### Upload Source Materials")
    uploaded_files = st.file_uploader(
        "Supports PDF, DOCX, and TXT formats",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        help="These documents will be parsed and injected into the Gemini context for synthesis."
    )
    
    # Parse and store files
    if uploaded_files:
        for file in uploaded_files:
            if file.name not in st.session_state.parsed_documents:
                try:
                    file_bytes = file.read()
                    with st.spinner(f"Extracting content from {file.name}..."):
                        text_content = parse_document(file.name, file_bytes)
                        st.session_state.parsed_documents[file.name] = {
                            "name": file.name,
                            "text": text_content,
                            "size": len(file_bytes)
                        }
                    st.success(f"Successfully loaded: {file.name}")
                except Exception as e:
                    st.error(f"Error parsing {file.name}: {str(e)}")
                    
    # Document Manager / Previewer
    if st.session_state.parsed_documents:
        st.markdown("##### Uploaded Documents:")
        for name, doc in list(st.session_state.parsed_documents.items()):
            # Render a custom file card
            with st.container(border=True):
                sub_col1, sub_col2 = st.columns([5, 1])
                sub_col1.markdown(f"📄 **{name}**")
                sub_col1.markdown(
                    f'<span class="doc-badge-meta">Size: {doc["size"]/1024:.1f} KB | {len(doc["text"].split())} words</span>',
                    unsafe_allow_html=True
                )
                if sub_col2.button("Remove", key=f"del_{name}"):
                    del st.session_state.parsed_documents[name]
                    st.rerun()
                    
    # Trigger Action Button
    st.markdown("<br>", unsafe_allow_html=True)
    generate_disabled = not st.session_state.research_topic.strip() or not api_key
    
    if not api_key:
        st.info("💡 Please set or enter your Gemini API Key to enable synthesis.")
    elif not st.session_state.research_topic.strip():
        st.info("💡 Enter a Research Topic to enable synthesis.")
        
    if st.button(
        "🚀 Generate Structured Research Brief",
        type="primary",
        disabled=generate_disabled,
        use_container_width=True
    ):
        try:
            with st.spinner("Analyzing source materials and synthesizing structured research brief..."):
                # Initialize client
                client = GeminiResearchClient(api_key=api_key)
                
                # Format document payload
                docs_payload = [
                    {"name": doc["name"], "text": doc["text"]}
                    for doc in st.session_state.parsed_documents.values()
                ]
                
                # Fetch brief
                brief_output = client.generate_research_brief(
                    topic=st.session_state.research_topic,
                    user_notes=st.session_state.user_notes,
                    documents=docs_payload
                )
                
                st.session_state.research_brief = brief_output
                st.balloons()
                st.success("Research brief compiled successfully!")
        except Exception as e:
            st.error(f"Synthesis failed: {str(e)}")

# ----------------- RIGHT COLUMN: OUTPUT DASHBOARD -----------------
with col_right:
    st.markdown("### 📊 Synthesized Research Dashboard")
    
    if st.session_state.research_brief is None:
        # Empty state dashboard guidance
        with st.container(border=True):
            st.markdown(
                """
                <div style="text-align: center; padding: 3rem 1.5rem;">
                    <div style="font-size:80px; margin-bottom:1.5rem;">📂</div>
                    <h4>No Research Brief Generated Yet</h4>
                    <p style="color: #64748b; font-size: 0.95rem; max-width: 400px; margin: 0 auto 1.5rem auto;">
                        To compile a research brief, configure your API key, define a topic, upload source documents, and trigger the analysis.
                    </p>
                    <div style="text-align: left; background-color: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 1.2rem; max-width: 480px; margin: 0 auto;">
                        <span style="font-weight: 600; font-size: 0.85rem; color:#475569; text-transform:uppercase; letter-spacing:0.05em;">Quick Start Guide:</span>
                        <ul style="margin-top: 0.5rem; margin-bottom: 0; padding-left: 1.2rem; font-size: 0.9rem; color: #475569;">
                            <li>Specify the research topic in the input field.</li>
                            <li>Upload PDFs, DOCX files, or plain text notes to analyze.</li>
                            <li>Press the blue 'Generate' button to invoke the synthesis.</li>
                        </ul>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        brief = st.session_state.research_brief
        
        # Action Toolbar (Exporting)
        md_text = format_brief_as_markdown(
            brief=brief,
            topic=st.session_state.research_topic,
            user_notes=st.session_state.user_notes
        )
        
        with st.container(border=True):
            sub_col1, sub_col2 = st.columns([3, 2])
            sub_col1.markdown("💾 **Export Research Report**")
            sub_col2.download_button(
                label="📥 Download Markdown (.md)",
                data=md_text,
                file_name=f"research_brief_{st.session_state.research_topic.lower().replace(' ', '_')}.md",
                mime="text/markdown",
                use_container_width=True
            )
            
        # Display output in tabs
        tab_overview, tab_details, tab_risks, tab_verification = st.tabs([
            "📋 Brief Overview",
            "🔍 Detailed Analysis",
            "⚠️ Risks & Questions",
            "🛡️ Source Verification"
        ])
        
        # Tab 1: Brief Overview
        with tab_overview:
            st.markdown("#### 1. Executive Summary")
            st.write(brief.get("executive_summary", "No summary provided."))
            
            st.markdown("---")
            st.markdown("#### 2. Main Findings")
            for item in brief.get("main_findings", []):
                st.markdown(f"- {item}")
                
            st.markdown("---")
            st.markdown("#### 3. Recommended Next Steps")
            for item in brief.get("next_steps", []):
                st.markdown(f"- [ ] {item}")
                
        # Tab 2: Detailed Analysis
        with tab_details:
            st.markdown("#### 1. Themes & Patterns")
            for item in brief.get("themes_patterns", []):
                st.markdown(f"- {item}")
                
            st.markdown("---")
            st.markdown("#### 2. Key Facts & Stats")
            for item in brief.get("key_facts", []):
                st.markdown(f"- {item}")
                
            st.markdown("---")
            st.markdown("#### 3. Supporting Details")
            for item in brief.get("important_details", []):
                st.markdown(f"- {item}")
                
        # Tab 3: Risks & Questions
        with tab_risks:
            st.markdown("#### ⚠️ Risks and Concerns")
            for item in brief.get("risks_concerns", []):
                st.markdown(f"- {item}")
                
            st.markdown("---")
            st.markdown("#### ❓ Open Questions")
            for item in brief.get("open_questions", []):
                st.markdown(f"- {item}")
                
        # Tab 4: Source Verification
        with tab_verification:
            st.markdown("#### 🛡️ AI Verification Checklist")
            st.info("The following specific items/data points were found in the source documents. Human review is recommended to crosscheck their factual validity:")
            for item in brief.get("verification_checklist", []):
                st.checkbox(item, key=f"chk_{item[:40]}")
                
            st.markdown("---")
            st.markdown("#### 📄 Sources Reviewed")
            for item in brief.get("sources_reviewed", []):
                st.markdown(f"- {item}")
                
            st.markdown("---")
            st.markdown("#### 🛑 AI Model Limitations")
            st.warning(brief.get("limitations", "No specific limitations noted."))

# Professional warning footer displayed prominently
st.markdown(
    """
    <div class="disclaimer-text">
        🔒 <b>API Key Security</b>: Your key is kept only in memory or local environment configurations. It is never transmitted to 3rd parties except directly to Google's Gen AI endpoint.<br/>
        ⚖️ <b>AI Disclaimer</b>: AI-generated information requires human review and verification. Please cross-reference all figures and sources.
    </div>
    """,
    unsafe_allow_html=True
)
