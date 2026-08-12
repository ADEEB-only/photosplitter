import os
from PIL import Image

# ================= CONFIGURATION =================
# A4 Dimensions at 300 DPI (Standard print quality)
A4_WIDTH = 2480
A4_HEIGHT = 3508

# Folder names
INPUT_FOLDER = "input_images"
OUTPUT_FILENAME = "Final_Output.pdf"
# =================================================

def create_pdf_from_long_images():
    print("--- Starting Process ---")
    
    # 1. Get list of images
    if not os.path.exists(INPUT_FOLDER):
        print(f"Error: Folder '{INPUT_FOLDER}' not found. Please create it.")
        return

    files = sorted([f for f in os.listdir(INPUT_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])
    
    if not files:
        print("No images found in input folder!")
        return

    print(f"Found {len(files)} images. Processing...")

    # 2. Setup the 'Rolling' Logic
    # We treat all input images as one giant continuous vertical strip.
    
    output_pages = []  # List to hold the finished A4 pages
    
    current_file_index = 0
    current_img = Image.open(os.path.join(INPUT_FOLDER, files[current_file_index]))
    
    # Resize width to match A4 width to ensure consistent stitching
    # (Aspect ratio is preserved, height changes accordingly)
    ratio = A4_WIDTH / float(current_img.width)
    new_height = int(current_img.height * ratio)
    current_img = current_img.resize((A4_WIDTH, new_height), Image.Resampling.LANCZOS)
    
    current_y_cursor = 0 # How far down we are in the current source image
    
    finished = False

    while not finished:
        # Create a blank white A4 page
        new_page = Image.new('RGB', (A4_WIDTH, A4_HEIGHT), 'white')
        current_page_y = 0 # How much of the A4 page is filled
        
        while current_page_y < A4_HEIGHT:
            
            # Calculate space left on the A4 page
            space_left_on_page = A4_HEIGHT - current_page_y
            
            # Calculate image data left in the current source image
            img_data_left = current_img.height - current_y_cursor
            
            if img_data_left <= 0:
                # Current image is finished, load the next one
                current_file_index += 1
                if current_file_index >= len(files):
                    finished = True
                    break # No more images left at all
                
                # Open next image
                current_img = Image.open(os.path.join(INPUT_FOLDER, files[current_file_index]))
                
                # Resize next image to match A4 width
                ratio = A4_WIDTH / float(current_img.width)
                new_height = int(current_img.height * ratio)
                current_img = current_img.resize((A4_WIDTH, new_height), Image.Resampling.LANCZOS)
                
                current_y_cursor = 0
                img_data_left = current_img.height
            
            # Determine how much to cut: 
            # Either fill the rest of the page OR take the rest of the image (whichever is smaller)
            cut_height = min(space_left_on_page, img_data_left)
            
            # Crop the slice
            box = (0, current_y_cursor, A4_WIDTH, current_y_cursor + cut_height)
            slice_img = current_img.crop(box)
            
            # Paste it onto the A4 page
            new_page.paste(slice_img, (0, current_page_y))
            
            # Update cursors
            current_page_y += cut_height
            current_y_cursor += cut_height

        # Add the finished page to our list
        # Only add if the page isn't completely empty (edge case)
        if current_page_y > 0:
            output_pages.append(new_page)

    # 3. Save all pages as a single PDF
    if output_pages:
        print(f"Generated {len(output_pages)} A4 pages.")
        print("Saving PDF...")
        output_path = os.path.join(os.getcwd(), OUTPUT_FILENAME)
        
        # Save first page and append the rest
        output_pages[0].save(
            output_path, "PDF", resolution=100.0, save_all=True, append_images=output_pages[1:]
        )
        print(f"SUCCESS! PDF saved as: {OUTPUT_FILENAME}")
    else:
        print("Something went wrong, no pages generated.")

if __name__ == "__main__":
    create_pdf_from_long_images()