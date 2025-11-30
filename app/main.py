# # from fastapi import FastAPI, File, UploadFile
# # from fastapi.responses import FileResponse
# # import tempfile
# # import shutil
# # from .vtracer_wrapper import vtracer_convert

# # app = FastAPI()

# # @app.post("/image-to-svg")
# # async def image_to_svg(file: UploadFile = File(...)):
# #     with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as tmp_in:
# #         shutil.copyfileobj(file.file, tmp_in)
# #         tmp_in_path = tmp_in.name
# #     tmp_out = tempfile.NamedTemporaryFile(delete=False, suffix='.svg')
# #     tmp_out.close()
# #     svg_path = tmp_out.name

# #     try:
# #         vtracer_convert(tmp_in_path, svg_path)
# #         return FileResponse(svg_path, media_type="image/svg+xml", filename="output.svg")
# #     finally:
# #         # Clean up files after response
# #         if os.path.exists(tmp_in_path):
# #             os.remove(tmp_in_path)
# #         # Defer deletion of output to client download; use background task for prod


# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os

# app = FastAPI(
#     title="Image to SVG Converter API",
#     description="A simple API to convert raster images to SVG using vtracer.",
#     version="1.0.0",
# )

# @app.post("/convert-to-svg/",
#           summary="Convert an image to SVG",
#           description="Upload an image file (PNG, JPG, etc.) to convert it into an SVG.",
#           tags=["Converter"])
# async def convert_image_to_svg(file: UploadFile = File(...)):
#     """
#     Converts an uploaded image file to an SVG.

#     - **file**: The image file to be converted.
#     """
#     # Validate the file type
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     try:
#         # Create a temporary file to store the uploaded image
#         with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_input_file:
#             # Write the uploaded file content to the temporary file
#             content = await file.read()
#             temp_input_file.write(content)
#             temp_input_path = temp_input_file.name

#         # Define a temporary path for the output SVG
#         temp_output_path = temp_input_path + ".svg"

#         # Use vtracer to perform the conversion
#         vtracer.convert_image_to_svg_py(temp_input_path, temp_output_path)

#         # Read the content of the generated SVG file
#         with open(temp_output_path, "r") as f:
#             svg_content = f.read()

#         # Clean up the temporary files
#         os.remove(temp_input_path)
#         os.remove(temp_output_path)

#         # Return the SVG content as a response
#         return Response(content=svg_content, media_type="image/svg+xml", headers={
#             "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}.svg\""
#         })

#     except Exception as e:
#         # If any error occurs, return a 500 server error
#         raise HTTPException(status_code=500, detail=f"An error occurred during conversion: {str(e)}")

# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Image to SVG Converter API. Go to /docs to see the API documentation."}

# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os
# from PIL import Image
# import io

# app = FastAPI(
#     title="Advanced Image to SVG Converter API",
#     description="An API to convert images with complex/noisy backgrounds into clean SVGs.",
#     version="1.2.0",
# )

# @app.post("/convert-to-svg/",
#           summary="Convert image and remove complex background",
#           description="Upload an image. This endpoint is optimized to remove noisy, speckled backgrounds and extract the main foreground elements into a clean SVG.",
#           tags=["Converter"])
# async def convert_image_to_svg(file: UploadFile = File(...)):
#     """
#     Converts an uploaded image to SVG, specifically designed to handle
#     and remove noisy, speckled backgrounds.
#     """
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     temp_input_path = None
#     temp_output_path = None

#     try:
#         content = await file.read()

#         # --- Step 1: Pre-process the image to make the white areas transparent ---
#         image = Image.open(io.BytesIO(content)).convert("RGBA")
#         pixel_data = image.load()
#         width, height = image.size
        
