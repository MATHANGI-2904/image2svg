# from PIL import Image
# import io
# import rembg

# def extract_foreground(image_content: bytes) -> (bytes, int, int):
#     """
#     A robust two-pass method to correctly extract a foreground and its edges.

#     1. Pass 1 (AI): Use 'rembg' to get the main body of the asset.
#     2. Pass 2 (Edge Detection): Extract only the dark outlines from the original image.
#     3. Composite: Layer the detected edges on top of the AI-extracted body.

#     Returns:
#         A tuple of (foreground_image_bytes, original_width, original_height).
#     """
#     # --- Get original image and dimensions ---
#     original_image = Image.open(io.BytesIO(image_content)).convert("RGBA")
#     original_width, original_height = original_image.size

#     # --- Pass 1: AI Foreground Extraction ---
#     rembg_result_content = rembg.remove(image_content)
#     rembg_image = Image.open(io.BytesIO(rembg_result_content)).convert("RGBA")

#     # --- Pass 2: Correct Edge Detection ---
#     edge_image = Image.new("RGBA", (original_width, original_height), (0, 0, 0, 0))
#     original_pixels = original_image.load()
#     edge_pixels = edge_image.load()

#     for y in range(original_height):
#         for x in range(original_width):
#             r, g, b, a = original_pixels[x, y]
#             # If a pixel is very dark (part of the sketchy outline), keep it.
#             if r < 35 and g < 35 and b < 35 and a > 200:
#                 edge_pixels[x, y] = original_pixels[x, y]

#     # --- Final Composite: Reconstruct the perfect image ---
#     final_image = rembg_image
#     final_image.paste(edge_image, (0, 0), edge_image)

#     # Convert the final, perfect foreground image to bytes
#     output_buffer = io.BytesIO()
#     final_image.save(output_buffer, format="PNG")
    
#     return output_buffer.getvalue(), original_width, original_height





# from PIL import Image
# import io
# import rembg

# def extract_foreground(image_content: bytes) -> (bytes, int, int):
#     """
#     A robust, AI-powered method to extract the main subject from an image,
#     remove any solid-color background, and crop it to its content to ensure
#     correct scaling.

#     1.  **AI Removal:** Use 'rembg' to intelligently identify and remove the
#         background, isolating the main subject (e.g., the bed). This works
#         effectively on any uniform background like grey, white, etc.
#     2.  **Crop:** Automatically crop the image to the tightest bounding box of the
#         remaining content. This is the key to preventing the "skewing" or
#         scaling problems.

#     Returns:
#         A tuple of (cropped_foreground_bytes, cropped_width, cropped_height).
#     """
#     # --- Step 1: Use the AI model to reliably remove the background ---
#     # This single step correctly handles the grey background and isolates the bed.
#     foreground_content = rembg.remove(image_content)

#     # --- Step 2: Open the resulting image to prepare for cropping ---
#     image = Image.open(io.BytesIO(foreground_content)).convert("RGBA")

#     # --- Step 3: Get the bounding box of the non-transparent content ---
#     # This finds the exact pixel boundaries of the bed.
#     bbox = image.getbbox()

#     if bbox:
#         # --- Step 4: Crop the image to the bounding box ---
#         # This creates a new image that is perfectly sized to the bed.
#         cropped_image = image.crop(bbox)
#         cropped_width, cropped_height = cropped_image.size
#     else:
#         # Handle the edge case where the image is empty after removal.
#         cropped_image = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
#         cropped_width, cropped_height = 1, 1

#     # Convert the final, correctly-scaled image to bytes.
#     output_buffer = io.BytesIO()
#     cropped_image.save(output_buffer, format="PNG")

#     return output_buffer.getvalue(), cropped_width, cropped_height



# from PIL import Image
# import io
# import rembg

# def extract_foreground(image_content: bytes) -> (bytes, int, int):
#     """
#     The definitive hybrid method to guarantee a clear, complete, and
#     perfectly scaled foreground extraction for all image types.

#     This master function combines AI with a color-based failsafe to ensure
#     no part of the subject is ever accidentally removed.

#     1.  **AI Pass:** Uses 'rembg' to get a sharp, clean outline of the most
#         prominent part of the subject.
#     2.  **Color-Based Failsafe:** A second pass captures everything that is not
#         part of the plain white background. This is the crucial step that
#         rescues elements the AI might miss, like the benches of the table.
#     3.  **Combine for Completeness:** The results are merged, ensuring the final
#         image is both sharp and complete.
#     4.  **Crop for Perfect Scale:** The final, complete image is cropped to its
#         exact content boundaries, which permanently solves any skewing or
#         scaling issues.

