from flask import Flask, render_template, request, send_file, url_for, jsonify
from PIL import Image, ImageDraw, ImageFont
import os
import io
import base64

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/generated'

# Meme templates configuration
MEME_TEMPLATES = {
    'distracted_boyfriend': {
        'filename': 'distracted_boyfriend.jpg',
        'font_size': 36,
        'max_image_width': 800,
        'text_positions': [
            {'name': 'girlfriend', 'x': 450, 'y': 50, 'max_chars': 30, 'width': 300, 'height': 80},
            {'name': 'boyfriend', 'x': 350, 'y': 300, 'max_chars': 30, 'width': 300, 'height': 80},
            {'name': 'other_girl', 'x': 150, 'y': 150, 'max_chars': 30, 'width': 300, 'height': 80}
        ]
    },
    'drake': {
        'filename': 'drake.jpg',
        'text_positions': [
            {'name': 'top', 'x': 200, 'y': 50, 'max_chars': 40, 'width': 250, 'height': 60},
            {'name': 'bottom', 'x': 200, 'y': 300, 'max_chars': 40, 'width': 250, 'height': 60}
        ]
    },
    'two_buttons': {
        'filename': 'two_buttons.jpg',
        'text_positions': [
            {'name': 'button1', 'x': 100, 'y': 150, 'max_chars': 25, 'width': 150, 'height': 40},
            {'name': 'button2', 'x': 300, 'y': 150, 'max_chars': 25, 'width': 150, 'height': 40}
        ]
    }

    , 'welcome': {
        'filename': 'Welcome.jpg',
        'text_positions': [
            {'name': 'title', 'x': 60, 'y': 30, 'max_chars': 60, 'width': 520, 'height': 80},
            {'name': 'subtitle', 'x': 60, 'y': 130, 'max_chars': 120, 'width': 520, 'height': 60}
        ]
    }
    , 'munna': {
        'filename': 'Munna.jpeg',
        'text_positions': [
            {'name': 'top', 'x': 40, 'y': 20, 'max_chars': 60, 'width': 560, 'height': 80},
            {'name': 'bottom', 'x': 40, 'y': 380, 'max_chars': 120, 'width': 560, 'height': 100}
        ]
    }
    , 'jethalal': {
        'filename': 'Jethalal.jpg',
        'text_positions': [
            {'name': 'caption', 'x': 50, 'y': 20, 'max_chars': 80, 'width': 540, 'height': 100}
        ]
    }
    , 'vidhayak': {
        'filename': 'Vidhayak.jpeg',
        'text_positions': [
            {'name': 'top', 'x': 40, 'y': 30, 'max_chars': 60, 'width': 560, 'height': 80},
            {'name': 'bottom', 'x': 40, 'y': 360, 'max_chars': 100, 'width': 560, 'height': 100}
        ]
    }
}

@app.route('/')
def index():
    return render_template('index.html', templates=MEME_TEMPLATES)

@app.route('/edit/<template_name>')
def edit_meme(template_name):
    # allow a special 'custom' template used for user-uploaded images (client-side)
    if template_name == 'custom':
        # Provide a lightweight template structure; frontend will replace image src from sessionStorage
        template = {
            'name': 'custom',
            'filename': '',
            'text_positions': [
                {'name': 'top', 'x': 50, 'y': 20, 'max_chars': 80, 'width': 400, 'height': 80},
                {'name': 'bottom', 'x': 50, 'y': 300, 'max_chars': 80, 'width': 400, 'height': 80}
            ]
        }
        return render_template('edit.html', template_name='custom', template=template)

    if template_name not in MEME_TEMPLATES:
        return "Template not found", 404

    template = MEME_TEMPLATES[template_name]
    template['name'] = template_name
    return render_template('edit.html', template_name=template_name, template=template)

