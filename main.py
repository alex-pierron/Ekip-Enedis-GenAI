import os
import fitz  # PyMuPDF
import PIL
from PIL.Image import Image
import pytesseract
import io


def extract_image_with_ref(pdf, xref) -> Image:
    # Extract the image data
    image = pdf.extract_image(xref)["image"]

    return PIL.Image.open(io.BytesIO(image))  # Convert image bytes to a PIL Image


def extract_images_from_page(pdf, page_num: int) -> list[Image]:

    # Get the page
    page = pdf.load_page(page_num - 1)
    image_info = page.get_image_info(
        xrefs=True
    )  # Get meta info for all displayed images

    images = []
    for info in image_info:
        if info.get("xref", None) is not None:  # Ensure xref is valid
            image_bytes = pdf.extract_image(info["xref"])["image"]
            img = PIL.Image.open(io.BytesIO(image_bytes))

            images.append(img)

    return images


def extract_and_save_images_from_pdf(
    extract_images_from_page, src_filepath, dst_dir=os.path.dirname(__file__)
):

    page_num = 7
    pdf_file = fitz.open(filepath)

    # create the images directory if it doesn't exist
    if not os.path.exists(os.path.join(dst_dir, "images")):
        os.makedirs(os.path.join(dst_dir, "images"))

    for i, img in enumerate(extract_images_from_page(pdf_file, page_num)):
        # save the image
        img.save(os.path.join(dst_dir, f"images/image{i}.png"))
        if text := pytesseract.image_to_string(img).strip():
            print(text)

import PyPDF2


def extract_pages(input_pdf_path, output_pdf_path, start_page, end_page):
    """
    Extract pages from start_page to end_page (inclusive) from the input PDF and save to a new PDF.

    Parameters:
    - input_pdf_path: Path to the source PDF
    - output_pdf_path: Path to save the extracted pages
    - start_page: The first page to extract (0-indexed)
    - end_page: The last page to extract (0-indexed)
    """
    # Open the input PDF file
    with open(input_pdf_path, "rb") as infile:
        pdf_reader = PyPDF2.PdfReader(infile)

        # Create a PDF writer object
        pdf_writer = PyPDF2.PdfWriter()

        # Extract pages within the range
        for page_num in range(start_page, end_page + 1):
            if page_num < len(pdf_reader.pages):
                pdf_writer.add_page(pdf_reader.pages[page_num])

        # Write the extracted pages to a new PDF
        with open(output_pdf_path, "wb") as outfile:
            pdf_writer.write(outfile)


if __name__ == "__main__":
    filepath = "/Users/gklajer/Downloads/Enedis/Revue-Médias - DR Nord-Pas-de-Calais du 02012025.pdf"
    # extract_and_save_images_from_pdf(extract_images_from_page, filepath)
    # Example usage
    input_pdf = "example.pdf"  # Path to the input PDF
    output_pdf = "extracted_range.pdf"  # Path to save the extracted pages
    start_page = 2  # Starting page number (0-indexed)
    end_page = 5  # Ending page number (0-indexed)

    extract_pages(input_pdf, output_pdf, start_page, end_page)
