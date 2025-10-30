from flask import Flask, render_template_string, request, redirect, url_for, session
import json
import subprocess
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key'  # Required for session

# HTML templates
LOGIN_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Login</title>
    <style>
        body { font-family: Arial; margin: 40px; }
        .form-group { margin: 20px 0; }
        input[type="text"] { padding: 5px; }
        input[type="submit"] { padding: 5px 15px; }
    </style>
</head>
<body>
    <h2>Login</h2>
    <form method="POST">
        <div class="form-group">
            <label>Username:</label>
            <input type="text" name="username" required>
        </div>
        <input type="submit" value="Login">
    </form>
    {% if error %}
    <p style="color: red;">{{ error }}</p>
    {% endif %}
</body>
</html>
'''

SETTINGS_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <title>Settings</title>
    <style>
        body { font-family: Arial; margin: 40px; }
        .form-group { margin: 20px 0; }
        label { display: block; margin-bottom: 5px; }
        select, input { padding: 5px; margin-bottom: 10px; }
        input[type="submit"] { padding: 5px 15px; }
    </style>
</head>
<body>
    <h2>Camera Settings</h2>
    <form method="POST">
        <div class="form-group">
            <label>Resolution:</label>
            <select name="resolution">
                <option value="640x480" {% if config.resolution == "640x480" %}selected{% endif %}>640x480</option>
                <option value="1280x720" {% if config.resolution == "1280x720" %}selected{% endif %}>1280x720</option>
            </select>
        </div>
        <div class="form-group">
            <label>Text Color (RGB):</label>
            <input type="color" name="text_color" value="#{{ '%02x%02x%02x' % (config.text_color[2], config.text_color[1], config.text_color[0]) }}">
        </div>
        <div class="form-group">
            <label>OSD Text:</label>
            <input type="text" name="osd_text" value="{{ config.osd_text }}">
        </div>
        <div class="form-group">
            <label>Compass Speed (degrees/sec):</label>
            <input type="number" name="compass_speed" value="{{ config.compass_speed }}" min="1" max="360">
        </div>
        <input type="submit" value="Apply Changes">
    </form>
</body>
</html>
'''
def read_config():
    try:
        with open('config.json', 'r') as f:
            data = json.load(f)
        
        # Convert text_color to RGB and validate
        color = data.get('text_color', [255, 255, 255])
        if isinstance(color, list) and len(color) == 3:
            r, g, b = [max(0, min(255, int(c))) for c in color[:3]]
        else:
            r, g, b = 255, 255, 255
        data['text_color'] = [r, g, b]  # Exactly match RGB
        
        # Convert compass_speed
        data['compass_speed'] = float(data.get('compass_speed', 30))
        
        # The rest
        data['resolution'] = data.get('resolution', '640x480')
        data['osd_text'] = data.get('osd_text', 'UGV')
        
        return data
    except Exception as e:
        print(f"Config error: {e}")
        return {
            'resolution': '640x480',
            'text_color': [255, 255, 255],
            'osd_text': 'UGV',
            'compass_speed': 30.0
        }

def write_config(config):
    # Convert RGB -> (for OpenCV)
    r, g, b = config['text_color']
    config_for_save = {
        'resolution': config['resolution'],
        'text_color': [b, g, r],  # ← BGR!
        'osd_text': config['osd_text'],
        'compass_speed': config['compass_speed']
    }
    with open('config.json', 'w') as f:
        json.dump(config_for_save, f, indent=4)

def _detect_main_binary() -> str:
    # 1) Explicit override via env
    explicit = os.getenv('UGV_MAIN_BIN')
    if explicit and os.path.isfile(explicit) and os.access(explicit, os.X_OK):
        return explicit
    # 2) Prefer system build if present
    candidates = [
        './build/system-release/main',
        './build/conda-release/main',
        './build/main'
    ]
    for c in candidates:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    # Fallback to conda-release path by default
    return './build/conda-release/main'


def restart_main_program():
    # Kill existing processes if running (try both known paths)
    try:
        subprocess.call(['pkill', '-f', './build/system-release/main'])
    except Exception:
        pass
    try:
        subprocess.call(['pkill', '-f', './build/conda-release/main'])
    except Exception:
        pass

    main_bin = _detect_main_binary()
    camera = os.getenv('CAMERA_DEVICE', '/dev/video0')
    # Start new process
    subprocess.Popen([main_bin, '--camera', camera])

@app.route('/', methods=['GET'])
def root():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == 'admin':
            session['logged_in'] = True
            return redirect(url_for('settings'))
        return render_template_string(LOGIN_TEMPLATE, error='Invalid username')
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        # Get color components from hex color
        color_hex = request.form['text_color'].lstrip('#')
        r, g, b = tuple(int(color_hex[i:i+2], 16) for i in (0, 2, 4))

        config = {
            'resolution': request.form['resolution'],
            'text_color': [r, g, b],
            'osd_text': request.form['osd_text'],
            'compass_speed': float(request.form['compass_speed'])
        }
        write_config(config)
        restart_main_program()
        return redirect(url_for('settings'))

    config = read_config()
    return render_template_string(SETTINGS_TEMPLATE, config=config)

@app.errorhandler(500)
def internal_error(error):
    return f"<pre>500 Error: {error}\n{request}\n{session}</pre>", 500

if __name__ == '__main__':
    host = os.getenv('FLASK_HOST', '127.0.0.1')
    try:
        port = int(os.getenv('FLASK_PORT', '5000'))
    except ValueError:
        port = 5000
    app.run(host=host, port=port)