import sys
import os
from PIL import Image


def create_pdf_from_image(image_path: str) -> bool:
    """
    Convert an image file to a PDF and save to current directory.
    This is mainly to test image compression.
    """
    try:
        # Verify the file exists
        if not os.path.exists(image_path):
            print(f"Error: File not found: {image_path}")
            return False
        
        # Open the image
        img = Image.open(image_path)
        
        # Create output filename
        filename = os.path.basename(image_path)
        name_without_ext = os.path.splitext(filename)[0]
        output_path = os.path.join(os.getcwd(), f"{name_without_ext}.pdf")
        
        # Handle duplicate filenames
        counter = 1
        while os.path.exists(output_path):
            output_path = os.path.join(
                os.getcwd(), f"{name_without_ext}_{counter}.pdf"
            )
            counter += 1
        
        # Save as PDF with no compression (quality=100, no optimize)
        img.save(
            output_path,
            "PDF",
            resolution=100.0,
            quality=100,
            optimize=False,
            compress_level=0
        )
        print(f"PDF created successfully: {output_path}")
        return True
        
    except Exception as e:
        print(f"Error creating PDF: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pdfcreator.py <path_to_image>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    success = create_pdf_from_image(image_path)
    sys.exit(0 if success else 1)