#         # We will make any pixel that is very close to pure white transparent.
#         for y in range(height):
#             for x in range(width):
#                 r, g, b, a = pixel_data[x, y]
#                 # Check if the pixel is white (with a small tolerance)
#                 if r > 240 and g > 240 and b > 240:
#                     pixel_data[x, y] = (r, g, b, 0)  # Set alpha to 0 (transparent)

#         # Save this intermediate image to a temporary file. It now has a transparent
#         # background but still contains the black speckles.
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             image.save(temp_input_file, format="PNG")
#             temp_input_path = temp_input_file.name

#         # --- Step 2: Use VTracer with aggressive speckle filtering ---
#         temp_output_path = temp_input_path + ".svg"
        
#         vtracer.convert_image_to_svg_py(
#             temp_input_path,
#             temp_output_path,
#             colormode='color',
#             # CRUCIAL: A high filter_speckle value removes all the small black
#             # dots from the background, leaving only the large central shape.
#             filter_speckle=60,
            
#             # These parameters ensure the lines of the arrows and circle are sharp.
#             color_precision=7,
#             corner_threshold=60,
#             path_precision=4
#         )

#         # Read the final, clean SVG content
#         with open(temp_output_path, "r") as f:
#             svg_content = f.read()

#         return Response(
#             content=svg_content,
#             media_type="image/svg+xml",
#             headers={
#                 "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_clean.svg\""
#             }
#         )

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An error occurred during conversion: {str(e)}")
    
#     finally:
#         # --- Step 3: Clean up all temporary files ---
#         if temp_input_path and os.path.exists(temp_input_path):
#             os.remove(temp_input_path)
#         if temp_output_path and os.path.exists(temp_output_path):
#             os.remove(temp_output_path)


# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Advanced Image to SVG Converter. Go to /docs for usage."}


# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os
# from PIL import Image
# import io
# import re

# app = FastAPI(
#     title="Professional Image to SVG Converter API",
#     description="Converts images to clean, background-free SVGs that perfectly match the original image's dimensions.",
#     version="3.0.0",
# )

# def add_dimensions_to_svg(svg_content: str, width: int, height: int) -> str:
#     """
#     Injects width, height, and viewBox attributes into an SVG string.
#     This ensures the SVG has the exact same dimensions as the original image.
#     """
#     # Use regex to find the opening <svg> tag, accommodating existing attributes.
#     # This is more robust than simple string replacement.
#     svg_tag_pattern = re.compile(r"<svg([^>]*)>")
#     match = svg_tag_pattern.search(svg_content)
    
#     if not match:
#         return svg_content # Should not happen with valid SVG

#     existing_attributes = match.group(1)
    
#     # Construct the new svg tag with precise dimensions
#     new_svg_tag = (
#         f'<svg width="{width}" height="{height}" '
#         f'viewBox="0 0 {width} {height}"{existing_attributes}>'
#     )
    
#     # Replace the old tag with the new, dimension-aware tag
#     return svg_content.replace(match.group(0), new_svg_tag, 1)


# @app.post("/convert-to-clean-scaled-svg/",
#           summary="Convert image to a clean, perfectly scaled SVG",
#           description="Removes the background, creates clean vector shapes, and ensures the output SVG has the exact same dimensions as the input image.",
#           tags=["Professional Converter"])
# async def convert_image_to_clean_scaled_svg(file: UploadFile = File(...)):
#     """
#     A multi-step process for a professional-grade SVG conversion:
#     1.  Measures input image dimensions.
#     2.  Removes background (assumes background is the color of the top-left pixel).
#     3.  Traces the foreground into clean vector paths.
#     4.  Rewrites the SVG tag to enforce original dimensions.
#     """
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     temp_input_path = None
#     temp_output_path = None

#     try:
#         content = await file.read()

#         # --- Step 1: Measure Image Dimensions and Prepare for Processing ---
#         image = Image.open(io.BytesIO(content)).convert("RGBA")
#         original_width, original_height = image.size

