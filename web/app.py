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
            <input type="color" name="text_color" value="#{{ '%02x%02x%02x' % tuple(config.text_color) }}">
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
    with open('config.json', 'r') as f:
        return json.load(f)

def write_config(config):
    with open('config.json', 'w') as f:
        json.dump(config, f, indent=4)

def restart_main_program():
    # Kill existing process if running
    subprocess.call(['pkill', '-f', 'main'])
    # Start new process
    subprocess.Popen(['./main', '--camera', '/dev/video0'])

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

if __name__ == '__main__':
    app.run(host='localhost', port=5000)