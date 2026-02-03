# Calibration Data

This directory contains oscilloscope CSV files for square pulse calibration measurements.

## File Naming Convention

Files should be named: `calib_XkHz.csv` where X is the frequency (1-15 kHz).

Example:
- `calib_1kHz.csv`
- `calib_2kHz.csv`
- ...
- `calib_15kHz.csv`

## Data Format

Each CSV file contains oscilloscope memory data with columns:
- **Time [s]:** Timestamp
- **C1 [V]:** Input voltage (transmission line input)
- **C2 [V]:** Output voltage (transmission line output)
- **C4 [V]:** Function generator source (optional reference)

## Measurement Details

- **Signal Type:** Square pulses with 10% duty cycle
- **Voltage:** 0-5V peak
- **Purpose:** Characterize transfer function H(ω) including harmonic content
- **Note:** Harmonics of square pulses extend well beyond fundamental frequency

## File Size

Typical file size: ~40 MB (multiple repeats of pulse)
