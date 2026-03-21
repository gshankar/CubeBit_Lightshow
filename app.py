from flask import Flask, render_template, request, jsonify
from rpi_ws281x import Color
from cube_controller import cube

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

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
    cube.start_animation(name)
    return jsonify({"status": "success", "animation": name})

if __name__ == '__main__':
    # Listen on all network interfaces
    app.run(host='0.0.0.0', port=5000, debug=False)