#         # --- Step 2: Remove the Background ---
#         pixel_data = image.load()
#         bg_color = pixel_data[0, 0] # Heuristic: Background is the color at (0,0)
        
#         for y in range(original_height):
#             for x in range(original_width):
#                 if pixel_data[x, y] == bg_color:
#                     pixel_data[x, y] = (0, 0, 0, 0) # Make background transparent

#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             image.save(temp_input_file, format="PNG")
#             temp_input_path = temp_input_file.name

#         # --- Step 3: Trace with Parameters for Clean Shapes ---
#         temp_output_path = temp_input_path + ".svg"
        
#         vtracer.convert_image_to_svg_py(
#             temp_input_path,
#             temp_output_path,
#             mode='spline',        # Use splines for smooth, clean curves
#             colormode='color',
#             filter_speckle=4,     # Removes small noise but keeps important shapes
#             color_precision=6,
#             corner_threshold=60,
#             path_precision=3      # Good balance of detail and smoothness
#         )

#         with open(temp_output_path, "r", encoding='utf-8') as f:
#             svg_content = f.read()

#         # --- Step 4: Post-process SVG to Enforce Perfect Scale ---
#         final_svg_content = add_dimensions_to_svg(svg_content, original_width, original_height)

#         return Response(
#             content=final_svg_content,
#             media_type="image/svg+xml",
#             headers={
#                 "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_scaled.svg\""
#             }
#         )

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An error occurred during conversion: {str(e)}")
    
#     finally:
#         # Clean up temporary files
#         if temp_input_path and os.path.exists(temp_input_path):
#             os.remove(temp_input_path)
#         if temp_output_path and os.path.exists(temp_output_path):
#             os.remove(temp_output_path)


# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Professional SVG Converter. Go to /docs for usage."}

# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os
# from PIL import Image
# import io
# import re

# app = FastAPI(
#     title="Foreground-Only SVG Converter API",
#     description="A specialized API to remove an image's background and convert only the foreground to a perfectly scaled SVG.",
#     version="4.0.1", # Version updated to reflect the bug fix
# )

# def add_dimensions_to_svg(svg_content: str, width: int, height: int) -> str:
#     """
#     Robustly injects width, height, and viewBox into an SVG string.
#     It first removes any existing dimension attributes to prevent the
#     'Attribute redefined' error.
#     """
#     svg_tag_pattern = re.compile(r"<svg([^>]*)>")
#     match = svg_tag_pattern.search(svg_content)
    
#     if not match:
#         return svg_content

#     existing_attributes = match.group(1)
    
#     attributes_to_remove = r'\s*(width|height|viewBox)="[^"]*"'
#     cleaned_attributes = re.sub(attributes_to_remove, '', existing_attributes, flags=re.IGNORECASE)

#     new_svg_tag = (
#         f'<svg width="{width}" height="{height}" '
#         f'viewBox="0 0 {width} {height}"{cleaned_attributes}>'
#     )
    
#     return svg_content.replace(match.group(0), new_svg_tag, 1)


# @app.post("/convert-foreground-to-svg/",
#           summary="Remove background and convert foreground to a scaled SVG",
#           description="This endpoint isolates the foreground of an image, discards the background completely, and converts only the foreground into an SVG that matches the original image's dimensions.",
#           tags=["Foreground Converter"])
# async def convert_foreground_to_svg(file: UploadFile = File(...)):
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     temp_input_path = None
#     temp_output_path = None

#     try:
#         content = await file.read()
#         image = Image.open(io.BytesIO(content)).convert("RGBA")

#         original_width, original_height = image.size

#         pixel_data = image.load()
#         bg_color = pixel_data[0, 0]
#         for y in range(original_height):
#             for x in range(original_width):
#                 if pixel_data[x, y] == bg_color:
#                     pixel_data[x, y] = (0, 0, 0, 0)

#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             image.save(temp_input_file, format="PNG")
#             temp_input_path = temp_input_file.name

