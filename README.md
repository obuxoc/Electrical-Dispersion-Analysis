# Electrical Dispersion Analysis

**Imperial College London - 2nd Year Physics Laboratory**  
**Project:** Thermal and Electrical Waves - Signal Reconstruction via Dispersion Compensation

## Project Overview

This repository contains the analysis code and data for our investigation into reconstructing heavily dispersed electrical signals propagating through a lumped RC transmission line. By precisely characterizing the frequency-dependent transfer function H(ω) of our circuit, we implement an equalizer function to reverse dispersion and attenuation effects, successfully decoding an 8-bit binary message.

## Experiment Summary

### Circuit Configuration
- **Transmission Line:** 40-section lumped LC circuit
- **Components:** L = 330 µH, C = 15 nF per section
- **Impedance:** Matched to minimize reflections
- **Measurement:** Oscilloscope with input (C1) and output (C2) voltage logging

### Data Collection

#### 1. Calibration Data (`data/raw/calib/`)
Square pulses (10% duty cycle) from 1-15 kHz in 1 kHz steps:
- **Purpose:** Characterize transfer function H(ω) including harmonic content
- **Voltage:** 5V peak
- **Note:** Harmonics extend well beyond fundamental frequency

#### 2. Message Data (`data/raw/message/`)
8-bit binary message from 1-15 kHz:
- **Encoded Message:** Lowercase 'i' (ASCII 105 = `01101001`, MSB first)
- **Encoding:** Each bit as square pulse at carrier frequency
- **Challenge:** First bit (0) timing unclear - decode from first detected '1'

## Repository Structure

```
├── config.py                          # Experimental parameters and constants
├── data/
│   ├── raw/
│   │   ├── calib/                    # Calibration square pulses (1-15 kHz)
│   │   └── message/                  # Binary message data (1-15 kHz)
│   └── processed/                    # Processed datasets
├── src/
│   ├── utils.py                      # Shared utility functions
│   ├── 01_load_data.py               # Data loading and preprocessing
│   ├── 02_extract_transfer_function.py  # Extract H(ω) from calibration
│   ├── 03_reconstruct_signal.py      # Apply equalizer H⁻¹(ω)
│   └── 04_decode_message.py          # Decode binary message to ASCII
├── figures/                          # Generated plots (PNG format)
├── results/                          # Analysis outputs and tables
└── notebooks/                        # Jupyter notebooks for exploration
```

## Analysis Pipeline

### 1. Load and Preprocess Data
Extract time-series voltage data from oscilloscope CSV files.

### 2. Transfer Function Extraction
From calibration data, compute frequency-dependent transfer function H(ω):
- Amplitude response: |H(ω)|
- Phase response: arg(H(ω))
- Account for harmonic content in square pulses

### 3. Signal Reconstruction
Apply inverse filter H⁻¹(ω) to message data:
- Compensate for amplitude attenuation
- Correct phase dispersion
- Reconstruct original transmitted waveform

### 4. Message Decoding
- Identify bit transitions from reconstructed signal
- Decode binary sequence (7 bits from first '1')
- Convert to ASCII character

## Installation

```bash
# Clone repository
git clone https://github.com/obuxoc/Electrical-Dispersion-Analysis.git
cd Electrical-Dispersion-Analysis

# Install dependencies
pip install -r requirements.txt
```

## Usage

Run analysis scripts sequentially:

```bash
python src/01_load_data.py
python src/02_extract_transfer_function.py
python src/03_reconstruct_signal.py
python src/04_decode_message.py
```

## Key Results

*To be updated after analysis completion*

## Team

Imperial College London - Theoretical Physics, Year 2  
Academic Year: 2025-2026

## License

This project is for educational purposes as part of the Imperial College London undergraduate laboratory curriculum.