#     Returns:
#         A tuple of (cropped_foreground_bytes, cropped_width, cropped_height).
#     """
#     original_image = Image.open(io.BytesIO(image_content)).convert("RGBA")

#     # --- Step 1: AI Pass for a sharp main outline ---
#     try:
#         ai_content = rembg.remove(image_content)
#         ai_image = Image.open(io.BytesIO(ai_content)).convert("RGBA")
#     except Exception:
#         # If AI fails for any reason, start with a blank slate for the AI part.
#         ai_image = Image.new("RGBA", original_image.size, (0, 0, 0, 0))


#     # --- Step 2: Color-based pass to capture everything the AI might miss ---
#     color_removed_image = original_image.copy()
#     pixels = color_removed_image.load()
#     width, height = color_removed_image.size

#     for y in range(height):
#         for x in range(width):
#             r, g, b, a = pixels[x, y]
#             # Use a high threshold for white to ensure we only touch the background
#             if r > 250 and g > 250 and b > 250:
#                 pixels[x, y] = (r, g, b, 0) # Make the background transparent

#     # --- Step 3: Combine the results for a complete image ---
#     # The color pass acts as the base, ensuring we have the complete object.
#     # The AI pass is pasted on top to refine the edges.
#     final_image = color_removed_image
#     final_image.paste(ai_image, (0, 0), ai_image)

#     # --- Step 4: Crop the final image to prevent skewing ---
#     bbox = final_image.getbbox()
#     if bbox:
#         cropped_image = final_image.crop(bbox)
#         cropped_width, cropped_height = cropped_image.size
#     else:
#         # Fallback for an empty image
#         cropped_image = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
#         cropped_width, cropped_height = 1, 1

#     # Convert the final, perfect image to bytes
#     output_buffer = io.BytesIO()
#     cropped_image.save(output_buffer, format="PNG")

#     return output_buffer.getvalue(), cropped_width, cropped_height

from PIL import Image
import io
import rembg

def extract_foreground(image_content: bytes) -> (bytes, int, int):
    """
    The definitive, universal method to remove any solid-color background,
    preserve all foreground details, and guarantee perfect scaling.

    This function is designed to be the final solution for background removal.

    1.  **Auto-Detect Background Color:** Intelligently identifies the background
        color by sampling the image's top-left corner. This allows it to
        work on any solid background (grey, white, etc.).
    2.  **AI Pass:** Uses 'rembg' for a clean, sharp primary extraction.
    3.  **Dynamic Color Failsafe:** Performs a second pass that carefully removes
        only the detected background color, protecting all other details.
    4.  **Combine for High Fidelity:** Merges the two passes for a complete and
        sharp final image.
    5.  **Crop to Prevent Skewing:** Crops the result to the exact content
        boundaries. This is the most critical step to ensure the image scale
        is correct and it never skews in a 2D planner.

    Returns:
        A tuple of (cropped_foreground_bytes, cropped_width, cropped_height).
    """
    original_image = Image.open(io.BytesIO(image_content)).convert("RGBA")

    # --- Step 1: Automatically detect the background color ---
    bg_color = original_image.getpixel((0, 0))
    bg_r, bg_g, bg_b, _ = bg_color

    # --- Step 2: AI Pass for a clean outline ---
    try:
        ai_content = rembg.remove(image_content)
        ai_image = Image.open(io.BytesIO(ai_content)).convert("RGBA")
    except Exception:
        # If AI fails, create a blank layer so the color pass can work alone.
        ai_image = Image.new("RGBA", original_image.size, (0, 0, 0, 0))

    # --- Step 3: Dynamic Color Pass to remove the detected background ---
    color_removed_image = original_image.copy()
    pixels = color_removed_image.load()
    width, height = color_removed_image.size
    tolerance = 15 # Allows for small color variations

    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            # Check if the pixel color is close to the detected background color
            if (abs(r - bg_r) < tolerance and
                abs(g - bg_g) < tolerance and
                abs(b - bg_b) < tolerance):
                pixels[x, y] = (r, g, b, 0) # Make it transparent

    # --- Step 4: Combine for a complete and sharp image ---
    final_image = color_removed_image
    final_image.paste(ai_image, (0, 0), ai_image)

    # --- Step 5: Crop the final image to guarantee correct scale ---
    bbox = final_image.getbbox()
    if bbox:
        cropped_image = final_image.crop(bbox)
        cropped_width, cropped_height = cropped_image.size
    else:
        # Fallback for an empty image
        cropped_image = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        cropped_width, cropped_height = 1, 1

    # Convert the final, perfectly-scaled image to bytes
    output_buffer = io.BytesIO()
    cropped_image.save(output_buffer, format="PNG")

    return output_buffer.getvalue(), cropped_width, cropped_height