#         temp_output_path = temp_input_path + ".svg"
#         vtracer.convert_image_to_svg_py(
#             temp_input_path, temp_output_path,
#             mode='spline', colormode='color', filter_speckle=4,
#             color_precision=6, corner_threshold=60, path_precision=3
#         )

#         with open(temp_output_path, "r", encoding='utf-8') as f:
#             svg_content = f.read()

#         final_svg_content = add_dimensions_to_svg(svg_content, original_width, original_height)

#         return Response(
#             content=final_svg_content,
#             media_type="image/svg+xml",
#             headers={
#                 # --- THIS IS THE FIXED LINE ---
#                 # Changed os.splitext to os.path.splitext
#                 "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_foreground.svg\""
#             }
#         )

#     except Exception as e:
#         # This will no longer be triggered by the splitext error.
#         raise HTTPException(status_code=500, detail=f"An error occurred during conversion: {str(e)}")
    
#     finally:
#         if temp_input_path and os.path.exists(temp_input_path):
#             os.remove(temp_input_path)
#         if temp_output_path and os.path.exists(temp_output_path):
#             os.remove(temp_output_path)

# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Foreground-Only SVG Converter. Go to /docs for usage."}


# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os
# from PIL import Image
# import io
# import re

# app = FastAPI(
#     title="Master Image to SVG Converter API",
#     description="Provides a master endpoint for converting complex illustrations with noisy backgrounds into clean, perfectly scaled SVGs.",
#     version="6.0.0",
# )

# def add_dimensions_to_svg(svg_content: str, width: int, height: int) -> str:
#     """
#     Robustly injects width, height, and viewBox into an SVG string,
#     removing any existing dimension attributes to prevent errors.
#     """
#     svg_tag_pattern = re.compile(r"<svg([^>]*)>")
#     match = svg_tag_pattern.search(svg_content)
    
#     if not match:
#         return svg_content

#     existing_attributes = match.group(1)
    
#     attributes_to_remove = r'\s*(width|height|viewBox)="[^"]*"'
#     cleaned_attributes = re.sub(attributes_to_remove, '', existing_attributes, flags=re.IGNORECASE)

#     new_svg_tag = (
#         f'<svg width="{width}" height="{height}" '
#         f'viewBox="0 0 {width} {height}"{cleaned_attributes}>'
#     )
    
#     return svg_content.replace(match.group(0), new_svg_tag, 1)


# @app.post("/convert-illustration-to-svg/",
#           summary="Convert complex illustration (removes noisy background)",
#           description="The master endpoint. Designed to remove complex, noisy backgrounds (like speckles) and clearly trace the detailed foreground illustration, ensuring perfect scaling.",
#           tags=["Master Converter"])
# async def convert_illustration_to_svg(file: UploadFile = File(...)):
#     """
#     The complete pipeline for converting a complex illustration:
#     1.  Measures dimensions.
#     2.  Removes noisy background by making black and white pixels transparent.
#     3.  Traces the isolated foreground with parameters tuned for illustrative detail.
#     4.  Rewrites the SVG tag to enforce original dimensions perfectly.
#     """
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     temp_input_path = None
#     temp_output_path = None

#     try:
#         content = await file.read()

#         # --- Step 1: Measure Image Dimensions ---
#         image = Image.open(io.BytesIO(content)).convert("RGBA")
#         original_width, original_height = image.size

#         # --- Step 2: Advanced Background Removal ---
#         # This is the key: we identify both black and white pixels as background and
#         # make them transparent, isolating the grey tones of the bed.
#         pixel_data = image.load()
#         for y in range(original_height):
#             for x in range(original_width):
#                 r, g, b, a = pixel_data[x, y]
#                 # Check for white-ish colors
#                 is_white = r > 230 and g > 230 and b > 230
#                 # Check for black-ish colors
#                 is_black = r < 25 and g < 25 and b < 25
                
