# Cube:Bit Smart Web Controller - Project Summary

## Executive Overview
We took a raw bare-metal 4tronix Cube:Bit LED matrix and transformed it into a fully-fledged, responsive "Smart Home" device. By orchestrating a Raspberry Pi Zero with a custom Python/Flask backend and a dynamic HTML frontend, we created a system that can be remotely controlled from any mobile phone on the local network. 

## Technology Stack
*   **Hardware:** Raspberry Pi Zero, 4tronix Cube:Bit, SK6812/WS2812B Addressable RGB LEDs, USB Microphone.
*   **Backend:** Python 3, Flask (REST API Server), PyAudio / NumPy (Fast Fourier Transform audio processing), `rpi_ws281x` (Direct Memory Access LED signal control).
*   **Frontend:** Vanilla HTML, CSS (CSS Grid, Flexbox), and Javascript (Fetch API).

## Key Features & Engineering Highlights
1.  **Custom 3D Mapping Engine:** Because the physical cube is wired in a 1D "snake" pattern, we wrote a robust math wrapper that dynamically translates intuitive `(X, Y, Z)` coordinates into precise hardware array indices, supporting any modular cube size cleanly (from 1-layer deep grids up to full 5x5x5 arrays).
2.  **Live Voxel Painter:** The web dashboard leverages CSS Grid to render responsive matrices mirroring the physical cube layers. Tapping a square on a smartphone instantly fires an API request that lights up that exact physical LED on the cube in real-time.
3.  **Custom 3D Font Engine:** We developed a hyper-lightweight 25-bit integer font-mapping library (`fonts.py`). Users can type any message into the web interface, and the code procedurally cascades the text in 3D space from the top physical layer to the floor.
4.  **Audio Reactivity (Equalizer):** By safely hooking into a PyAudio stream and calculating Root Mean Square (RMS) audio volume amplitude with NumPy, the Cube listens to ambient room music and physically fires up the Z-axis layers like a live 3D graphic equalizer.
5.  **Hardware-Defensive Latency:** We permanently solved notorious WS2812B signal-latching hardware bugs by engineering precise multi-threading safety delays (`0.05s`) and hardware array over-padding. This ensures the Raspberry Pi's background DMA controller never overlaps signal pushes, guaranteeing flawless frame rates and perfect shutdown signals.
6.  **Logarithmic Master Controls:** Built intuitive UI sliders that don't just cleanly dim the 3D cube, but algebraically scale all background animation `time.sleep()` calls, allowing transitions to crawl at 3 seconds per frame or strobe dynamically.

---

## Prompt for Gemini / NotebookLM
*Copy and paste the below prompt along with this entire document into Gemini or NotebookLM to instantly generate a presentation slide deck!*

> **Prompt:**
> "I need to give a presentation on an internet-of-things (IoT) software and hardware project I just completed. Please act as a professional presentation designer. 
> 
> Using the connected Project Summary document, generate an outline for a highly engaging 5 to 6 slide presentation. For each slide, please include:
> 1. The Slide Title
> 2. The main 'Speaker Talking Points' (what I should actually say to the audience)
> 3. 3-4 bullet points for the slide text
> 4. A suggestion for what the visual/image on the slide should represent.
> 
> Focus the overall narrative on the transformation and problem-solving: how we bridged the massive gap between low-level hardware signaling (Direct Memory Access, Data line latching) and a high-level, beautifully responsive web application that anyone can use on their mobile phone."
