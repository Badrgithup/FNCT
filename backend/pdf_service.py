from fpdf import FPDF
import arabic_reshaper
from bidi.algorithm import get_display
import os

def generate_arabic_pdf(content: str, output_path: str):
    pdf = FPDF()
    pdf.add_page()
    
    # Load a Windows system font that supports Arabic
    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    if not os.path.exists(font_path):
        font_path = "C:\\Windows\\Fonts\\tahoma.ttf"
        
    pdf.add_font("Arabic", "", font_path)
    pdf.set_font("Arabic", size=14)
    
    # Process text line by line for RTL Arabic rendering
    lines = content.split('\n')
    for line in lines:
        if line.strip():
            # Reshape Arabic letters connecting
            reshaped_text = arabic_reshaper.reshape(line)
            # Reorder for Right-to-Left
            bidi_text = get_display(reshaped_text)
            pdf.multi_cell(0, 10, txt=bidi_text, align="R")
        else:
            pdf.ln(10) # Empty line
            
    pdf.output(output_path)
    return output_path