#                 if is_white or is_black:
#                     pixel_data[x, y] = (0, 0, 0, 0) # Make background pixel transparent

#         # Save a temporary PNG of ONLY the bed on a transparent canvas.
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             image.save(temp_input_file, format="PNG")
#             temp_input_path = temp_input_file.name

#         # --- Step 3: Trace with Parameters Tuned for Illustration ---
#         temp_output_path = temp_input_path + ".svg"
        
#         vtracer.convert_image_to_svg_py(
#             temp_input_path,
#             temp_output_path,
#             mode='spline',        # Use splines for the smooth, illustrative shapes.
            
#             # High path precision is crucial for capturing the details in the blanket folds.
#             path_precision=6,
            
#             # High color precision to distinguish between all the shades of grey.
#             color_precision=7,
            
#             # A small filter to clean up any tiny leftover artifacts without harming the main image.
#             filter_speckle=16
#         )

#         with open(temp_output_path, "r", encoding='utf-8') as f:
#             svg_content = f.read()

#         # --- Step 4: Enforce Perfect Scale and Prevent Errors ---
#         final_svg_content = add_dimensions_to_svg(svg_content, original_width, original_height)

#         return Response(
#             content=final_svg_content,
#             media_type="image/svg+xml",
#             headers={
#                 "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_clean.svg\""
#             }
#         )

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An error occurred during conversion: {str(e)}")
    
#     finally:
#         # Clean up all temporary files
#         if temp_input_path and os.path.exists(temp_input_path):
#             os.remove(temp_input_path)
#         if temp_output_path and os.path.exists(temp_output_path):
#             os.remove(temp_output_path)


# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Master SVG Converter. Go to /docs for usage."}

# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os
# from PIL import Image
# import io
# import re

# app = FastAPI(
#     title="Definitive Image to SVG Converter",
#     description="Removes solid backgrounds, clearly traces the foreground illustration, and perfectly scales the output SVG to match the original image dimensions.",
#     version="7.0.0",
# )

# def add_dimensions_to_svg(svg_content: str, width: int, height: int) -> str:
#     """
#     Robustly injects width, height, and viewBox into an SVG string.
#     It first removes any existing dimension attributes to prevent errors.
#     """
#     svg_tag_pattern = re.compile(r"<svg([^>]*)>")
#     match = svg_tag_pattern.search(svg_content)
    
#     if not match:
#         return svg_content

#     existing_attributes = match.group(1)
    
#     attributes_to_remove = r'\s*(width|height|viewBox)="[^"]*"'
#     cleaned_attributes = re.sub(attributes_to_remove, '', existing_attributes, flags=re.IGNORECASE)

#     new_svg_tag = (
#         f'<svg width="{width}" height="{height}" '
#         f'viewBox="0 0 {width} {height}"{cleaned_attributes}>'
#     )
    
#     return svg_content.replace(match.group(0), new_svg_tag, 1)


# @app.post("/convert-image-with-background-removal/",
#           summary="Extracts foreground, removes background, and scales SVG",
#           description="Upload an image with a solid background. The endpoint will remove the background, trace only the foreground object, and scale the final SVG to the exact dimensions of the original image.",
#           tags=["Master Converter"])
# async def convert_illustration_to_svg(file: UploadFile = File(...)):
#     """
#     The complete pipeline for a professional conversion:
#     1.  Measures original image dimensions for accurate scaling.
#     2.  Removes the solid background by making it transparent.
#     3.  Traces the isolated foreground with settings tuned for illustrative detail.
#     4.  Rewrites the SVG tag to enforce original dimensions perfectly.
#     """
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     temp_input_path = None
#     temp_output_path = None

#     try:
#         content = await file.read()

#         # --- REQUIREMENT: Take the accurate scale of the image alone ---
#         # Step 1: Open the image and get its exact original dimensions.
#         image = Image.open(io.BytesIO(content)).convert("RGBA")
#         original_width, original_height = image.size

