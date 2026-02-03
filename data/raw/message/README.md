# Message Data

This directory contains oscilloscope CSV files for binary message transmission.

## File Naming Convention

Files should be named: `message_XkHz.csv` where X is the frequency (1-15 kHz).

Example:
- `message_1kHz.csv`
- `message_2kHz.csv`
- ...
- `message_15kHz.csv`

## Data Format

Each CSV file contains oscilloscope memory data with columns:
- **Time [s]:** Timestamp
- **C1 [V]:** Input voltage (transmission line input)
- **C2 [V]:** Output voltage (transmission line output)
- **C4 [V]:** Function generator source (optional reference)

## Measurement Details

- **Encoded Character:** 'i' (lowercase)
- **ASCII Value:** 105
- **Binary:** `01101001` (MSB first)
- **Encoding:** Each bit transmitted as square pulse at carrier frequency
- **Note:** Start time of first bit (0) unclear - decode from first detected '1'

## File Size

Typical file size: ~40 MB (multiple repeats of message)
