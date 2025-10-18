import os
import uuid
from typing import Optional
from fastapi import UploadFile, HTTPException
from PIL import Image
import aiofiles

from app.core.config import settings


async def save_uploaded_file(file: UploadFile, subfolder: str = "") -> str:
    """Save uploaded file and return the URL."""
    # Validate file size
    contents = await file.read()
    if len(contents) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File too large")
    
    # Reset file position
    await file.seek(0)
    
    # Validate file extension
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"File type {file_ext} not allowed. Allowed types: {settings.ALLOWED_IMAGE_EXTENSIONS}"
        )
    
    # Generate unique filename
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    
    # Create directory if it doesn't exist
    upload_dir = os.path.join(settings.UPLOAD_DIR, subfolder)
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, unique_filename)
    
    try:
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(contents)
        
        # Optimize image if it's an image file
        await optimize_image(file_path)
        
        # Return URL path
        return f"/uploads/{subfolder}/{unique_filename}"
    
    except Exception as e:
        # Clean up file if something went wrong
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")


async def optimize_image(file_path: str, max_width: int = 1200, max_height: int = 800, quality: int = 85):
    """Optimize image by resizing and compressing."""
    try:
        with Image.open(file_path) as img:
            # Convert RGBA to RGB if necessary
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            
            # Resize if too large
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Save with optimization
            img.save(file_path, "JPEG", quality=quality, optimize=True)
    
    except Exception as e:
        # If optimization fails, keep the original file
        print(f"Failed to optimize image {file_path}: {str(e)}")


def delete_file(file_path: str) -> bool:
    """Delete a file and return success status."""
    try:
        full_path = os.path.join(settings.UPLOAD_DIR, file_path.lstrip("/uploads/"))
        if os.path.exists(full_path):
            os.remove(full_path)
            return True
        return False
    except Exception:
        return False