#         # --- REQUIREMENT: Make background as white or remove ---
#         # Step 2: Remove the background by making it transparent.
#         # This is the most effective method as it cleanly discards the background.
#         pixel_data = image.load()
#         # The code assumes the color of the top-left pixel (0,0) is the background.
#         bg_color = pixel_data[0, 0]
        
#         for y in range(original_height):
#             for x in range(original_width):
#                 if pixel_data[x, y] == bg_color:
#                     pixel_data[x, y] = (0, 0, 0, 0) # Make the background pixel transparent

#         # Save a temporary PNG of ONLY the foreground (the bed) on a transparent canvas.
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             image.save(temp_input_file, format="PNG")
#             temp_input_path = temp_input_file.name

#         # --- REQUIREMENT: Extract only image ---
#         # Step 3: Trace the temporary PNG. Since the background is now transparent,
#         # vtracer will only process and convert the visible foreground (the bed).
#         temp_output_path = temp_input_path + ".svg"
        
#         vtracer.convert_image_to_svg_py(
#             temp_input_path,
#             temp_output_path,
#             mode='spline',
#             path_precision=6, # High precision for the detailed blanket folds.
#             color_precision=7, # High precision for the different shades of grey.
#             filter_speckle=16  # Cleans up any tiny, unwanted artifacts.
#         )

#         with open(temp_output_path, "r", encoding='utf-8') as f:
#             svg_content = f.read()

#         # --- REQUIREMENT: Take the accurate scale (Final Implementation) ---
#         # Step 4: Post-process the SVG to enforce the original dimensions.
#         final_svg_content = add_dimensions_to_svg(svg_content, original_width, original_height)

#         return Response(
#             content=final_svg_content,
#             media_type="image/svg+xml",
#             headers={
#                 "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_extracted.svg\""
#             }
#         )

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An error occurred during conversion: {str(e)}")
    
#     finally:
#         # Clean up all temporary files
#         if temp_input_path and os.path.exists(temp_input_path):
#             os.remove(temp_input_path)
#         if temp_output_path and os.path.exists(temp_output_path):
#             os.remove(temp_output_path)


# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Definitive SVG Converter. Go to /docs for usage."}

# import vtracer
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import tempfile
# import os
# from PIL import Image
# import io
# import re
# import rembg

# app = FastAPI(
#     title="Edge-Preserving AI SVG Converter",
#     description="Uses a two-pass method to correctly detect and preserve asset edges, remove the background, and create a high-fidelity SVG.",
#     version="11.0.0",
# )

# # --- NEW FUNCTION: DETECTS AND PRESERVES EDGES CORRECTLY ---
# def extract_foreground_with_edges_preserved(image_content: bytes) -> (bytes, int, int):
#     """
#     A robust two-pass method to correctly extract a foreground and its edges.

#     1. Pass 1 (AI): Use 'rembg' to get the main body of the asset, even if edges are damaged.
#     2. Pass 2 (Edge Detection): Extract only the dark, sketchy outlines from the original image.
#     3. Composite: Layer the detected edges on top of the AI-extracted body to reconstruct the perfect foreground.
#     """
#     # --- Get original image and dimensions ---
#     original_image = Image.open(io.BytesIO(image_content)).convert("RGBA")
#     original_width, original_height = original_image.size

#     # --- Pass 1: AI Foreground Extraction ---
#     # This gets the main colors of the bed, but might damage the black outline.
#     rembg_result_content = rembg.remove(image_content)
#     rembg_image = Image.open(io.BytesIO(rembg_result_content)).convert("RGBA")

#     # --- Pass 2: Correct Edge Detection ---
#     # Create a new transparent canvas to draw only the detected edges onto.
#     edge_image = Image.new("RGBA", (original_width, original_height), (0, 0, 0, 0))
#     original_pixels = original_image.load()
#     edge_pixels = edge_image.load()

