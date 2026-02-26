import os
import io
from PIL import Image
import fitz  # PyMuPDF


def run(filePath: str) -> bool:
    directory = os.path.dirname(filePath)
    filename = os.path.basename(filePath)
    name_without_ext, ext = os.path.splitext(filename)
    
    # Generate unique output path
    output_path = os.path.join(directory, f"small_{filename}")
    counter = 1
    while os.path.exists(output_path):
        output_path = os.path.join(
            directory, f"small_{name_without_ext}_{counter}{ext}"
        )
        counter += 1
    
    # Compress and save directly
    success = compress(filePath, output_path)
    return success


def compress(
    input_path: str,
    output_path: str,
    max_width=2400,
    max_height=2400,
    quality=80
) -> bool:
    """
    Compress images within a PDF while preserving text and structure.
    
    :param input_path: path to input PDF file
    :param output_path: path to save compressed PDF
    :param max_width: maximum width of images
    :param max_height: maximum height of images
    :param quality: JPEG quality (1-100)
    :return: True if successful, False otherwise
    """
    try:
        # Open PDF with PyMuPDF
        pdf_document = fitz.open(input_path)
        
        # Iterate through each page
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            
            # Get all images on the page
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                xref = img[0]  # xref is the image reference number
                
                try:
                    # Extract the image
                    base_image = pdf_document.extract_image(xref)
                    image_bytes = base_image["image"]
                    
                    # Open with PIL
                    pil_image = Image.open(io.BytesIO(image_bytes))
                    
                    # Skip if already small
                    if (pil_image.width <= max_width and
                            pil_image.height <= max_height):
                        continue
                    
                    # Convert to RGB if necessary
                    if pil_image.mode in ("RGBA", "LA", "P"):
                        if pil_image.mode == "P":
                            pil_image = pil_image.convert("RGBA")
                        background = Image.new(
                            "RGB", pil_image.size, (255, 255, 255)
                        )
                        if pil_image.mode in ("RGBA", "LA"):
                            alpha = pil_image.split()[-1]
                            background.paste(pil_image, mask=alpha)
                        else:
                            background.paste(pil_image)
                        pil_image = background
                    elif pil_image.mode != "RGB":
                        pil_image = pil_image.convert("RGB")
                    
                    # Calculate new size maintaining aspect ratio
                    pil_image.thumbnail((max_width, max_height), Image.LANCZOS)
                    
                    # Compress to JPEG
                    compressed_buffer = io.BytesIO()
                    pil_image.save(
                        compressed_buffer,
                        format="JPEG",
                        quality=quality,
                        optimize=True
                    )
                    compressed_bytes = compressed_buffer.getvalue()
                    
                    # Replace the image in the PDF
                    # Get the original image rectangle
                    img_rects = page.get_image_rects(xref)
                    if img_rects:
                        rect = img_rects[0]
                        # Remove old image and insert compressed one
                        page.delete_image(xref)
                        page.insert_image(
                            rect,
                            stream=compressed_bytes,
                            keep_proportion=True
                        )
                
                except Exception as e:
                    # Skip problematic images
                    print(f"Warning: Could not compress image {xref}: {e}")
                    continue
        
        # Save the modified PDF
        pdf_document.save(output_path, garbage=4, deflate=True)
        pdf_document.close()
        return True
        
    except Exception as e:
        print("Compression failed:", e)
        return False
