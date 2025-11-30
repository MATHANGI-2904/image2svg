# import vtracer
# import re
# import os
# import tempfile


# SVG_SIZE_LIMIT_KB = 700
# SVG_SIZE_LIMIT_BYTES = SVG_SIZE_LIMIT_KB * 1024

# def trace_image_to_svg(image_content: bytes) -> str:
#     """
#     Traces the content of a foreground-only image into a high-fidelity SVG string.
    
#     This function uses VTracer parameters tuned for accuracy to match the input image.
#     """
#     temp_input_path = None
#     temp_output_path = None
#     try:
#         # Save the cleaned image content to a temporary file for processing
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             temp_input_file.write(image_content)
#             temp_input_path = temp_input_file.name

#         temp_output_path = temp_input_path + ".svg"

#         # Trace with parameters tuned for high accuracy and detail preservation
#         # vtracer.convert_image_to_svg_py(
#         #     temp_input_path,
#         #     temp_output_path,
#         #     mode='spline',
#         #     # Very high precision to accurately capture the artistic strokes
#         #     path_precision=7,
#         #     color_precision=7,
#         #     # A low filter to preserve all but the tiniest artifacts
#         #     filter_speckle=8
#         # )

#         # with open(temp_output_path, "r", encoding='utf-8') as f:
#         #     svg_content = f.read()
        
#         # return svg_content

#         vtracer.convert_image_to_svg_py(
#             temp_input_path,
#             temp_output_path,
#             mode='spline',
#             # Path Precision: Reduced slightly to simplify paths without losing major details.
#             # This has the biggest impact on file size.
#             path_precision=5,
            
#             # Color Precision: Groups very similar colors, reducing the number of shapes.
#             color_precision=6,
            
#             # Filter Speckle: Increased to remove more small, noisy artifacts.
#             filter_speckle=16,
            
#             # Length Threshold: A powerful optimization that simplifies curves.
#             length_threshold=4.0
#         )

#         with open(temp_output_path, "r", encoding='utf-8') as f:
#             svg_content = f.read()

#         # --- VALIDATION: Enforce the 700kb file size limit ---
#         svg_size_bytes = len(svg_content.encode('utf-8'))
#         if svg_size_bytes > SVG_SIZE_LIMIT_BYTES:
#             # Raise a specific error if the file is too large.
#             raise ValueError(f"Generated SVG is too large ({svg_size_bytes / 1024:.0f}kb). Limit is {SVG_SIZE_LIMIT_KB}kb.")

#         return svg_content
#     finally:
#         # Clean up temporary files
#         if temp_input_path and os.path.exists(temp_input_path):
#             os.remove(temp_input_path)
#         if temp_output_path and os.path.exists(temp_output_path):
#             os.remove(temp_output_path)


# def add_dimensions_to_svg(svg_content: str, width: int, height: int) -> str:
#     """
#     Robustly injects width, height, and viewBox into an SVG string to ensure accurate scaling.
#     """
#     svg_tag_pattern = re.compile(r"<svg([^>]*)>")
#     match = svg_tag_pattern.search(svg_content)
#     if not match: return svg_content
#     existing_attributes = match.group(1)
#     attributes_to_remove = r'\s*(width|height|viewBox)="[^"]*"'
#     cleaned_attributes = re.sub(attributes_to_remove, '', existing_attributes, flags=re.IGNORECASE)
#     new_svg_tag = f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}"{cleaned_attributes}>'
#     return svg_content.replace(match.group(0), new_svg_tag, 1)


# import base64
# from PIL import Image
# import io

# # --- DEFINE THE FILE SIZE LIMIT ---
# SVG_SIZE_LIMIT_KB = 700
# SVG_SIZE_LIMIT_BYTES = SVG_SIZE_LIMIT_KB * 1024

# def create_photorealistic_svg(image_content: bytes, width: int, height: int) -> str:
#     """
#     Creates a high-quality, self-contained SVG by embedding an optimized PNG.
#     This is the best method for preserving the originality of photorealistic images.
#     """
#     # --- Step 1: Optimize the PNG for minimum size ---
#     # Open the image, which is already background-free
#     img = Image.open(io.BytesIO(image_content))
    
#     # Save to an in-memory buffer with optimization settings
#     buffer = io.BytesIO()
#     img.save(buffer, format="PNG", optimize=True, quality=85) # Quality can be adjusted
#     optimized_png_bytes = buffer.getvalue()

#     # --- Step 2: Encode the optimized image into Base64 ---
#     base64_image = base64.b64encode(optimized_png_bytes).decode("utf-8")
    
#     # --- Step 3: Construct the Hybrid SVG file ---
#     # This creates an SVG that contains the image data directly, making it portable.
#     svg_template = (
#         f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
#         'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
#         f'<image width="{width}" height="{height}" '
#         f'xlink:href="data:image/png;base64,{base64_image}" />'
#         '</svg>'
#     )
    
