from PIL import Image, ImageDraw, ImageFont
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import os
import datetime
import random
from pathlib import Path

# Create results directory if it doesn't exist
results_dir = Path("results")
if not results_dir.exists():
    os.makedirs("results")

# Create fonts directory if it doesn't exist
fonts_dir = Path("fonts")
if not fonts_dir.exists():
    os.makedirs("fonts")
    
# Default settings
TEXT_COLOR = (1, 1, 1)  # black
BG_COLOR = (255, 255, 255)  # white

def create_handwritten_image(text, output_path, text_color=TEXT_COLOR, bg_color=BG_COLOR, selected_font=None):
    """Convert text to a handwritten-style image"""
    
    # Find available fonts or use default
    if selected_font:
        font_path = selected_font
    else:
        fonts = list(fonts_dir.glob('*.ttf'))
        font_path = str(fonts[0]) if fonts else None
    
    # Set up font
    try:
        if font_path:
            font = ImageFont.truetype(font_path, 30)
        else:
            font = ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()
    
    # Set paper dimensions (portrait orientation)
    PAPER_WIDTH = 800  # Fixed width for A4-like paper
    PAPER_HEIGHT = 1100  # Fixed height for A4-like paper
    LEFT_MARGIN = 50  # Left margin
    RIGHT_MARGIN = 50  # Right margin
    TOP_MARGIN = 50  # Top margin
    BOTTOM_MARGIN = 50  # Bottom margin
    MAX_LINE_WIDTH = PAPER_WIDTH - (LEFT_MARGIN + RIGHT_MARGIN)  # Available width for text
    
    # Process text and preserve line breaks and tabs
    lines = text.split('\n')
    processed_lines = []
    
    for line in lines:
        # Handle tabs by converting them to spaces (4 spaces per tab)
        line = line.replace('\t', '    ')
        
        # Split the line into words while preserving spaces
        words = []
        current_word = ''
        for char in line:
            if char == ' ':
                if current_word:
                    words.append(current_word)
                    current_word = ''
                words.append(' ')  # Preserve spaces as separate words
            else:
                current_word += char
        if current_word:
            words.append(current_word)
        
        # Process words to fit within line width
        current_line = []
        current_width = 0
        
        for word in words:
            # Get word width
            try:
                word_width = font.getbbox(word)[2]
            except:
                word_width = font.getsize(word)[0]
            
            # If adding this word would exceed line width, start new line
            if current_width + word_width > MAX_LINE_WIDTH and current_line:
                processed_lines.append(''.join(current_line))
                current_line = [word]
                current_width = word_width
            else:
                current_line.append(word)
                current_width += word_width
        
        # Add the last line if it exists
        if current_line:
            processed_lines.append(''.join(current_line))
    
    # Calculate lines per page
    try:
        line_height = font.getbbox("Ay")[3]  # Height including descenders
    except:
        line_height = font.getsize("Ay")[1]
    
    available_height = PAPER_HEIGHT - (TOP_MARGIN + BOTTOM_MARGIN)
    lines_per_page = available_height // (line_height + 10)  # 10 is the spacing between lines
    
    # Split lines into pages
    pages = []
    current_page = []
    current_page_lines = 0
    
    for line in processed_lines:
        if current_page_lines >= lines_per_page:
            pages.append(current_page)
            current_page = []
            current_page_lines = 0
        
        current_page.append(line)
        current_page_lines += 1
    
    # Add the last page if it exists
    if current_page:
        pages.append(current_page)
    
    # Create and save each page
    for page_num, page_lines in enumerate(pages):
        # Create the image and drawing context
        img = Image.new('RGB', (PAPER_WIDTH, PAPER_HEIGHT), bg_color)
        draw = ImageDraw.Draw(img)
        
        # Draw text with slight randomness for a handwriting effect
        y_pos = TOP_MARGIN
        for line in page_lines:
            x_pos = LEFT_MARGIN
            line_chars = []
            
            # First pass: collect all characters that fit within the line width
            for char in line:
                try:
                    char_width = font.getbbox(char)[2]
                except:
                    char_width = font.getsize(char)[0]
                
                if x_pos + char_width <= PAPER_WIDTH - RIGHT_MARGIN:
                    line_chars.append(char)
                    x_pos += char_width + random.randint(0, 2)
                else:
                    break
            
            # Second pass: draw the characters with handwriting effect
            x_pos = LEFT_MARGIN
            for char in line_chars:
                offset_x = random.randint(-2, 2)
                offset_y = random.randint(-2, 2)
                draw.text((x_pos + offset_x, y_pos + offset_y), char, fill=text_color, font=font)
                
                try:
                    char_width = font.getbbox(char)[2]
                except:
                    char_width = font.getsize(char)[0]
                x_pos += char_width + random.randint(0, 2)
            
            # Move to next line
            y_pos += line_height + 10
            
            # Check if we've reached the bottom margin
            if y_pos > PAPER_HEIGHT - BOTTOM_MARGIN:
                break
        
        # Save the page
        if len(pages) > 1:
            # If multiple pages, add page number to filename
            page_output_path = output_path.replace('.png', f'_page{page_num + 1}.png')
            img.save(page_output_path)
        else:
            # If single page, use original filename
            img.save(output_path)
    
    return output_path

class HandwritingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple Text to Handwriting Converter")
        self.root.geometry("900x700")
        
        # Color scheme
        self.colors = {
            'bg_dark': '#1A1A2E',      # Dark purple background
            'bg_light': '#2A2A3E',     # Lighter purple for frames
            'accent': '#8B13F3',        # Bright purple for accents
            'text': '#E6E6FA', 
            'head': '#8B13F3',
            'button': '#4B0082',        # Indigo for buttons
            'button_hover': '#6A0DAD',  # Lighter indigo for hover
            'input_bg': '#2D2D44',      # Slightly lighter than bg for input
            'highlight': '#00FF89',      # Neon green for highlights
            'error': '#FF4444'          # Error red
        }
        
        self.root.configure(bg=self.colors['bg_dark'])
        
        self.text_color = TEXT_COLOR
        self.bg_color = BG_COLOR
        self.selected_font = None
        
        self.create_widgets()
        
    def create_widgets(self):
        # Main container with padding
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'], padx=20, pady=20)
        main_container.pack(fill="both", expand=True)
        
        # Title with modern styling
        title_frame = tk.Frame(main_container, bg=self.colors['bg_dark'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        title_label = tk.Label(
            title_frame,
            text="Text to Handwriting Converter",
            font=("Arial", 24, "bold"),
            bg=self.colors['bg_dark'],
            fg=self.colors['head']
        )
        title_label.pack()
        
        # Subtitle
        subtitle_label = tk.Label(
            title_frame,
            text="Transform your digital text into beautiful handwriting",
            font=("Arial", 12),
            bg=self.colors['bg_dark'],
            fg=self.colors['text']
        )
        subtitle_label.pack(pady=(5, 0))
        
        # Text input frame with modern styling
        input_frame = tk.Frame(
            main_container,
            bg=self.colors['bg_light'],
            bd=0,
            highlightbackground=self.colors['accent'],
            highlightthickness=2
        )
        input_frame.pack(pady=10, fill="both", expand=True)
        
        # Text input area with custom styling
        self.text_input = tk.Text(
            input_frame,
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            font=("Arial", 12),
            wrap="word",
            padx=15,
            pady=15,
            insertbackground=self.colors['text'],  # Cursor color
            selectbackground=self.colors['accent'],
            selectforeground=self.colors['text']
        )
        self.text_input.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Buttons frame with modern styling
        btn_frame = tk.Frame(main_container, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=20, fill="x")
        
        # Button style configuration
        button_style = {
            'font': ("Arial", 11, "bold"),
            'padx': 20,
            'pady': 10,
            'border': 0,
            'cursor': "hand2"
        }
        
        # Convert button with hover effect
        convert_btn = tk.Button(
            btn_frame,
            text="Convert to Handwriting",
            command=self.convert_text,
            bg=self.colors['button'],
            fg=self.colors['text'],
            **button_style
        )
        convert_btn.pack(side="left", padx=5)
        convert_btn.bind('<Enter>', lambda e: e.widget.configure(bg=self.colors['button_hover']))
        convert_btn.bind('<Leave>', lambda e: e.widget.configure(bg=self.colors['button']))
        
        # Clear button with hover effect
        clear_btn = tk.Button(
            btn_frame,
            text="Clear Text",
            command=self.clear_text,
            bg=self.colors['button'],
            fg=self.colors['text'],
            **button_style
        )
        clear_btn.pack(side="left", padx=5)
        clear_btn.bind('<Enter>', lambda e: e.widget.configure(bg=self.colors['button_hover']))
        clear_btn.bind('<Leave>', lambda e: e.widget.configure(bg=self.colors['button']))
        
        # Color button with hover effect
        color_btn = tk.Button(
            btn_frame,
            text="Text Color",
            command=self.choose_text_color,
            bg=self.colors['button'],
            fg=self.colors['text'],
            **button_style
        )
        color_btn.pack(side="left", padx=5)
        color_btn.bind('<Enter>', lambda e: e.widget.configure(bg=self.colors['button_hover']))
        color_btn.bind('<Leave>', lambda e: e.widget.configure(bg=self.colors['button']))
        
        # Font button with hover effect
        font_btn = tk.Button(
            btn_frame,
            text="Select Font",
            command=self.choose_font,
            bg=self.colors['button'],
            fg=self.colors['text'],
            **button_style
        )
        font_btn.pack(side="left", padx=5)
        font_btn.bind('<Enter>', lambda e: e.widget.configure(bg=self.colors['button_hover']))
        font_btn.bind('<Leave>', lambda e: e.widget.configure(bg=self.colors['button']))
        
        # Status label with modern styling
        self.status_label = tk.Label(
            main_container,
            text="Ready",
            bg=self.colors['bg_dark'],
            fg=self.colors['text'],
            font=("Arial", 10)
        )
        self.status_label.pack(pady=(10, 0))
        
    def convert_text(self):
        """Convert the input text to handwritten image"""
        text = self.text_input.get("1.0", "end-1c")
        
        if not text.strip():
            self.status_label.config(text="Please enter some text first!", fg=self.colors['error'])
            return
            
        try:
            # Generate filename with timestamp
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"results/handwritten_{timestamp}.png"
            
            # Update status with animation
            self.status_label.config(text="Converting...", fg=self.colors['highlight'])
            self.root.update_idletasks()
            
            # Create the handwritten image
            result = create_handwritten_image(
                text, 
                output_file,
                text_color=self.text_color,
                bg_color=self.bg_color,
                selected_font=self.selected_font
            )
            
            # Check if multiple pages were generated
            base_name = output_file.replace('.png', '')
            page_files = [f for f in os.listdir('results') if f.startswith(os.path.basename(base_name)) and f.endswith('.png')]
            
            if len(page_files) > 1:
                # Show success message for multiple pages
                self.status_label.config(text=f"Generated {len(page_files)} pages", fg=self.colors['highlight'])
                messagebox.showinfo("Success", f"Generated {len(page_files)} pages:\n{', '.join(page_files)}")
            else:
                # Single page - just show in status
                self.status_label.config(text=f"Saved to: {output_file}", fg=self.colors['text'])
            
            # Open the first page
            os.startfile(os.path.abspath(output_file))
                
        except Exception as e:
            self.status_label.config(text="Failed to convert text", fg=self.colors['error'])
    
    def clear_text(self):
        """Clear the text input area"""
        self.text_input.delete("1.0", "end")
        self.status_label.config(text="Ready", fg=self.colors['text'])
    
    def choose_text_color(self):
        """Open color picker to select text color"""
        color = colorchooser.askcolor(title="Choose Text Color", initialcolor=self.text_color)
        if color[0]:  # If a color was selected
            self.text_color = tuple(map(int, color[0]))
            self.status_label.config(text=f"Text color set to RGB: {self.text_color}", fg=self.colors['highlight'])
    
    def choose_font(self):
        """Open file dialog to choose a font file"""
        font_file = filedialog.askopenfilename(
            title="Select a TTF Font File",
            filetypes=[("TrueType Fonts", "*.ttf"), ("All Files", "*.*")],
            initialdir="./fonts"
        )
        
        if font_file:
            self.selected_font = font_file
            font_name = os.path.basename(font_file)
            self.status_label.config(text=f"Font selected: {font_name}", fg=self.colors['highlight'])
            messagebox.showinfo("Font Selected", f"Using font: {font_name}")

if __name__ == "__main__":
    # Create main window
    root = tk.Tk()
    app = HandwritingApp(root)
    
    # Show welcome message
    messagebox.showinfo(
        "Welcome",
        "Welcome to the Text to Handwriting Converter!\n\n"
        "To use custom handwriting fonts, place TTF font files in the 'fonts' folder."
    )
    
    # Start the application
    root.mainloop() 