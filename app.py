"""
Streamlit app to compare original PDF with extracted Markdown content.
Side-by-side view with independent scrolling for full documents.
"""

import streamlit as st
import pymupdf
from pathlib import Path
from PIL import Image
import io

# Page configuration
st.set_page_config(
    page_title="PDF vs Markdown Comparison",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for scrollable containers
st.markdown("""
<style>
    .main > div {
        padding-top: 1rem;
    }
    .comparison-header {
        text-align: center;
        font-size: 1.3em;
        font-weight: bold;
        padding: 12px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 8px;
        margin-bottom: 15px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .scrollable-container {
        height: 75vh;
        overflow-y: scroll;
        overflow-x: hidden;
        border: 2px solid #e0e0e0;
        border-radius: 8px;
        padding: 20px;
        background-color: #ffffff;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }
    .pdf-container {
        background-color: #f5f5f5;
    }
    .md-container {
        background-color: #ffffff;
        line-height: 1.6;
        color: #333;
    }
    .page-separator {
        margin: 30px 0;
        padding: 10px;
        background-color: #e8f4f8;
        border-left: 4px solid #667eea;
        font-weight: bold;
        font-size: 1.1em;
    }
    h1 {
        text-align: center;
        color: #667eea;
        font-size: 2.5em;
        margin-bottom: 10px;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1.1em;
        margin-bottom: 20px;
    }
    /* Scrollbar styling */
    .scrollable-container::-webkit-scrollbar {
        width: 12px;
    }
    .scrollable-container::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    .scrollable-container::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 10px;
    }
    .scrollable-container::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.title("📄 PDF vs Markdown Comparison Viewer")
st.markdown('<p class="subtitle">Side-by-side document comparison with independent scrolling</p>', unsafe_allow_html=True)
st.markdown("---")

# Load files
@st.cache_data
def load_markdown(md_path: str) -> str:
    """Load markdown content from file."""
    return Path(md_path).read_text(encoding='utf-8')

@st.cache_data
def render_pdf_pages(pdf_path: str, pages: list[int]) -> list[tuple[int, Image.Image]]:
    """Render specified PDF pages as images."""
    doc = pymupdf.open(pdf_path)
    images = []
    
    for page_num in pages:
        page_index = page_num - 1
        if 0 <= page_index < len(doc):
            page = doc[page_index]
            # Render at high resolution
            mat = pymupdf.Matrix(2.5, 2.5)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            images.append((page_num, img))
    
    doc.close()
    return images

# File paths
PDF_PATH = "AR2024_C.pdf"
MD_PATH = "report.md"

# Pages that were extracted
EXTRACTED_PAGES = [1, 2, 3, 4, 5, 14]

try:
    # Load content
    md_content = load_markdown(MD_PATH)
    pdf_images = render_pdf_pages(PDF_PATH, EXTRACTED_PAGES)
    
    # Create two columns for side-by-side comparison
    col1, col2 = st.columns(2, gap="medium")
    
    with col1:
        st.markdown('<div class="comparison-header">📑 Original PDF Document</div>', 
                   unsafe_allow_html=True)
        
        # PDF scrollable container
        st.markdown('<div class="scrollable-container pdf-container">', unsafe_allow_html=True)
        
        # Display all PDF pages
        for page_num, img in pdf_images:
            st.markdown(f'<div class="page-separator">📄 Page {page_num}</div>', 
                       unsafe_allow_html=True)
            st.image(img, use_container_width=True)
            st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="comparison-header">📝 Extracted Markdown Content</div>', 
                   unsafe_allow_html=True)
        
        # Markdown scrollable container
        st.markdown('<div class="scrollable-container md-container">', unsafe_allow_html=True)
        
        # Display full markdown content
        st.markdown(md_content, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer with statistics
    st.markdown("---")
    st.markdown("### 📊 Document Statistics")
    
    stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
    
    with stat_col1:
        st.metric("Total Pages Extracted", len(EXTRACTED_PAGES))
    
    with stat_col2:
        st.metric("Total Characters", f"{len(md_content):,}")
    
    with stat_col3:
        word_count = len(md_content.split())
        st.metric("Total Words", f"{word_count:,}")
    
    with stat_col4:
        line_count = len(md_content.split('\n'))
        st.metric("Total Lines", f"{line_count:,}")
    
    # Page list
    st.markdown("---")
    st.markdown("### 📑 Extracted Pages")
    page_cols = st.columns(len(EXTRACTED_PAGES))
    for idx, page_num in enumerate(EXTRACTED_PAGES):
        with page_cols[idx]:
            st.info(f"Page {page_num}")

except FileNotFoundError as e:
    st.error(f"❌ File not found: {e}")
    st.info("Please make sure both 'AR2024_C.pdf' and 'report.md' exist in the project directory.")

except Exception as e:
    st.error(f"❌ An error occurred: {e}")
    st.exception(e)

# Sidebar with instructions
with st.sidebar:
    st.header("📖 How to Use")
    st.markdown("""
    ### Navigation
    - **Left Panel**: Original PDF pages with scrolling
    - **Right Panel**: Extracted Markdown with scrolling
    - **Independent scrolling** on each side
    - Scroll up/down to view content
    
    ### Display Features
    - ✅ Full document view
    - ✅ Independent scrolling on both sides
    - ✅ High-resolution PDF rendering (2.5x zoom)
    - ✅ Formatted Markdown display
    - ✅ Page separators in PDF view
    - ✅ Custom scrollbar styling
    - ✅ Side-by-side comparison
    
    ### Content
    - **PDF Pages**: 1, 2, 3, 4, 5, 14
    - **Source**: Annual Report 2024 (AR2024_C.pdf)
    - **Output**: report.md
    
    ### Tips
    - Use mouse wheel or trackpad to scroll
    - Each side scrolls independently
    - Page numbers are clearly marked
    - Total document statistics shown below
    """)
    
    st.markdown("---")
    st.markdown("**Extracted Pages:**")
    for page in EXTRACTED_PAGES:
        st.markdown(f"✓ Page {page}")
    
    st.markdown("---")
    st.markdown("**Files:**")
    st.code("📄 AR2024_C.pdf")
    st.code("📝 report.md")
    
    st.markdown("---")
    st.markdown("**Tech Stack:**")
    st.markdown("""
    - PyMuPDF (PDF rendering)
    - Streamlit (Web interface)
    - Pillow (Image processing)
    - pydantic-ai (OCR extraction)
    """)
