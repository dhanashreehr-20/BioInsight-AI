# ============================================================
#  final_pubmed.py  —  BioInsight AI · PubMed Research Summarizer
#  Run with:  streamlit run final_pubmed.py
#  Install :  pip install biopython streamlit
# ============================================================

import re
import time
from collections import Counter
from Bio import Entrez
import streamlit as st

# ============================================================
#  PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="BioInsight AI",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
#  GLOBAL CSS
# ============================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

*, *::before, *::after { box-sizing: border-box; }
html, body, [class*="css"], .stApp {
    font-family: 'Inter', sans-serif !important;
    background-color: #FFFFFF !important;
    color: #1E293B !important;
}
.main .block-container {
    background-color: #FFFFFF !important;
    padding-top: 1.5rem !important;
    max-width: 1200px;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background-color: #F8FAFF !important;
    border-right: 2px solid #DBEAFE !important;
    min-width: 280px !important;
}
section[data-testid="stSidebar"] * { color: #0f172a !important; }
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] label { color: #1e293b !important; font-size: 0.88rem !important; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] strong { color: #0f172a !important; font-weight: 700 !important; }
header[data-testid="stHeader"] {
    background-color: #FFFFFF !important;
    border-bottom: 1px solid #E2E8F0;
}

/* ── All buttons — blue bg, white text ── */
.stButton > button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    padding: 0.5rem 1rem !important;
    width: 100%;
    transition: background-color 0.2s !important;
}
.stButton > button:hover { background-color: #1D4ED8 !important; color: #FFFFFF !important; }
.stButton > button:disabled { background-color: #93C5FD !important; cursor: not-allowed !important; }

.stFormSubmitButton > button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1.2rem !important;
    width: 100% !important;
}
.stFormSubmitButton > button:hover { background-color: #1D4ED8 !important; color: #FFFFFF !important; }

/* Topic buttons — light blue */
.topic-btn button {
    background-color: #EFF6FF !important;
    color: #1D4ED8 !important;
    border: 1.5px solid #93C5FD !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.83rem !important;
}
.topic-btn button:hover {
    background-color: #DBEAFE !important;
    border-color: #2563EB !important;
    color: #1E40AF !important;
}

/* Text input — always editable, never locked */
.stTextInput > div > div > input {
    background-color: #FFFFFF !important;
    border: 2px solid #CBD5E1 !important;
    border-radius: 10px !important;
    color: #0f172a !important;
    font-size: 0.95rem !important;
    padding: 0.65rem 1rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #2563EB !important;
    box-shadow: 0 0 0 3px rgba(37,99,235,0.15) !important;
}
.stTextInput > div > div > input::placeholder { color: #94A3B8 !important; }

/* Slider */
.stSlider label { color: #1e293b !important; font-weight: 600 !important; }

/* ── Statistics cards — pure HTML, always visible ── */
.stat-card {
    background-color: #EFF6FF;
    border: 2px solid #93C5FD;
    border-radius: 14px;
    padding: 1.2rem 0.8rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(37,99,235,0.10);
}
.stat-icon  { font-size: 1.4rem; display: block; margin-bottom: 0.25rem; }
.stat-value { font-size: 2rem; font-weight: 800; color: #1D4ED8; display: block; line-height: 1.2; }
.stat-label { font-size: 0.75rem; font-weight: 700; color: #1E40AF; display: block; margin-top: 0.2rem; }

/* Expander */
details {
    background-color: #F8FAFF !important;
    border: 1px solid #DBEAFE !important;
    border-radius: 10px !important;
    padding: 0.2rem !important;
}
details summary { color: #1E40AF !important; font-weight: 600 !important; }
details p, details div { color: #334155 !important; }

hr { border: none !important; border-top: 1.5px solid #E2E8F0 !important; margin: 1rem 0 !important; }
#MainMenu, footer { visibility: hidden !important; }

/* ── Paper cards ── */
.paper-card {
    background: #FFFFFF;
    border: 1.5px solid #BFDBFE;
    border-left: 5px solid #2563EB;
    border-radius: 14px;
    padding: 1.5rem 1.8rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 2px 12px rgba(37,99,235,0.08);
}
.paper-title { font-size: 1.08rem; font-weight: 700; color: #0F172A; line-height: 1.45; margin: 0.4rem 0 0.5rem 0; }
.pmid-badge {
    display: inline-block; background: #DBEAFE; color: #1D4ED8;
    border: 1px solid #93C5FD; border-radius: 6px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.72rem;
    font-weight: 600; padding: 2px 10px; margin-right: 8px;
}
.kw-pill {
    display: inline-block; background: #F0F9FF; color: #0369A1;
    border: 1px solid #BAE6FD; border-radius: 20px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.72rem;
    padding: 3px 11px; margin: 3px 3px 3px 0;
}
.sec-label {
    font-family: 'JetBrains Mono', monospace; font-size: 0.67rem;
    font-weight: 600; letter-spacing: 0.12em; text-transform: uppercase;
    margin-bottom: 0.7rem; display: block;
}
.lbl-blue   { color: #2563EB; }
.lbl-teal   { color: #0D9488; }
.lbl-amber  { color: #B45309; }
.lbl-purple { color: #6D28D9; }
.summary-text { color: #334155; font-size: 0.94rem; line-height: 1.78; }
.detail-card {
    background: #F8FAFF; border: 1px solid #E2E8F0;
    border-radius: 12px; padding: 1.1rem 1.3rem; height: 100%;
}
.finding-item {
    color: #14532D; font-size: 0.87rem; line-height: 1.65;
    border-left: 3px solid #22C55E; padding: 5px 8px 5px 12px;
    margin-bottom: 8px; background: #F0FDF4; border-radius: 0 6px 6px 0;
}
.gap-item {
    color: #78350F; font-size: 0.87rem; line-height: 1.65;
    border-left: 3px solid #F59E0B; padding: 5px 8px 5px 12px;
    margin-bottom: 8px; background: #FFFBEB; border-radius: 0 6px 6px 0;
}
.hyp-item {
    color: #3B0764; font-size: 0.87rem; line-height: 1.65;
    border-left: 3px solid #8B5CF6; padding: 5px 8px 5px 12px;
    margin-bottom: 8px; background: #F5F3FF; border-radius: 0 6px 6px 0;
}

/* ── DNA Loading Animation ── */
.dna-wrap {
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 3rem 0 2rem 0; background: #FFFFFF;
}
.dna-helix { animation: dnaFloat 1.8s ease-in-out infinite alternate; }
@keyframes dnaFloat {
    from { transform: translateY(0px)   rotate(0deg); }
    to   { transform: translateY(-10px) rotate(5deg); }
}
.dna-rung-1 { animation: rungPulse 1.2s 0.0s ease-in-out infinite alternate; }
.dna-rung-2 { animation: rungPulse 1.2s 0.2s ease-in-out infinite alternate; }
.dna-rung-3 { animation: rungPulse 1.2s 0.4s ease-in-out infinite alternate; }
.dna-rung-4 { animation: rungPulse 1.2s 0.6s ease-in-out infinite alternate; }
.dna-rung-5 { animation: rungPulse 1.2s 0.8s ease-in-out infinite alternate; }
.dna-rung-6 { animation: rungPulse 1.2s 1.0s ease-in-out infinite alternate; }
@keyframes rungPulse { from { opacity: 0.3; } to { opacity: 1.0; } }
.dna-msg {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem; color: #2563EB; letter-spacing: 0.18em;
    margin-top: 1.3rem; font-weight: 700;
    animation: blink 1.0s ease-in-out infinite alternate;
}
@keyframes blink { from { opacity: 0.4; } to { opacity: 1.0; } }
.dna-track {
    width: 200px; height: 5px; background: #DBEAFE;
    border-radius: 5px; overflow: hidden; margin-top: 1rem;
}
.dna-fill {
    height: 100%;
    background: linear-gradient(90deg, #2563EB, #06B6D4);
    border-radius: 5px;
    animation: scanBar 1.5s ease-in-out infinite;
}
@keyframes scanBar {
    0%   { width: 0%;  margin-left: 0%;   }
    50%  { width: 70%; margin-left: 15%;  }
    100% { width: 0%;  margin-left: 100%; }
}
.dna-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.70rem; color: #64748B;
    margin-top: 0.6rem; letter-spacing: 0.08em;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
#  DNA LOADER
# ============================================================
def dna_loader(msg="SEARCHING PUBMED DATABASE…", sub="Connecting to NCBI · Please wait"):
    return f"""
    <div class="dna-wrap">
      <svg class="dna-helix" width="80" height="160"
           viewBox="0 0 100 200" xmlns="http://www.w3.org/2000/svg">
        <path d="M20,5 C20,42 80,60 80,100 C80,140 20,158 20,195"
              fill="none" stroke="#2563EB" stroke-width="5" stroke-linecap="round"/>
        <path d="M80,5 C80,42 20,60 20,100 C20,140 80,158 80,195"
              fill="none" stroke="#06B6D4" stroke-width="5" stroke-linecap="round"/>
        <line class="dna-rung-1" x1="20" y1="22"  x2="80" y2="22"  stroke="#1D4ED8" stroke-width="4.5" stroke-linecap="round"/>
        <line class="dna-rung-2" x1="27" y1="46"  x2="73" y2="46"  stroke="#2563EB" stroke-width="3.5" stroke-linecap="round"/>
        <line class="dna-rung-3" x1="40" y1="70"  x2="60" y2="70"  stroke="#06B6D4" stroke-width="3"   stroke-linecap="round"/>
        <line class="dna-rung-4" x1="40" y1="100" x2="60" y2="100" stroke="#06B6D4" stroke-width="3"   stroke-linecap="round"/>
        <line class="dna-rung-5" x1="27" y1="130" x2="73" y2="130" stroke="#2563EB" stroke-width="3.5" stroke-linecap="round"/>
        <line class="dna-rung-6" x1="20" y1="155" x2="80" y2="155" stroke="#1D4ED8" stroke-width="4.5" stroke-linecap="round"/>
        <circle cx="20" cy="5"   r="6" fill="#2563EB"/>
        <circle cx="80" cy="5"   r="6" fill="#06B6D4"/>
        <circle cx="20" cy="195" r="6" fill="#06B6D4"/>
        <circle cx="80" cy="195" r="6" fill="#2563EB"/>
        <circle cx="50" cy="100" r="8" fill="#3B82F6" opacity="0.2"/>
      </svg>
      <div class="dna-msg">{msg}</div>
      <div class="dna-track"><div class="dna-fill"></div></div>
      <div class="dna-sub">{sub}</div>
    </div>
    """

# ============================================================
#  SESSION STATE
# ============================================================
if "auto_search" not in st.session_state:
    st.session_state.auto_search = ""
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

# ============================================================
#  PUBMED FETCHER
# ============================================================
Entrez.email = "pubmed.summarizer@research.local"

def search_pubmed(query: str, max_results: int = 5) -> list:
    try:
        handle  = Entrez.esearch(db="pubmed", term=query,
                                 retmax=max_results, sort="relevance")
        results = Entrez.read(handle)
        handle.close()
        return results["IdList"]
    except Exception as e:
        st.error(f"PubMed search failed: {e}")
        return []

def fetch_paper_details(pmid_list: list) -> list:
    papers = []
    for pmid in pmid_list:
        try:
            handle = Entrez.efetch(db="pubmed", id=pmid,
                                   rettype="abstract", retmode="xml")
            record = Entrez.read(handle)
            handle.close()
            article  = record["PubmedArticle"][0]["MedlineCitation"]["Article"]
            title    = str(article.get("ArticleTitle", "No title available"))
            secs     = article.get("Abstract", {}).get("AbstractText", [])
            abstract = " ".join(str(s) for s in secs) if secs else "Abstract not available."
            papers.append({
                "pmid":     pmid,
                "title":    title,
                "abstract": abstract,
                "url":      f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            })
            time.sleep(0.4)
        except Exception as e:
            st.warning(f"Could not fetch PMID {pmid}: {e}")
    return papers

def get_research_papers(query: str, max_results: int = 5) -> list:
    if not query.strip():
        return []
    pmids = search_pubmed(query.strip(), max_results)
    return fetch_paper_details(pmids) if pmids else []

# ============================================================
#  OFFLINE NLP ENGINE
# ============================================================
STOPWORDS = {
    "the","a","an","and","or","but","in","on","at","to","for","of","with",
    "by","from","up","about","into","through","during","is","are","was",
    "were","be","been","being","have","has","had","do","does","did","will",
    "would","could","should","may","might","shall","can","need","this",
    "that","these","those","i","we","our","their","its","it","they","he",
    "she","my","your","his","her","there","here","where","when","which",
    "who","what","how","than","then","so","if","as","not","no","nor",
    "also","both","each","few","more","most","other","some","such","only",
    "same","too","very","just","between","after","before","because","while",
    "although","however","therefore","thus","hence","study","studies",
    "result","results","conclusion","conclusions","method","methods",
    "patient","patients","treatment","treatments","group","groups","using",
    "used","use","based","found","shows","show","showed","compared","data",
    "analysis","significant","significantly","association","associated",
    "effect","effects","risk","increase","decreased","increased","higher",
    "lower","among","within","without","including","included",
    "versus","vs","p","ci","95","0","1","2","3","4","5","6","7","8","9"
}
FINDING_PATTERNS = [
    r'\b(significant(ly)?|demonstrate[sd]?|reveal[s]?|show[s]?|found|confirm[s]?)\b',
    r'\b(reduc(ed|tion|ing)|improv(ed|ement|ing)|increas(ed|ing)|decreas(ed|ing))\b',
    r'\b(associat(ed|ion)|correlat(ed|ion)|predict(ed|s|or))\b',
    r'\b(efficac(y|ious)|effective(ness)?|benefit(s|ed)?|superior|outperform)\b',
    r'\b(p\s*[<=>]\s*0\.\d+|odds ratio|hazard ratio|relative risk|confidence interval)\b',
]
GAP_PATTERNS = [
    r'\b(limit(ed|ation|ations|ing)|lack(s|ing)?|insufficient|unclear|unknown|warrant)\b',
    r'\b(further (study|studies|research|investigation|work|trials?)|more research)\b',
    r'\b(not (well|fully|completely|clearly)|remain[s]? (unknown|unclear|to be))\b',
    r'\b(heterogeneit|confound|bias|small sample|short.term|long.term)\b',
]
HYPOTHESIS_TEMPLATES = [
    "Future studies could investigate whether {kw1} and {kw2} interact synergistically to influence clinical outcomes.",
    "A randomised controlled trial comparing {kw1}-based approaches with standard protocols may clarify current inconsistencies.",
    "Longitudinal cohort studies examining {kw1} across diverse populations could strengthen causal inference.",
    "Multi-centre trials with larger sample sizes are needed to validate the observed effects of {kw2}.",
    "Mechanistic studies exploring the molecular relationship between {kw1} and {kw2} remain a priority.",
]

def split_sentences(text: str) -> list:
    sents = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sents if len(s.split()) >= 6]

def extract_words(text: str) -> list:
    text = re.sub(r"[^\w\s\-]", " ", text.lower())
    return [w for w in text.split() if w not in STOPWORDS and len(w) > 2]

def score_sentence(sent: str, q_words: set) -> float:
    words = set(extract_words(sent.lower()))
    return len(words & q_words) + min(len(sent.split()) / 25.0, 1.0)

def analyse_abstract(title: str, abstract: str, query: str) -> dict:
    combined  = f"{title}. {abstract}"
    sentences = split_sentences(combined)
    q_words   = set(extract_words(query))
    freq      = Counter(extract_words(combined))
    boosted   = {w: c + (3 if w in q_words else 0) for w, c in freq.items()}
    top_kw    = [w for w, _ in sorted(boosted.items(), key=lambda x: x[1], reverse=True)[:8]]
    scored    = sorted([(s, score_sentence(s, q_words)) for s in sentences],
                       key=lambda x: x[1], reverse=True)
    order     = {s: i for i, s in enumerate(sentences)}
    top3      = sorted([s for s, _ in scored[:3]], key=lambda s: order.get(s, 999))
    summary   = " ".join(top3) or abstract[:400] + "..."
    findings  = [s for s in sentences
                 if any(re.search(p, s.lower()) for p in FINDING_PATTERNS)][:4]
    if not findings:
        findings = [s for s, _ in scored[:2]]
    gaps = [s for s in sentences
            if any(re.search(p, s.lower()) for p in GAP_PATTERNS)][:3]
    if not gaps:
        gaps = [
            f"The long-term effects of {top_kw[0] if top_kw else 'this intervention'} remain insufficiently characterised.",
            "Generalisability across diverse demographic and ethnic populations requires further investigation.",
            "Mechanistic pathways underlying the observed associations are not fully elucidated."
        ]
    kw1        = top_kw[0] if top_kw else "this factor"
    kw2        = top_kw[1] if len(top_kw) > 1 else "related variables"
    hypotheses = [t.format(kw1=kw1, kw2=kw2) for t in HYPOTHESIS_TEMPLATES[:3]]
    return {"summary": summary, "findings": findings,
            "keywords": top_kw, "gaps": gaps, "hypotheses": hypotheses}

# ============================================================
#  RECOMMENDED TOPICS
# ============================================================
TOPICS = [
    ("🧠", "Alzheimer's Disease"),
    ("🎗️", "Breast Cancer Biomarkers"),
    ("✂️",  "CRISPR Gene Editing"),
    ("🩺", "Diabetes and Obesity"),
    ("🫁", "Lung Cancer Immunotherapy"),
    ("🧬", "Parkinson's Disease"),
    ("🤖", "AI in Medical Imaging"),
    ("🦠", "Gut Microbiome Analysis"),
]

# ============================================================
#  SIDEBAR
# ============================================================
with st.sidebar:
    st.markdown(
        "<div style='padding:0.6rem 0 0.3rem 0;'>"
        "<span style='font-size:1.5rem;'>🧬</span>"
        "<span style='font-size:1.1rem;font-weight:700;color:#0F172A;"
        "margin-left:8px;vertical-align:middle;'>BioInsight AI</span>"
        "</div>"
        "<div style='font-size:0.78rem;color:#475569;font-weight:500;"
        "margin-bottom:0.8rem;'>AI-Powered Biomedical Research Tool</div>",
        unsafe_allow_html=True
    )
    st.divider()

    st.markdown(
        "<p style='font-size:0.9rem;font-weight:700;color:#0F172A;"
        "margin-bottom:0.4rem;'>⚙️ Settings</p>",
        unsafe_allow_html=True
    )
    max_results = st.slider(
        "Papers to fetch", min_value=1, max_value=5, value=3, step=1,
        help="Fetch 1–5 papers per search"
    )
    st.divider()

    st.markdown(
        "<p style='font-size:0.9rem;font-weight:700;color:#0F172A;"
        "margin-bottom:0.5rem;'>📖 How It Works</p>"
        "<ul style='font-size:0.82rem;color:#334155;line-height:2;padding-left:1.1rem;'>"
        "<li>📡 Live data from <strong>PubMed / NCBI</strong></li>"
        "<li>🧠 <strong>Pure Python NLP</strong> — no AI API</li>"
        "<li>🔑 <strong>No API key</strong> needed</li>"
        "<li>✈️ NLP runs <strong>offline</strong></li>"
        "</ul>",
        unsafe_allow_html=True
    )
    st.divider()
    st.markdown(
        "<p style='font-size:0.75rem;color:#94A3B8;'>"
        "Data: PubMed/NCBI · Built with Biopython + Streamlit</p>",
        unsafe_allow_html=True
    )

# ============================================================
#  HERO HEADER
# ============================================================
st.markdown("""
<div style="background:linear-gradient(135deg,#EFF6FF 0%,#F0F9FF 60%,#F0FDFA 100%);
            border:1.5px solid #BFDBFE;border-radius:16px;
            padding:1.8rem 2.4rem;margin-bottom:1.6rem;
            position:relative;overflow:hidden;">
  <div style="position:absolute;right:2rem;top:50%;transform:translateY(-50%);
              font-size:6rem;opacity:0.06;pointer-events:none;">🧬</div>
  <div style="font-family:'JetBrains Mono',monospace;font-size:0.67rem;font-weight:600;
              letter-spacing:0.2em;color:#2563EB;margin-bottom:0.5rem;">
    NCBI · PUBMED · OFFLINE NLP ENGINE
  </div>
  <h1 style="font-size:2rem;font-weight:800;color:#0F172A;
             letter-spacing:-0.03em;margin:0 0 0.4rem 0;line-height:1.2;">
    🧬 BioInsight <span style="color:#2563EB;">AI</span>
  </h1>
  <p style="color:#334155;font-size:0.95rem;margin:0;line-height:1.65;font-weight:500;">
    AI-Powered PubMed Research Summarizer &amp; Hypothesis Generator<br>
    <span style="color:#64748B;font-size:0.87rem;font-weight:400;">
      Real PubMed papers &nbsp;·&nbsp; AI-style NLP summaries &nbsp;·&nbsp;
      Key findings &nbsp;·&nbsp; Research gaps &nbsp;·&nbsp;
      Future hypotheses &nbsp;·&nbsp; No API key needed
    </span>
  </p>
</div>
""", unsafe_allow_html=True)

# ============================================================
#  SEARCH FORM
# ============================================================
with st.form(key="search_form"):
    col_in, col_btn = st.columns([5, 1])
    with col_in:
        query_input = st.text_input(
            label="Search query",
            placeholder="🔍  Type a disease, gene, or topic — e.g. type 2 diabetes, CRISPR, Alzheimer's",
            label_visibility="collapsed",
        )
    with col_btn:
        submitted = st.form_submit_button(
            "🔍 Search",
            use_container_width=True,
            type="primary"
        )

active_query = ""

if submitted and query_input.strip():
    active_query = query_input.strip()
    st.session_state.auto_search = ""

elif st.session_state.auto_search:
    active_query = st.session_state.auto_search
    st.session_state.auto_search = ""

st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

# ============================================================
#  RECOMMENDED RESEARCH TOPICS
# ============================================================
st.markdown(
    "<h3 style='color:#0F172A;font-size:1.1rem;font-weight:700;"
    "margin-bottom:0.2rem;'>🔬 Recommended Research Topics</h3>"
    "<p style='color:#64748B;font-size:0.84rem;margin-bottom:0.9rem;'>"
    "Click any topic to instantly search PubMed</p>",
    unsafe_allow_html=True
)

row1 = st.columns(4)
row2 = st.columns(4)
all_cols = row1 + row2

for idx, (icon, topic) in enumerate(TOPICS):
    with all_cols[idx]:
        st.markdown('<div class="topic-btn">', unsafe_allow_html=True)
        if st.button(f"{icon}  {topic}", key=f"topic_{idx}", use_container_width=True):
            st.session_state.auto_search = topic
        st.markdown('</div>', unsafe_allow_html=True)

st.divider()

# ============================================================
#  SEARCH + RESULTS
# ============================================================
if active_query:
    st.session_state.last_query = active_query

    loader_slot = st.empty()
    loader_slot.markdown(
        dna_loader("SEARCHING PUBMED DATABASE…", "Querying NCBI · Fetching abstracts"),
        unsafe_allow_html=True
    )
    papers = get_research_papers(active_query, max_results=max_results)
    loader_slot.empty()

    if not papers:
        st.error("❌ No papers found. Try a different topic or check your internet connection.")

    else:
        st.success(f"✅ {len(papers)} paper(s) retrieved for **{active_query}**")
        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        nlp_results      = []
        total_keywords   = 0
        total_gaps       = 0
        total_hypotheses = 0

        nlp_slot = st.empty()
        nlp_slot.markdown(
            dna_loader("RUNNING NLP ANALYSIS…", "Extracting findings · Generating hypotheses"),
            unsafe_allow_html=True
        )
        for paper in papers:
            nlp = analyse_abstract(paper["title"], paper["abstract"], active_query)
            nlp_results.append(nlp)
            total_keywords   += len(nlp["keywords"])
            total_gaps       += len(nlp["gaps"])
            total_hypotheses += len(nlp["hypotheses"])
        nlp_slot.empty()

        # ── SESSION STATISTICS ──
        st.markdown(
            "<h3 style='color:#0F172A;font-size:1.05rem;font-weight:700;"
            "margin:0.4rem 0 0.9rem 0;'>📊 Session Statistics</h3>",
            unsafe_allow_html=True
        )
        stats = [
            ("📄", len(papers),      "Papers Fetched"),
            ("🧠", len(papers),      "Summaries"),
            ("🏷️", total_keywords,   "Keywords"),
            ("⚠️", total_gaps,       "Research Gaps"),
            ("🚀", total_hypotheses, "Hypotheses"),
        ]
        stat_cols = st.columns(5)
        for col, (icon, value, label) in zip(stat_cols, stats):
            with col:
                st.markdown(
                    f'<div class="stat-card">'
                    f'<span class="stat-icon">{icon}</span>'
                    f'<span class="stat-value">{value}</span>'
                    f'<span class="stat-label">{label}</span>'
                    f'</div>',
                    unsafe_allow_html=True
                )

        st.divider()

        st.markdown(
            f"<h3 style='color:#0F172A;font-size:1.05rem;font-weight:700;"
            f"margin-bottom:0.8rem;'>📑 Results for: "
            f"<em style='color:#2563EB;'>{active_query}</em></h3>",
            unsafe_allow_html=True
        )

        # ── Paper cards ──
        for i, (paper, nlp) in enumerate(zip(papers, nlp_results), start=1):
            kw_html = "".join(
                f'<span class="kw-pill">{kw}</span>' for kw in nlp["keywords"]
            )
            st.markdown(f"""
            <div class="paper-card">
              <div style="margin-bottom:0.5rem;">
                <span class="pmid-badge">📄 PMID {paper['pmid']}</span>
                <span style="font-family:'JetBrains Mono',monospace;font-size:0.68rem;
                             color:#94A3B8;font-weight:500;">
                  Paper {i} of {len(papers)}
                </span>
              </div>
              <div class="paper-title">{paper['title']}</div>
              <a href="{paper['url']}" target="_blank"
                 style="font-family:'JetBrains Mono',monospace;font-size:0.74rem;
                        color:#2563EB;text-decoration:none;font-weight:600;">
                ↗️ Open full paper on PubMed
              </a>
              <div style="margin-top:1.1rem;">
                <span class="sec-label lbl-blue">🏷️ Biomedical Keywords</span>
                <div style="margin-bottom:1rem;">{kw_html}</div>
                <span class="sec-label lbl-teal">🧠 AI Summary</span>
                <div class="summary-text">{nlp['summary']}</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander("📃 Original Abstract", expanded=False):
                st.write(paper["abstract"] or "Abstract not available.")

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(
                    '<div class="detail-card">'
                    '<span class="sec-label lbl-teal">🔬 Key Findings</span>'
                    + "".join(f'<div class="finding-item">{f}</div>' for f in nlp["findings"])
                    + "</div>", unsafe_allow_html=True
                )
            with c2:
                st.markdown(
                    '<div class="detail-card">'
                    '<span class="sec-label lbl-amber">⚠️ Research Gaps</span>'
                    + "".join(f'<div class="gap-item">{g}</div>' for g in nlp["gaps"])
                    + "</div>", unsafe_allow_html=True
                )
            with c3:
                st.markdown(
                    '<div class="detail-card">'
                    '<span class="sec-label lbl-purple">🚀 Future Hypotheses</span>'
                    + "".join(f'<div class="hyp-item">{h}</div>' for h in nlp["hypotheses"])
                    + "</div>", unsafe_allow_html=True
                )

            st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

        # ============================================================
        #  PAPER COMPARISON TABLE
        # ============================================================
        st.divider()

        st.markdown(
            "<h3 style='color:#0F172A;font-size:1.05rem;font-weight:700;"
            "margin-bottom:0.4rem;'>⚖️ Paper Comparison</h3>"
            "<p style='color:#64748B;font-size:0.85rem;margin-bottom:1rem;'>"
            "Side-by-side comparison of keywords, findings, gaps, and hypotheses across all papers</p>",
            unsafe_allow_html=True
        )

        # Build header cells (one column per paper)
        header_cells = "".join(
            f'<th style="background:#EFF6FF;color:#1D4ED8;font-family:JetBrains Mono,monospace;'
            f'font-size:0.73rem;font-weight:700;padding:10px 14px;border:1.5px solid #BFDBFE;'
            f'text-align:left;white-space:nowrap;min-width:200px;">📄 PMID {paper["pmid"]}</th>'
            for paper in papers
        )

        def comparison_row(label, color, items_list):
            row = (
                f'<tr><td style="background:#F8FAFF;font-family:JetBrains Mono,monospace;'
                f'font-size:0.72rem;font-weight:700;color:{color};padding:10px 14px;'
                f'border:1.5px solid #E2E8F0;white-space:nowrap;vertical-align:top;">'
                f'{label}</td>'
            )
            for items in items_list:
                cell_content = "".join(
                    f'<div style="margin-bottom:6px;font-size:0.82rem;color:#334155;'
                    f'line-height:1.55;">• {item}</div>'
                    for item in (items[:2] if items else ["—"])
                )
                row += (
                    f'<td style="padding:10px 14px;border:1.5px solid #E2E8F0;'
                    f'vertical-align:top;min-width:200px;">{cell_content}</td>'
                )
            row += "</tr>"
            return row

        # Keywords row (uses pill badges)
        kw_row = (
            '<tr><td style="background:#F8FAFF;font-family:JetBrains Mono,monospace;'
            'font-size:0.72rem;font-weight:700;color:#2563EB;padding:10px 14px;'
            'border:1.5px solid #E2E8F0;white-space:nowrap;vertical-align:top;">'
            '🏷️ Top Keywords</td>'
            + "".join(
                f'<td style="padding:10px 14px;border:1.5px solid #E2E8F0;'
                f'vertical-align:top;min-width:200px;">'
                + "".join(f'<span class="kw-pill">{kw}</span>' for kw in nlp["keywords"][:4])
                + "</td>"
                for nlp in nlp_results
            )
            + "</tr>"
        )

        table_html = (
            '<div style="overflow-x:auto;border-radius:14px;border:1.5px solid #BFDBFE;'
            'margin-bottom:1.5rem;">'
            '<table style="width:100%;border-collapse:collapse;background:#FFFFFF;">'
            '<thead><tr>'
            '<th style="background:#1D4ED8;color:#FFFFFF;font-family:JetBrains Mono,monospace;'
            'font-size:0.73rem;font-weight:700;padding:10px 14px;border:1.5px solid #1D4ED8;'
            'text-align:left;white-space:nowrap;">Dimension</th>'
            + header_cells
            + '</tr></thead><tbody>'
            + kw_row
            + comparison_row("🔬 Key Findings", "#0D9488", [nlp["findings"] for nlp in nlp_results])
            + comparison_row("⚠️ Research Gaps", "#B45309", [nlp["gaps"] for nlp in nlp_results])
            + comparison_row("🚀 Hypotheses",    "#6D28D9", [nlp["hypotheses"] for nlp in nlp_results])
            + "</tbody></table></div>"
        )
        st.markdown(table_html, unsafe_allow_html=True)

        # ── COMBINED SUMMARY PARAGRAPH ────────────────────────────────────
        st.divider()
        st.markdown(
            "<h3 style='color:#0F172A;font-size:1.05rem;font-weight:700;"
            "margin-bottom:0.6rem;'>📝 Combined Summary of All Fetched Papers</h3>",
            unsafe_allow_html=True
        )
        combined_sentences = []
        for paper, nlp in zip(papers, nlp_results):
            combined_sentences.append(
                f"Regarding <strong>{paper['title'][:80]}{'…' if len(paper['title']) > 80 else ''}</strong> "
                f"(PMID {paper['pmid']}): {nlp['summary']}"
            )
        combined_para = " ".join(combined_sentences)
        st.markdown(
            f"<div style='background:#F8FAFF;border:1.5px solid #BFDBFE;border-left:5px solid #2563EB;"
            f"border-radius:14px;padding:1.4rem 1.8rem;line-height:1.85;color:#1E293B;"
            f"font-size:0.93rem;'>{combined_para}</div>",
            unsafe_allow_html=True
        )

        st.success(
            f"✅ Analysis complete — {len(papers)} paper(s) summarised for '{active_query}'."
        )

# ── Welcome / empty state ──
elif not st.session_state.last_query:
    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.info("🔬 **Search PubMed**\n\nFetch top research papers on any biomedical topic")
    c2.info("🧠 **NLP Analysis**\n\nPlain-English summaries, key findings & research gaps")
    c3.info("🚀 **Hypotheses**\n\nFuture research directions — no API key needed")

# ── Footer ──
st.divider()
st.markdown(
    "<p style='text-align:center;color:#94A3B8;font-size:0.74rem;"
    "font-family:JetBrains Mono,monospace;'>"
    "🧬 BioInsight AI &nbsp;·&nbsp; Python · Biopython · Streamlit "
    "&nbsp;·&nbsp; Offline NLP · No AI API required"
    "</p>",
    unsafe_allow_html=True
)