#     # Iterate through every pixel of the original image
#     for y in range(original_height):
#         for x in range(original_width):
#             r, g, b, a = original_pixels[x, y]
#             # If a pixel is very dark (part of the sketchy outline), we keep it.
#             if r < 35 and g < 35 and b < 35 and a > 200:
#                 edge_pixels[x, y] = original_pixels[x, y]

#     # --- Final Composite: Reconstruct the perfect image ---
#     # Start with the main body extracted by the AI.
#     final_image = rembg_image
#     # Layer the correctly detected edges on top. This fixes any parts the AI removed by mistake.
#     final_image.paste(edge_image, (0, 0), edge_image)

#     # Convert the final, perfect foreground image to bytes
#     output_buffer = io.BytesIO()
#     final_image.save(output_buffer, format="PNG")
    
#     return output_buffer.getvalue(), original_width, original_height


# def add_dimensions_to_svg(svg_content: str, width: int, height: int) -> str:
#     """Robustly injects width, height, and viewBox into an SVG string."""
#     svg_tag_pattern = re.compile(r"<svg([^>]*)>")
#     match = svg_tag_pattern.search(svg_content)
#     if not match: return svg_content
#     existing_attributes = match.group(1)
#     attributes_to_remove = r'\s*(width|height|viewBox)="[^"]*"'
#     cleaned_attributes = re.sub(attributes_to_remove, '', existing_attributes, flags=re.IGNORECASE)
#     new_svg_tag = f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}"{cleaned_attributes}>'
#     return svg_content.replace(match.group(0), new_svg_tag, 1)


# @app.post("/convert-with-edge-preservation/",
#           summary="Preserves asset edges, removes background, creates clear SVG",
#           description="The definitive method for artistic assets. Uses a two-pass technique to guarantee the preservation of outlines and shadows.",
#           tags=["Edge-Preserving Converter"])
# async def convert_with_edge_preservation(file: UploadFile = File(...)):
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     temp_input_path = None
#     temp_output_path = None

#     try:
#         original_content = await file.read()

#         # Step 1: Extract the foreground using the new, edge-preserving function
#         foreground_content, original_width, original_height = extract_foreground_with_edges_preserved(original_content)

#         # Step 2: Prepare the perfect foreground image for tracing
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as temp_input_file:
#             temp_input_file.write(foreground_content)
#             temp_input_path = temp_input_file.name

#         # Step 3: Trace the high-fidelity foreground into a clear SVG
#         temp_output_path = temp_input_path + ".svg"
#         vtracer.convert_image_to_svg_py(
#             temp_input_path, temp_output_path, mode='spline',
#             path_precision=6, color_precision=7, filter_speckle=16
#         )

#         with open(temp_output_path, "r", encoding='utf-8') as f:
#             svg_content = f.read()

#         # Step 4: Enforce accurate scale
#         final_svg_content = add_dimensions_to_svg(svg_content, original_width, original_height)

#         return Response(
#             content=final_svg_content,
#             media_type="image/svg+xml",
#             headers={ "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_preserved.svg\"" }
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
#     finally:
#         if temp_input_path: os.remove(temp_input_path)
#         if temp_output_path: os.remove(temp_output_path)

# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Edge-Preserving AI SVG Converter. Go to /docs for usage."}

# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import os

# # Import the logic from our separated modules
# from .bg_remover import extract_foreground_with_edges_preserved
# from .vectorizer import trace_image_to_svg, add_dimensions_to_svg

# app = FastAPI(
#     title="Accurate SVG Converter API (Refactored)",
#     description="A professional, multi-module API to create highly accurate, background-free, and perfectly scaled SVGs.",
#     version="13.0.0",
# )

