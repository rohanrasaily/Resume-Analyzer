import re
import pypdf

def extract_text_from_pdf(file_path):
    """
    Reads a PDF file, checks for encryption, and extracts cleaned text.
    Raises ValueError for encryption or empty text.
    """
    try:
        reader = pypdf.PdfReader(file_path)
    except Exception as e:
        raise ValueError(f"Failed to read PDF file: {str(e)}")

    # Check for encryption
    if reader.is_encrypted:
        raise ValueError("The PDF file is encrypted or password-protected. Please upload an unencrypted file.")

    text_parts = []
    for page_num, page in enumerate(reader.pages):
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)

    full_text = "\n".join(text_parts)
    
    # Clean up whitespace and symbols
    cleaned_text = clean_text(full_text)
    
    if not cleaned_text.strip():
        raise ValueError("The PDF file appears to be empty or contains only scanned images (no selectable text).")

    return cleaned_text

def clean_text(text):
    """
    Normalizes whitespace and removes redundant symbols/newlines.
    """
    # Replace multiple spaces with a single space
    text = re.sub(r'[ \t]+', ' ', text)
    # Normalize line breaks
    text = re.sub(r'\r\n|\r', '\n', text)
    # Remove excessive newlines (more than two consecutive newlines)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()

def get_word_count(text):
    """
    Returns the total word count of the text.
    """
    words = text.split()
    return len(words)