@app.route('/preview/<template_name>', methods=['POST'])
def preview_meme(template_name):
    if template_name not in MEME_TEMPLATES:
        return jsonify({'error': 'Template not found'}), 404
    
    template_config = MEME_TEMPLATES[template_name]
    
    # Get text positions from request
    text_positions = request.json.get('text_positions', [])
    
    # Open the template image
    template_path = os.path.join('static', 'templates', template_config['filename'])
    
    if not os.path.exists(template_path):
        return jsonify({'error': 'Template image not found'}), 404
    
    image = Image.open(template_path)
    draw = ImageDraw.Draw(image)
    
    # Add text to image
    for position_data in text_positions:
        position_name = position_data['name']
        text = position_data.get('text', '')
        x = position_data.get('x')
        y = position_data.get('y')
        width = position_data.get('width', 200)
        height = position_data.get('height', 50)
        styles = position_data.get('styles', {})
        
        if text and x is not None and y is not None:
            # Load font with specified family and size
            font_size = int(float(styles.get('fontSize', 36)))
            font_family = styles.get('fontFamily', 'Arial').replace(' ', '')
            try:
                font = ImageFont.truetype(f"C:/Windows/Fonts/{font_family}.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()
            
            # Calculate text size and center it in the box
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            # Apply text transformations
            if styles.get('textTransform') == 'uppercase':
                text = text.upper()
            
            # Center text in the box
            text_x = x + (width - text_width) / 2
            text_y = y + (height - text_height) / 2
            
            # Apply text styles
            text_color = styles.get('textColor', '#ffffff')
            stroke_color = styles.get('strokeColor', '#000000')
            stroke_width = int(float(styles.get('strokeWidth', 2)))
            
            # Add stroke/border
            if stroke_width > 0:
                for offset_x, offset_y in [(-1,-1), (-1,1), (1,-1), (1,1)]:
                    draw.text(
                        (text_x + offset_x * stroke_width, text_y + offset_y * stroke_width),
                        text,
                        font=font,
                        fill=stroke_color
                    )
            
            # Add main text
            draw.text((text_x, text_y), text, font=font, fill=text_color)
    
    # Convert to base64 for preview
    output = io.BytesIO()
    image.save(output, format='JPEG')
    output.seek(0)
    img_str = base64.b64encode(output.getvalue()).decode()
    
    return jsonify({'preview_image': f'data:image/jpeg;base64,{img_str}'})

@app.route('/generate/<template_name>', methods=['POST'])
def generate_meme(template_name):
    if template_name not in MEME_TEMPLATES:
        return "Template not found", 404
    
    template_config = MEME_TEMPLATES[template_name]
    
    # Get text positions from request
    text_positions = request.json.get('text_positions', [])
    
    # Open the template image
    template_path = os.path.join('static', 'templates', template_config['filename'])
    
    if not os.path.exists(template_path):
        return f"Template image not found: {template_path}", 404
    
    image = Image.open(template_path)
    draw = ImageDraw.Draw(image)
    
    # Add text to image
    for position_data in text_positions:
        position_name = position_data['name']
        text = position_data.get('text', '')
        x = position_data.get('x')
        y = position_data.get('y')
        width = position_data.get('width', 200)
        height = position_data.get('height', 50)
        styles = position_data.get('styles', {})
        
        if text and x is not None and y is not None:
            # Load font with specified family and size
            font_size = int(float(styles.get('fontSize', 36)))
            font_family = styles.get('fontFamily', 'Arial').replace(' ', '')
            try:
                font = ImageFont.truetype(f"C:/Windows/Fonts/{font_family}.ttf", font_size)
            except:
                try:
                    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", font_size)
                except:
                    font = ImageFont.load_default()
            
            # Calculate text size and center it in the box
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            # Apply text transformations
            if styles.get('textTransform') == 'uppercase':
                text = text.upper()
            
            # Center text in the box
            text_x = x + (width - text_width) / 2
            text_y = y + (height - text_height) / 2
            
            # Apply text styles
            text_color = styles.get('textColor', '#ffffff')
            stroke_color = styles.get('strokeColor', '#000000')
            stroke_width = int(float(styles.get('strokeWidth', 2)))
            
            # Add stroke/border
            if stroke_width > 0:
                for offset_x, offset_y in [(-1,-1), (-1,1), (1,-1), (1,1)]:
                    draw.text(
                        (text_x + offset_x * stroke_width, text_y + offset_y * stroke_width),
                        text,
                        font=font,
                        fill=stroke_color
                    )
            
            # Add main text
            draw.text((text_x, text_y), text, font=font, fill=text_color)
    
    # Save the image
    output = io.BytesIO()
    image.save(output, format='JPEG')
    output.seek(0)
    
    return send_file(output, mimetype='image/jpeg', as_attachment=True, download_name=f'meme_{template_name}.jpg')

# Debug route to check if images are loading
@app.route('/debug')
def debug():
    import os
    image_files = []
    templates_dir = 'static/templates'
    if os.path.exists(templates_dir):
        image_files = os.listdir(templates_dir)
    
    return {
        'templates_directory_exists': os.path.exists(templates_dir),
        'image_files': image_files,
        'expected_files': [template['filename'] for template in MEME_TEMPLATES.values()]
    }

if __name__ == '__main__':
    if not os.path.exists('static/generated'):
        os.makedirs('static/generated')
    if not os.path.exists('static/templates'):
        os.makedirs('static/templates')
    app.run(debug=True)