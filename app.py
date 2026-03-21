from flask import Flask, render_template, request, jsonify
from rpi_ws281x import Color
from cube_controller import cube, PYAUDIO_AVAILABLE

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html', pyaudio_available=PYAUDIO_AVAILABLE)

@app.route('/api/off', methods=['POST'])
def turn_off():
    cube.clear()
    return jsonify({"status": "success", "message": "Cube turned off"})

@app.route('/api/color', methods=['POST'])
def set_color():
    data = request.json
    r, g, b = data.get('r', 0), data.get('g', 0), data.get('b', 0)
    cube.fill(Color(r, g, b))
    return jsonify({"status": "success"})

@app.route('/api/animate/<name>', methods=['POST'])
def animate(name):
    success, msg = cube.start_animation(name)
    if success:
        return jsonify({"status": "success", "animation": name})
    else:
        return jsonify({"status": "error", "message": msg}), 400

@app.route('/api/controls', methods=['POST'])
def set_controls():
    data = request.json
    if 'speed' in data:
        cube.speed_multiplier = float(data['speed'])
    if 'brightness' in data:
        val = int(data['brightness'])
        if cube._hardware_available:
            cube.strip.setBrightness(val)
            cube.show()
    return jsonify({"status": "success"})

@app.route('/api/paint', methods=['POST'])
def paint_voxel():
    data = request.json
    x, y, z = data.get('x'), data.get('y'), data.get('z')
    r, g, b = data.get('r'), data.get('g'), data.get('b')
    cube.stop_animation()
    cube.set_pixel(int(x), int(y), int(z), Color(r,g,b))
    cube.show()
    return jsonify({"status": "success"})

@app.route('/api/text', methods=['POST'])
def cascade_text():
    data = request.json
    text = data.get('text', '')
    if text:
        success, msg = cube.start_animation("text_scroller", text=text)
        if success:
            return jsonify({"status": "success"})
        return jsonify({"status": "error", "message": msg}), 400
    return jsonify({"status": "error", "message": "No text provided"}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
