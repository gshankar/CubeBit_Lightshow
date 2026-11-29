# Cube:Bit Pi Zero Controller

This is a Flask-based web application to control a 4tronix Cube:Bit connected to a Raspberry Pi Zero.
It provides a modern web interface to trigger various 3D animations and solid colors.

## Hardware Setup
- Connect the Cube:Bit to your Raspberry Pi Zero.
- By default, it expects:
  - 5V Power
  - Ground
  - Data connected to **GPIO18** (PWM).
- If you use the 4tronix base, the pogo pins make contact automatically.
- **Note**: The code defaults to a 5x5x5 cube size. If you have a 3x3x3 or 4x4x4, edit `SIDE_SIZE` in `cube_controller.py`.

## Installation

1. Update your system:
   ```bash
   sudo apt-get update
   ```
2. Install Python pip and required libraries:
   ```bash
   sudo apt-get install python3-pip
   pip3 install -r requirements.txt
   ```

## Running the Application

Because the `rpi_ws281x` library interacts directly with the hardware PWM controller, it **must run as root**:

```bash
sudo python3 app.py
```

Once running, open a web browser on your phone or computer and navigate to:
`http://colourpi.local:5000`

(If your router blocks .local addresses, you may need to use its actual numerical IP address).

## Tests

The tests run on any machine, no Pi needed: they stub `rpi_ws281x`, so the controller starts in
mock mode, and hit every route of the Flask app. CI runs them plus ruff on every push.

```bash
pip install -r requirements-dev.txt
python -m pytest -q
ruff check . && ruff format --check .
```

## Creating New Animations
You can easily add new animations by:
1. Creating a new method in the `CubeController` class in `cube_controller.py`.
2. Adding it to the `start_animation` if-else block.
3. Adding a button to `templates/index.html`.
