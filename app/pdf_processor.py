from pdf2image import convert_from_path
from pathlib import Path
import os
from PIL import Image
import logging

# Configure logging
logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self, dpi=300, format='JPEG', quality=95):
        """
        Initialize PDF processor with conversion settings
        
        Args:
            dpi (int): DPI for image conversion (default: 300)
            format (str): Output image format (default: 'JPEG')
            quality (int): Image quality for JPEG (default: 95)
        """
        self.dpi = dpi
        self.format = format
        self.quality = quality
        logger.info(f"PDFProcessor initialized with DPI={dpi}, format={format}, quality={quality}")
    
    def convert_pdf_to_images(self, pdf_path, output_dir, pdf_name):
        """
        Convert PDF pages to individual images
        
        Args:
            pdf_path (str): Path to the PDF file
            output_dir (str): Directory to save extracted images
            pdf_name (str): Name of the PDF (for naming images)
            
        Returns:
            list: List of paths to extracted images
        """
        try:
            logger.info(f"Starting PDF conversion: {pdf_path}")
            logger.info(f"Output directory: {output_dir}")
            
            # Convert PDF to images
            images = convert_from_path(
                pdf_path,
                dpi=self.dpi,
                fmt=self.format.lower()
            )
            
            logger.info(f"PDF converted to {len(images)} images")
            
            image_paths = []
            
            # Save each page as a separate image
            for i, image in enumerate(images):
                # Create filename with page number (page_1.jpg, page_2.jpg, etc.)
                page_num = i + 1
                filename = f"page_{page_num}.jpg"
                image_path = os.path.join(output_dir, filename)
                
                # Save image with specified quality
                if self.format.upper() == 'JPEG':
                    image.save(image_path, 'JPEG', quality=self.quality, optimize=True)
                else:
                    image.save(image_path, self.format.upper())
                
                image_paths.append(image_path)
                logger.info(f"Saved page {page_num}: {image_path}")
            
            logger.info(f"Successfully converted {len(images)} pages from {pdf_name}")
            return image_paths
            
        except Exception as e:
            logger.error(f"Error converting PDF {pdf_path}: {str(e)}")
            raise Exception(f"Failed to convert PDF: {str(e)}")
    
    def get_pdf_info(self, pdf_path):
        """
        Get basic information about a PDF file
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            dict: PDF information including page count
        """
        try:
            logger.info(f"Getting PDF info for: {pdf_path}")
            images = convert_from_path(pdf_path, dpi=1)  # Low DPI for quick info
            info = {
                "page_count": len(images),
                "file_size": os.path.getsize(pdf_path),
                "file_path": pdf_path
            }
            logger.info(f"PDF info: {info}")
            return info
        except Exception as e:
            logger.error(f"Error getting PDF info for {pdf_path}: {str(e)}")
            raise Exception(f"Failed to get PDF info: {str(e)}")
    
    def validate_pdf(self, pdf_path):
        """
        Validate if a file is a valid PDF
        
        Args:
            pdf_path (str): Path to the PDF file
            
        Returns:
            bool: True if valid PDF, False otherwise
        """
        try:
            if not os.path.exists(pdf_path):
                logger.warning(f"PDF file does not exist: {pdf_path}")
                return False
            
            # Try to convert first page to check if it's a valid PDF
            images = convert_from_path(pdf_path, dpi=1, first_page=1, last_page=1)
            is_valid = len(images) > 0
            logger.info(f"PDF validation result for {pdf_path}: {is_valid}")
            return is_valid
            
        except Exception as e:
            logger.error(f"Error validating PDF {pdf_path}: {str(e)}")
            return False 