#     # --- Step 4: VALIDATION - Enforce the 700kb file size limit ---
#     svg_size_bytes = len(svg_template.encode('utf-8'))
#     if svg_size_bytes > SVG_SIZE_LIMIT_BYTES:
#         raise ValueError(f"Generated SVG is too large ({svg_size_bytes / 1024:.0f}kb). Limit is {SVG_SIZE_LIMIT_KB}kb.")
        
#     return svg_template

# import base64
# from PIL import Image
# import io

# # --- DEFINE THE FILE SIZE LIMIT ---
# SVG_SIZE_LIMIT_KB = 700
# SVG_SIZE_LIMIT_BYTES = SVG_SIZE_LIMIT_KB * 1024

# def create_photorealistic_svg(image_content: bytes, width: int, height: int) -> str:
#     """
#     Creates a high-quality, self-contained SVG by embedding an optimized PNG.
#     CRITICAL: Ignores passed width/height and uses ONLY the actual image dimensions
#     to prevent any skewing or aspect ratio issues.
#     """
#     # --- Step 1: ALWAYS use the actual image dimensions (ignore parameters) ---
#     img = Image.open(io.BytesIO(image_content))
#     actual_width, actual_height = img.size
    
#     # --- Step 2: Optimize the PNG for minimum size ---
#     buffer = io.BytesIO()
#     img.save(buffer, format="PNG", optimize=True, quality=85)
#     optimized_png_bytes = buffer.getvalue()

#     # --- Step 3: Encode the optimized image into Base64 ---
#     base64_image = base64.b64encode(optimized_png_bytes).decode("utf-8")
    
#     # --- Step 4: Construct SVG - ALL dimensions must match exactly ---
#     # NO preserveAspectRatio attribute - let it fill naturally since dimensions match
#     svg_template = (
#         f'<svg width="{actual_width}" height="{actual_height}" '
#         f'viewBox="0 0 {actual_width} {actual_height}" '
#         'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
#         f'<image x="0" y="0" width="{actual_width}" height="{actual_height}" '
#         f'xlink:href="data:image/png;base64,{base64_image}" />'
#         '</svg>'
#     )
    
#     # --- Step 5: VALIDATION - Enforce the 700kb file size limit ---
#     svg_size_bytes = len(svg_template.encode('utf-8'))
#     if svg_size_bytes > SVG_SIZE_LIMIT_BYTES:
#         raise ValueError(f"Generated SVG is too large ({svg_size_bytes / 1024:.0f}kb). Limit is {SVG_SIZE_LIMIT_KB}kb.")
        
#     return svg_template


import base64
from PIL import Image
import io

# --- DEFINE THE FILE SIZE LIMIT FOR PRODUCTION STABILITY ---
SVG_SIZE_LIMIT_KB = 700
SVG_SIZE_LIMIT_BYTES = SVG_SIZE_LIMIT_KB * 1024

def create_photorealistic_svg(image_content: bytes, width: int, height: int) -> str:
    """
    Creates a high-fidelity, production-ready SVG by embedding an optimized,
    background-free PNG. This is the definitive method for preserving the
    originality and quality of photorealistic images.

    1.  **Optimize PNG:** Compresses the foreground image to reduce file size
        while maintaining high quality.
    2.  **Base64 Encode:** Converts the optimized image into a text string that
        can be embedded directly into the SVG file.
    3.  **Construct SVG:** Builds a perfectly scaled SVG wrapper around the
        embedded image data.
    4.  **Validate Size:** Enforces the 700kb file size limit to prevent oversized
        and problematic output.

    Returns:
        A string containing the final, high-fidelity SVG.
    """
    # --- Step 1: Optimize the PNG for minimum size ---
    img = Image.open(io.BytesIO(image_content))
    
    # Save to an in-memory buffer with production-ready optimization settings
    buffer = io.BytesIO()
    img.save(buffer, format="PNG", optimize=True, quality=85)
    optimized_png_bytes = buffer.getvalue()

    # --- Step 2: Encode the optimized image into Base64 ---
    base64_image = base64.b64encode(optimized_png_bytes).decode("utf-8")
    
    # --- Step 3: Construct the Final SVG file ---
    # This creates a self-contained SVG that holds the image data directly.
    svg_template = (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'
        f'<image width="{width}" height="{height}" '
        f'xlink:href="data:image/png;base64,{base64_image}" />'
        '</svg>'
    )
    
    # --- Step 4: VALIDATION - Enforce the 700kb file size limit ---
    svg_size_bytes = len(svg_template.encode('utf-8'))
    if svg_size_bytes > SVG_SIZE_LIMIT_BYTES:
        raise ValueError(f"Generated SVG is too large ({svg_size_bytes / 1024:.0f}kb). Limit is {SVG_SIZE_LIMIT_KB}kb.")
        
    return svg_template