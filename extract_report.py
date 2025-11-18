"""
Vision agent to extract all content (text and tables) from PNG images
and output to a single markdown file with page separations.
"""

from pydantic_ai import Agent, BinaryContent
from langfuse import get_client
from dotenv import load_dotenv
from pathlib import Path
import asyncio

load_dotenv()

# Initialize Langfuse
langfuse = get_client()

# Verify connection
if langfuse.auth_check():
    print("Langfuse client is authenticated and ready!")
    Agent.instrument_all()
else:
    print("Authentication failed. Please check your credentials and host.")

# Vision Agent for document extraction
document_vision_agent = Agent(
    'openrouter:google/gemini-2.5-flash-lite',
    instrument=True,
    system_prompt="""You are an expert document analysis assistant. 
    
Your task is to extract ALL content from document images including:
- All text content (headings, paragraphs, lists, footnotes)
- All tables (preserve structure using markdown table format)
- All numerical data and figures
- Section headers and titles

Output the content in clean, well-formatted Markdown.
For tables, use proper markdown table syntax with | separators and alignment.
Preserve the document structure and hierarchy.
Be thorough and accurate."""
)


async def extract_page_content(image_path: Path, page_number: int) -> str:
    """
    Extract content from a single page image using vision agent.
    
    Args:
        image_path: Path to the PNG image file
        page_number: Page number for reference
    
    Returns:
        Markdown-formatted content extracted from the page
    """
    if not image_path.exists():
        raise ValueError(f"Image file not found: {image_path}")
    
    print(f"📄 Processing {image_path.name} (Page {page_number})...")
    
    # Read image data
    image_data = image_path.read_bytes()
    
    # Use vision agent to extract content
    result = await document_vision_agent.run(
        [
            f"Extract all content from this document page (Page {page_number}). "
            "Include all text, headings, paragraphs, lists, and tables. "
            "Format tables using markdown table syntax. "
            "Preserve the document structure and hierarchy.",
            BinaryContent(data=image_data, media_type='image/png'),
        ]
    )
    
    print(f"   ✓ Content extracted from {image_path.name}")
    
    return result.output


async def process_all_pages(image_files: list[tuple[Path, int]], output_file: str):
    """
    Process all page images and combine into a single markdown file.
    
    Args:
        image_files: List of tuples (image_path, page_number)
        output_file: Output markdown file path
    """
    print("=" * 70)
    print("Starting document extraction process...")
    print("=" * 70)
    
    markdown_content = []
    
    # Add title and metadata
    markdown_content.append("# Annual Report 2024\n")
    markdown_content.append("*Extracted from AR2024_C.pdf*\n")
    markdown_content.append("---\n\n")
    
    # Process each page
    for image_path, page_num in image_files:
        # Extract content from page
        page_content = await extract_page_content(image_path, page_num)
        
        # Add page header
        markdown_content.append(f"## Page {page_num}\n\n")
        
        # Add extracted content
        markdown_content.append(page_content)
        
        # Add page break (markdown page separator)
        markdown_content.append("\n\n---\n\n")
        markdown_content.append('<div style="page-break-after: always;"></div>\n\n')
    
    # Combine all content
    full_markdown = "\n".join(markdown_content)
    
    # Write to output file
    output_path = Path(output_file)
    output_path.write_text(full_markdown, encoding='utf-8')
    
    print("\n" + "=" * 70)
    print(f"✅ Report generated successfully: {output_file}")
    print(f"   Total pages processed: {len(image_files)}")
    print(f"   Total characters: {len(full_markdown):,}")
    print("=" * 70)


async def main():
    """Main execution function."""
    
    # Define the pages to process in order
    pages = [
        ("page_001.png", 1),
        ("page_002.png", 2),
        ("page_003.png", 3),
        ("page_004.png", 4),
        ("page_005.png", 5),
        ("page_014.png", 14),
    ]
    
    # Convert to Path objects
    image_files = [(Path(filename), page_num) for filename, page_num in pages]
    
    # Process all pages and generate report
    await process_all_pages(image_files, "report.md")


if __name__ == "__main__":
    # Run the async main function
    asyncio.run(main())

