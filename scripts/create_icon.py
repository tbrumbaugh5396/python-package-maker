#!/usr/bin/env python3
"""
Create macOS Application Icon for PyPI Package Maker
Generates a high-resolution icon with package building and PyPI design
"""

from PIL import Image, ImageDraw, ImageFont
import os


def create_icon():
    """Create a modern PyPI Package Maker icon"""

    # Create high-resolution image for icon (1024x1024 for macOS)
    size = 1024
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background with rounded corners
    margin = 80
    bg_rect = [margin, margin, size - margin, size - margin]

    # Draw rounded rectangle background (modern dark theme)
    corner_radius = 120
    draw.rounded_rectangle(bg_rect, corner_radius,
                           fill=(30, 30, 35, 255))  # Dark gray

    # Add subtle border with Python blue/yellow gradient
    border_margin = margin - 10
    border_rect = [
        border_margin, border_margin, size - border_margin,
        size - border_margin
    ]
    draw.rounded_rectangle(border_rect,
                           corner_radius + 10,
                           outline=(70, 130, 180, 150),  # Python blue accent
                           width=8)

    # Draw package building visualization
    center_x = size // 2
    center_y = size // 2
    
    # Define Python-inspired color palette
    python_blue = (70, 130, 180, 255)     # Python blue
    python_yellow = (255, 215, 0, 255)    # Python yellow
    pypi_green = (40, 167, 69, 255)       # PyPI green
    package_orange = (255, 165, 0, 255)   # Package orange
    build_purple = (128, 0, 128, 255)     # Build purple
    
    # Draw layered package boxes to represent building
    box_size = 140
    box_depth = 20
    
    # Bottom package (largest) - PyPI
    bottom_y = center_y + 80
    draw.rectangle([center_x - box_size, bottom_y - box_size//2,
                   center_x + box_size, bottom_y + box_size//2],
                  fill=pypi_green)
    # 3D effect
    draw.polygon([(center_x - box_size, bottom_y - box_size//2),
                  (center_x - box_size + box_depth, bottom_y - box_size//2 - box_depth),
                  (center_x + box_size + box_depth, bottom_y - box_size//2 - box_depth),
                  (center_x + box_size, bottom_y - box_size//2)],
                 fill=(30, 140, 60, 255))
    draw.polygon([(center_x + box_size, bottom_y - box_size//2),
                  (center_x + box_size + box_depth, bottom_y - box_size//2 - box_depth),
                  (center_x + box_size + box_depth, bottom_y + box_size//2 - box_depth),
                  (center_x + box_size, bottom_y + box_size//2)],
                 fill=(20, 120, 40, 255))
    
    # Middle package
    middle_y = center_y + 10
    box_size = 120
    draw.rectangle([center_x - box_size, middle_y - box_size//2,
                   center_x + box_size, middle_y + box_size//2],
                  fill=package_orange)
    # 3D effect
    draw.polygon([(center_x - box_size, middle_y - box_size//2),
                  (center_x - box_size + box_depth, middle_y - box_size//2 - box_depth),
                  (center_x + box_size + box_depth, middle_y - box_size//2 - box_depth),
                  (center_x + box_size, middle_y - box_size//2)],
                 fill=(255, 140, 0, 255))
    draw.polygon([(center_x + box_size, middle_y - box_size//2),
                  (center_x + box_size + box_depth, middle_y - box_size//2 - box_depth),
                  (center_x + box_size + box_depth, middle_y + box_size//2 - box_depth),
                  (center_x + box_size, middle_y + box_size//2)],
                 fill=(200, 120, 0, 255))
    
    # Top package (smallest)
    top_y = center_y - 60
    box_size = 100
    draw.rectangle([center_x - box_size, top_y - box_size//2,
                   center_x + box_size, top_y + box_size//2],
                  fill=python_blue)
    # 3D effect
    draw.polygon([(center_x - box_size, top_y - box_size//2),
                  (center_x - box_size + box_depth, top_y - box_size//2 - box_depth),
                  (center_x + box_size + box_depth, top_y - box_size//2 - box_depth),
                  (center_x + box_size, top_y - box_size//2)],
                 fill=(90, 150, 200, 255))
    draw.polygon([(center_x + box_size, top_y - box_size//2),
                  (center_x + box_size + box_depth, top_y - box_size//2 - box_depth),
                  (center_x + box_size + box_depth, top_y + box_size//2 - box_depth),
                  (center_x + box_size, top_y + box_size//2)],
                 fill=(50, 110, 160, 255))

    # Draw Python logo snake on top package
    snake_center_x = center_x
    snake_center_y = top_y
    
    # Snake body (simplified Python logo inspired)
    snake_radius = 25
    # Head
    draw.ellipse([snake_center_x - 15, snake_center_y - 25,
                 snake_center_x + 15, snake_center_y + 5], fill=python_yellow)
    # Body segments
    draw.ellipse([snake_center_x - 20, snake_center_y - 10,
                 snake_center_x + 10, snake_center_y + 20], fill=python_yellow)
    draw.ellipse([snake_center_x - 10, snake_center_y + 5,
                 snake_center_x + 20, snake_center_y + 35], fill=python_blue[:3] + (200,))
    
    # Draw gears/tools around packages to represent building
    gear_color = (169, 169, 169, 255)  # Silver
    
    # Left gear
    gear_x = center_x - 200
    gear_y = center_y
    draw_gear(draw, gear_x, gear_y, 40, gear_color)
    
    # Right gear
    gear_x = center_x + 200
    gear_y = center_y
    draw_gear(draw, gear_x, gear_y, 35, gear_color)
    
    # Upload arrow (pointing up to represent PyPI upload)
    arrow_x = center_x + 150
    arrow_y = center_y - 120
    arrow_width = 40
    arrow_height = 80
    
    # Arrow shaft
    draw.rectangle([arrow_x - arrow_width//4, arrow_y,
                   arrow_x + arrow_width//4, arrow_y + arrow_height],
                  fill=pypi_green)
    
    # Arrow head
    draw.polygon([(arrow_x - arrow_width//2, arrow_y + 20),
                  (arrow_x, arrow_y - 20),
                  (arrow_x + arrow_width//2, arrow_y + 20)],
                 fill=pypi_green)

    # Add title text at the top
    try:
        # Try to use a nice font
        font_size = 60
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",
                                  font_size)
    except:
        # Fallback to default font
        font = ImageFont.load_default()

    title = "PyPI"
    title_bbox = draw.textbbox((0, 0), title, font=font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (size - title_width) // 2
    title_y = 140

    # Draw title with shadow
    draw.text((title_x + 3, title_y + 3),
              title,
              font=font,
              fill=(0, 0, 0, 120))
    draw.text((title_x, title_y), title, font=font, fill=(255, 255, 255, 255))
    
    # Add subtitle
    try:
        subtitle_font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 36)
    except:
        subtitle_font = font
        
    subtitle = "Package Maker"
    subtitle_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_x = (size - subtitle_width) // 2
    subtitle_y = title_y + 70
    
    draw.text((subtitle_x + 2, subtitle_y + 2),
              subtitle,
              font=subtitle_font,
              fill=(0, 0, 0, 120))
    draw.text((subtitle_x, subtitle_y), subtitle, font=subtitle_font, fill=python_yellow)

    return img


def draw_gear(draw, center_x, center_y, radius, color):
    """Draw a simple gear icon"""
    # Main circle
    draw.ellipse([center_x - radius, center_y - radius,
                 center_x + radius, center_y + radius], fill=color)
    
    # Gear teeth (simplified as rectangles)
    tooth_count = 8
    tooth_width = 8
    tooth_height = 12
    
    import math
    for i in range(tooth_count):
        angle = (2 * math.pi * i) / tooth_count
        tooth_x = center_x + (radius + tooth_height//2) * math.cos(angle)
        tooth_y = center_y + (radius + tooth_height//2) * math.sin(angle)
        
        draw.rectangle([tooth_x - tooth_width//2, tooth_y - tooth_height//2,
                       tooth_x + tooth_width//2, tooth_y + tooth_height//2],
                      fill=color)
    
    # Center hole
    hole_radius = radius // 3
    draw.ellipse([center_x - hole_radius, center_y - hole_radius,
                 center_x + hole_radius, center_y + hole_radius], 
                fill=(0, 0, 0, 0))


def create_icon_set():
    """Create a complete icon set for macOS"""

    base_icon = create_icon()

    # Icon sizes for macOS
    sizes = [16, 32, 64, 128, 256, 512, 1024]

    # Create icons directory
    if not os.path.exists("icons"):
        os.makedirs("icons")

    for size in sizes:
        # Resize image with high quality
        resized = base_icon.resize((size, size), Image.Resampling.LANCZOS)

        # Save as PNG
        filename = f"icons/pypi_package_maker_icon_{size}x{size}.png"
        resized.save(filename, "PNG")
        print(f"Created {filename}")

    # Save the main icon
    base_icon.save("icons/pypi_package_maker_icon.png", "PNG")
    print("Created icons/pypi_package_maker_icon.png")

    # Create ICO file for cross-platform compatibility
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128),
                 (256, 256)]
    ico_images = []

    for size in ico_sizes:
        resized = base_icon.resize(size, Image.Resampling.LANCZOS)
        ico_images.append(resized)

    # Save as ICO
    ico_images[0].save("icons/pypi_package_maker_icon.ico", format="ICO", sizes=ico_sizes)
    print("Created icons/pypi_package_maker_icon.ico")

    print("\nIcon set created successfully!")
    print("For macOS app bundle, use the PNG files.")
    print("For cross-platform compatibility, use the ICO file.")
    print("Icons represent Python package building with PyPI publishing capabilities.")


def main():
    """Main function for standalone script usage"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Create application icons for PyPI Package Maker',
        prog='create_icon'
    )
    
    parser.add_argument('--size', type=int, help='Create single icon of specific size')
    parser.add_argument('--format', choices=['png', 'ico', 'all'], default='all',
                       help='Output format (default: all)')
    parser.add_argument('--output-dir', default='icons', 
                       help='Output directory (default: icons)')
    
    args = parser.parse_args()
    
    print("🎨 Creating PyPI Package Maker icons...")
    
    # Create output directory
    if not os.path.exists(args.output_dir):
        os.makedirs(args.output_dir)
    
    base_icon = create_icon()
    
    if args.size:
        # Create specific size
        resized = base_icon.resize((args.size, args.size), Image.Resampling.LANCZOS)
        filename = f"{args.output_dir}/pypi_package_maker_icon_{args.size}x{args.size}.png"
        resized.save(filename, "PNG")
        print(f"✅ Created {filename}")
    else:
        # Create full icon set
        create_icon_set()
    
    print("\n🎉 Icon creation complete!")
    print(f"📁 Icons saved to: {os.path.abspath(args.output_dir)}")
    print("🚀 These icons represent Python package building and PyPI publishing")


if __name__ == "__main__":
    main()