# @app.post("/convert-to-accurate-svg/",
#           summary="Creates a highly accurate, background-free, scaled SVG",
#           description="Orchestrates background removal and vectorization modules to produce a final, high-fidelity SVG.",
#           tags=["Master Converter"])
# async def convert_to_accurate_svg(file: UploadFile = File(...)):
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     try:
#         original_content = await file.read()

#         # Step 1: Call the background remover module
#         foreground_content, width, height = extract_foreground_with_edges_preserved(original_content)

#         # Step 2: Call the vectorizer module to trace the clean image
#         svg_content = trace_image_to_svg(foreground_content)

#         # Step 3: Call the scaler function from the vectorizer module
#         final_svg = add_dimensions_to_svg(svg_content, width, height)

#         return Response(
#             content=final_svg,
#             media_type="image/svg+xml",
#             headers={ "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_accurate.svg\"" }
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")

# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "Welcome to the Accurate SVG Converter API. Go to /docs for usage."}


# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import Response
# import os

# # Import the logic from our separated modules
# from .bg_remover import extract_foreground
# from .vectorizer import create_photorealistic_svg

# app = FastAPI(
#     title="Photorealistic SVG Converter API",
#     description="Creates high-originality, production-ready SVGs by embedding optimized, background-free images. Enforces a 700kb file size limit.",
#     version="14.0.0",
# )

# @app.post("/convert-to-photorealistic-svg/",
#           summary="Creates a high-originality SVG under 700kb",
#           description="The definitive method for photorealistic assets. Removes the background, optimizes the image, and embeds it in a perfectly scaled SVG.",
#           tags=["Production Converter"])
# async def convert_to_photorealistic_svg(file: UploadFile = File(...)):
#     if not file.content_type.startswith("image/"):
#         raise HTTPException(status_code=400, detail="File provided is not an image.")

#     try:
#         original_content = await file.read()

#         # Step 1: Call the background remover to isolate the asset
#         foreground_content, width, height = extract_foreground(original_content)
        
#         # Step 2: Call the new vectorizer to create the high-originality SVG
#         final_svg = create_photorealistic_svg(foreground_content, width, height)

#         return Response(
#             content=final_svg,
#             media_type="image/svg+xml",
#             headers={ "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_photorealistic.svg\"" }
#         )
#     except ValueError as e:
#         # Catch the file size error from the vectorizer
#         raise HTTPException(status_code=413, detail=str(e))
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")

# @app.get("/", include_in_schema=False)
# async def root():
#     return {"message": "SVG Converter API. Go to /docs for usage."}




from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response
import os

# Import the logic from our separated and finalized modules
from .bg_remover import extract_foreground
from .vectorizer import create_photorealistic_svg

app = FastAPI(
    title="Photorealistic SVG Converter API",
    description="Creates high-originality, production-ready SVGs by embedding optimized, background-free images. Enforces a 700kb file size limit.",
    version="14.0.0",
)

@app.post("/convert-to-photorealistic-svg/",
          summary="Creates a high-originality SVG under 700kb",
          description="The definitive method for photorealistic assets. Removes the background, optimizes the image, and embeds it in a perfectly scaled SVG.",
          tags=["Production Converter"])
async def convert_to_photorealistic_svg(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File provided is not an image.")

    try:
        original_content = await file.read()

        # Step 1: Call the background remover to isolate and crop the asset
        foreground_content, width, height = extract_foreground(original_content)
        
        # Step 2: Call the new vectorizer to create the high-originality SVG
        final_svg = create_photorealistic_svg(foreground_content, width, height)

        return Response(
            content=final_svg,
            media_type="image/svg+xml",
            headers={ "Content-Disposition": f"attachment; filename=\"{os.path.splitext(file.filename)[0]}_photorealistic.svg\"" }
        )
    except ValueError as e:
        # Catch the file size error from the vectorizer and return a clear error.
        raise HTTPException(status_code=413, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {str(e)}")

@app.get("/", include_in_schema=False)
async def root():
    return {"message": "SVG Converter API. Go to /docs for usage."}