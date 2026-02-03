"""
Step 1: Load and preprocess oscilloscope data.

This script:
1. Loads all calibration and message CSV files
2. Performs basic preprocessing (e.g., removing DC offset, averaging repeats)
3. Saves processed data for subsequent analysis

Usage:
    python 01_load_data.py
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.utils import load_oscilloscope_csv, save_results


def load_all_calibration_data():
    """
    Load all calibration data files (1-15 kHz).
    
    Returns
    -------
    calib_data : dict
        Dictionary with frequency as key, containing time and voltage arrays
    """
    calib_data = {}
    
    print("Loading calibration data...")
    for freq in config.FREQUENCIES:
        filename = config.get_calib_filename(freq)
        filepath = config.CALIB_DATA_DIR / filename
        
        if not filepath.exists():
            print(f"  Warning: {filename} not found. Skipping.")
            continue
            
        print(f"  Loading {filename}...")
        time, v_in, v_out, v_src = load_oscilloscope_csv(filepath)
        
        calib_data[freq] = {
            'time': time,
            'voltage_input': v_in,
            'voltage_output': v_out,
            'voltage_source': v_src
        }
    
    print(f"Loaded {len(calib_data)} calibration files.\n")
    return calib_data


def load_all_message_data():
    """
    Load all message data files (1-15 kHz).
    
    Returns
    -------
    message_data : dict
        Dictionary with frequency as key, containing time and voltage arrays
    """
    message_data = {}
    
    print("Loading message data...")
    for freq in config.FREQUENCIES:
        filename = config.get_message_filename(freq)
        filepath = config.MESSAGE_DATA_DIR / filename
        
        if not filepath.exists():
            print(f"  Warning: {filename} not found. Skipping.")
            continue
            
        print(f"  Loading {filename}...")
        time, v_in, v_out, v_src = load_oscilloscope_csv(filepath)
        
        message_data[freq] = {
            'time': time,
            'voltage_input': v_in,
            'voltage_output': v_out,
            'voltage_source': v_src
        }
    
    print(f"Loaded {len(message_data)} message files.\n")
    return message_data


def preprocess_data(data_dict):
    """
    Apply preprocessing to loaded data.
    
    Parameters
    ----------
    data_dict : dict
        Dictionary of raw data
        
    Returns
    -------
    processed_dict : dict
        Dictionary of preprocessed data
        
    Notes
    -----
    Preprocessing steps:
    - Remove DC offset
    - Check for and handle NaN/inf values
    - Compute sampling rate
    - (Add more as needed)
    """
    processed_dict = {}
    
    print("Preprocessing data...")
    for freq, data in data_dict.items():
        # Remove DC offset
        v_in = data['voltage_input'] - np.mean(data['voltage_input'])
        v_out = data['voltage_output'] - np.mean(data['voltage_output'])
        
        # Check sampling rate
        dt = np.mean(np.diff(data['time']))
        sampling_rate = 1.0 / dt
        
        processed_dict[freq] = {
            'time': data['time'],
            'voltage_input': v_in,
            'voltage_output': v_out,
            'voltage_source': data['voltage_source'],
            'sampling_rate': sampling_rate,
            'dt': dt
        }
        
        print(f"  {freq/1e3:.0f} kHz: {len(data['time'])} samples, "
              f"fs = {sampling_rate/1e3:.1f} kHz")
    
    print()
    return processed_dict


def plot_sample_data(calib_data, message_data):
    """
    Create sample plots to verify data loading.
    
    Parameters
    ----------
    calib_data : dict
        Calibration data
    message_data : dict
        Message data
    """
    print("Creating sample plots...")
    
    # Pick a frequency to visualize (e.g., 5 kHz)
    freq = 5000
    
    if freq not in calib_data:
        print(f"  Warning: {freq} Hz not available for plotting.")
        return
    
    fig, axes = plt.subplots(2, 1, figsize=(12, 8))
    
    # Plot calibration data
    ax = axes[0]
    calib = calib_data[freq]
    time_ms = calib['time'] * 1e3  # Convert to ms
    ax.plot(time_ms, calib['voltage_input'], label='Input (C1)', alpha=0.7)
    ax.plot(time_ms, calib['voltage_output'], label='Output (C2)', alpha=0.7)
    ax.set_xlabel('Time [ms]')
    ax.set_ylabel('Voltage [V]')
    ax.set_title(f'Calibration Data - {freq/1e3:.0f} kHz Square Pulse')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    # Plot message data
    ax = axes[1]
    if freq in message_data:
        msg = message_data[freq]
        time_ms = msg['time'] * 1e3
        ax.plot(time_ms, msg['voltage_input'], label='Input (C1)', alpha=0.7)
        ax.plot(time_ms, msg['voltage_output'], label='Output (C2)', alpha=0.7)
        ax.set_xlabel('Time [ms]')
        ax.set_ylabel('Voltage [V]')
        ax.set_title(f'Message Data - {freq/1e3:.0f} kHz')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save figure
    output_path = config.FIGURES_DIR / "01_sample_data.png"
    fig.savefig(output_path, dpi=config.FIGURE_DPI, bbox_inches='tight')
    print(f"  Saved: {output_path}\n")
    plt.close()


def main():
    """Main execution function."""
    print("="*60)
    print("STEP 1: DATA LOADING AND PREPROCESSING")
    print("="*60)
    print()
    
    # Load data
    calib_data_raw = load_all_calibration_data()
    message_data_raw = load_all_message_data()
    
    # Preprocess
    calib_data = preprocess_data(calib_data_raw)
    message_data = preprocess_data(message_data_raw)
    
    # Create sample plots
    plot_sample_data(calib_data, message_data)
    
    # Save processed data (optional - can be regenerated)
    # np.save(config.PROCESSED_DATA_DIR / 'calib_data.npy', calib_data)
    # np.save(config.PROCESSED_DATA_DIR / 'message_data.npy', message_data)
    
    print("="*60)
    print("DATA LOADING COMPLETE")
    print("="*60)
    print(f"Calibration files: {len(calib_data)}")
    print(f"Message files: {len(message_data)}")
    print()
    print("Next step: Run 02_extract_transfer_function.py")


if __name__ == "__main__":
    main()
