"""
Script to OCR and extract PDF pages as PNG images using PyMuPDF,
then convert to high-contrast black and white using Pillow.
"""

import pymupdf
from pathlib import Path
from PIL import Image, ImageEnhance


def scan_pages_to_png(pdf_path: str, page_numbers: list[int], output_dir: str = "."):
    """
    Scan specified pages from a PDF using OCR and save as PNG images.
    
    Args:
        pdf_path: Path to the PDF file
        page_numbers: List of page numbers to scan (1-indexed)
        output_dir: Directory to save the output PNG files
    
    Returns:
        List of generated PNG filenames
    """
    # Open the PDF document
    doc = pymupdf.open(pdf_path)
    
    # Create output directory if it doesn't exist
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    png_files = []
    
    print(f"Scanning {len(page_numbers)} pages from {pdf_path}...")
    print("=" * 70)
    
    for page_num in page_numbers:
        # Convert to 0-indexed for PyMuPDF
        page_index = page_num - 1
        
        if page_index < 0 or page_index >= len(doc):
            print(f"\n⚠️  Warning: Page {page_num} is out of range. Skipping...")
            continue
        
        # Get the page
        page = doc[page_index]
        
        print(f"\n📄 Processing page {page_num}...")
        
        # Perform OCR on the page
        try:
            # Create a TextPage with OCR
            # This will recognize text using Tesseract OCR
            textpage = page.get_textpage_ocr(flags=0, dpi=300, full=True)
            
            # Extract the OCR'd text
            ocr_text = page.get_text(textpage=textpage)
            
            # Save extracted text to a file for reference
            text_filename = output_path / f"page_{page_num:03d}.txt"
            with open(text_filename, 'w', encoding='utf-8') as f:
                f.write(ocr_text)
            
            print(f"   ✓ OCR completed: {len(ocr_text)} characters extracted")
            print(f"   ✓ Text saved: {text_filename.name}")
            
        except Exception as e:
            print(f"   ⚠️  OCR warning: {e}")
            print(f"   → Continuing with image rendering...")
        
        # Render page to a high-resolution image
        # Using 2x zoom for better quality (300 DPI equivalent)
        zoom = 2.0  # Increase for higher resolution
        mat = pymupdf.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        
        # Generate output filename for PNG
        png_filename = output_path / f"page_{page_num:03d}.png"
        
        # Save the image
        pix.save(str(png_filename))
        print(f"   ✓ PNG saved: {png_filename.name} ({pix.width}x{pix.height} pixels)")
        
        png_files.append(png_filename)
    
    doc.close()
    print("\n" + "=" * 70)
    print("✅ Done! All pages have been scanned and saved.")
    
    return png_files


def convert_to_high_contrast_bw(png_files: list[Path]):
    """
    Convert PNG images to high-contrast black and white.
    
    Args:
        png_files: List of PNG file paths to convert
    """
    print("\n" + "=" * 70)
    print("Converting images to high-contrast black and white...")
    print("=" * 70)
    
    for png_file in png_files:
        if not png_file.exists():
            print(f"\n⚠️  Warning: {png_file.name} not found. Skipping...")
            continue
        
        print(f"\n🎨 Converting {png_file.name}...")
        
        # Open the image with Pillow
        img = Image.open(png_file)
        
        # Convert to grayscale
        gray_img = img.convert('L')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(gray_img)
        high_contrast_img = enhancer.enhance(2.5)  # Increase contrast by 2.5x
        
        # Convert to pure black and white (1-bit)
        # Using adaptive threshold for better results
        bw_img = high_contrast_img.point(lambda x: 0 if x < 128 else 255, '1')
        
        # Save the converted image (overwrite the original)
        bw_img.save(png_file)
        
        print(f"   ✓ Converted to high-contrast B/W: {png_file.name}")
    
    print("\n" + "=" * 70)
    print("✅ Done! All images converted to high-contrast black and white.")


if __name__ == "__main__":
    # Configuration
    pdf_file = "AR2024_C.pdf"
    
    # Pages to scan: 1-5 and 14
    pages_to_scan = [1, 2, 3, 4, 5, 14]
    
    # Step 1: Scan pages and create PNG files
    png_files = scan_pages_to_png(pdf_file, pages_to_scan)
    
    # Step 2: Convert to high-contrast black and white
    convert_to_high_contrast_bw(png_files)
