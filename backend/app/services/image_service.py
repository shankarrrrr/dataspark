"""
Image processing service with quality detection
"""
import zipfile
from io import BytesIO
from typing import Dict, List, Any, Tuple
from PIL import Image, ImageFilter, ImageEnhance
from sqlalchemy.orm import Session
import logging
import os

from ..models.job import ImageDatasetJob

logger = logging.getLogger(__name__)

class ImageService:
    
    @staticmethod
    def analyze_image_dataset(zip_content: bytes) -> Tuple[Dict, int, int]:
        """Analyze images in ZIP archive"""
        formats = {}
        dimensions = {}
        modes = {}
        image_count = 0
        corrupted_count = 0
        quality_warnings = []
        
        try:
            with zipfile.ZipFile(BytesIO(zip_content), 'r') as zip_ref:
                for filename in zip_ref.namelist():
                    if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')) and not filename.startswith('__MACOSX'):
                        try:
                            with zip_ref.open(filename) as image_file:
                                with Image.open(image_file) as img:
                                    image_count += 1
                                    
                                    # Track formats
                                    formats[img.format] = formats.get(img.format, 0) + 1
                                    
                                    # Track dimensions
                                    dim_key = f"{img.width}x{img.height}"
                                    dimensions[dim_key] = dimensions.get(dim_key, 0) + 1
                                    
                                    # Track color modes
                                    modes[img.mode] = modes.get(img.mode, 0) + 1
                                    
                                    # Quality checks
                                    if img.width < 64 or img.height < 64:
                                        quality_warnings.append(f"Low resolution image detected: {filename}")
                                    
                                    if img.width != img.height:
                                        # Non-square images (might need attention)
                                        pass
                                    
                        except Exception as e:
                            corrupted_count += 1
                            logger.warning(f"Corrupted or unreadable image: {filename} - {e}")
        
        except Exception as e:
            logger.error(f"Failed to analyze ZIP file: {e}")
            raise
        
        # Add quality warnings
        if corrupted_count > 0:
            quality_warnings.append(f"{corrupted_count} corrupted images detected")
        
        if len(dimensions) > 10:
            quality_warnings.append("High dimension variance - consider normalization")
        
        return {
            'formats': formats,
            'dimensions': dimensions,
            'modes': modes,
            'quality_warnings': quality_warnings
        }, image_count, corrupted_count
    
    @staticmethod
    def create_image_job(db: Session, user_id: int, filename: str, 
                        storage_path: str, image_count: int, 
                        corrupted_count: int, analysis_data: Dict) -> ImageDatasetJob:
        """Create image dataset job record"""
        job = ImageDatasetJob(
            user_id=user_id,
            original_zip_filename=filename,
            storage_path=storage_path,
            image_count=image_count,
            processing_status="analyzed",
            corrupted_images=corrupted_count,
            formats_detected=analysis_data.get('formats', {}),
            resolution_stats=analysis_data.get('dimensions', {})
        )
        
        db.add(job)
        db.commit()
        db.refresh(job)
        
        return job
    
    @staticmethod
    def process_image_dataset(job: ImageDatasetJob, actions: List[Dict[str, Any]]) -> str:
        """Process images with specified actions"""
        output_zip_path = job.storage_path.replace(".zip", "_processed.zip")
        
        try:
            with zipfile.ZipFile(job.storage_path, 'r') as original_zip, \
                 zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_DEFLATED) as processed_zip:
                
                for filename in original_zip.namelist():
                    if filename.lower().endswith(('.png', '.jpg', '.jpeg')) and not filename.startswith('__MACOSX'):
                        try:
                            with original_zip.open(filename) as image_file:
                                img = Image.open(image_file).convert("RGBA")
                                
                                # Apply actions
                                for action_item in actions:
                                    action_type = action_item.get("action")
                                    params = action_item.get("params", {})
                                    
                                    if action_type == "resize":
                                        width = params.get("width", 256)
                                        height = params.get("height", 256)
                                        
                                        if width and height:
                                            img = img.resize((int(width), int(height)), Image.Resampling.LANCZOS)
                                    
                                    elif action_type == "grayscale":
                                        img = img.convert("L")
                                    
                                    elif action_type == "blur":
                                        radius = params.get("radius", 2)
                                        img = img.filter(ImageFilter.GaussianBlur(radius=radius))
                                    
                                    elif action_type == "sharpen":
                                        img = img.filter(ImageFilter.SHARPEN)
                                    
                                    elif action_type == "brightness":
                                        factor = params.get("factor", 1.0)
                                        img = ImageEnhance.Brightness(img).enhance(factor)
                                    
                                    elif action_type == "contrast":
                                        factor = params.get("factor", 1.0)
                                        img = ImageEnhance.Contrast(img).enhance(factor)
                                    
                                    elif action_type == "rotate":
                                        angle = params.get("angle", 0)
                                        img = img.rotate(angle, expand=True)
                                    
                                    elif action_type == "flip_horizontal":
                                        img = img.transpose(Image.FLIP_LEFT_RIGHT)
                                    
                                    elif action_type == "flip_vertical":
                                        img = img.transpose(Image.FLIP_TOP_BOTTOM)
                                
                                # Save processed image
                                buffer = BytesIO()
                                if img.mode in ['RGBA', 'P']:
                                    img = img.convert('RGB')
                                
                                img.save(buffer, format="JPEG" if img.mode == 'RGB' else "PNG")
                                buffer.seek(0)
                                processed_zip.writestr(filename, buffer.getvalue())
                                
                        except Exception as e:
                            logger.error(f"Failed to process image {filename}: {e}")
                            continue
            
            return output_zip_path
            
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            raise