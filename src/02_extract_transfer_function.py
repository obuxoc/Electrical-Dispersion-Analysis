"""
Step 2: Extract transfer function H(ω) from calibration data.

This script:
1. Computes FFT of input and output calibration signals
2. Calculates transfer function H(ω) = FFT(output) / FFT(input)
3. Extracts amplitude and phase response vs frequency
4. Analyzes dispersion relation
5. Saves H(ω) for use in signal reconstruction

Usage:
    python 02_extract_transfer_function.py
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.utils import (load_oscilloscope_csv, compute_fft, 
                      compute_transfer_function, save_results, save_figure)


def extract_transfer_functions_from_calibration():
    """
    Extract transfer function from all calibration measurements.
    
    Returns
    -------
    transfer_functions : dict
        Dictionary with frequency as key, containing H(ω) data
    """
    transfer_functions = {}
    
    print("Extracting transfer functions from calibration data...")
    
    for freq in config.FREQUENCIES:
        filename = config.get_calib_filename(freq)
        filepath = config.CALIB_DATA_DIR / filename
        
        if not filepath.exists():
            print(f"  Warning: {filename} not found. Skipping.")
            continue
        
        print(f"  Processing {filename}...")
        
        # Load data
        time, v_in, v_out, v_src = load_oscilloscope_csv(filepath)
        
        # Remove DC offset
        v_in = v_in - np.mean(v_in)
        v_out = v_out - np.mean(v_out)
        
        # Compute FFT
        freqs_in, spectrum_in = compute_fft(time, v_in, window=config.WINDOW_TYPE)
        freqs_out, spectrum_out = compute_fft(time, v_out, window=config.WINDOW_TYPE)
        
        # Compute transfer function
        freqs, H = compute_transfer_function(freqs_in, spectrum_in, 
                                             freqs_out, spectrum_out)
        
        # Extract amplitude and phase
        H_amplitude = np.abs(H)
        H_phase = np.angle(H)
        
        transfer_functions[freq] = {
            'frequencies': freqs,
            'H_complex': H,
            'H_amplitude': H_amplitude,
            'H_phase': H_phase
        }
    
    print(f"Extracted transfer functions for {len(transfer_functions)} frequencies.\n")
    return transfer_functions


def plot_transfer_function(transfer_functions):
    """
    Plot transfer function amplitude and phase vs frequency.
    
    Parameters
    ----------
    transfer_functions : dict
        Dictionary of transfer function data
    """
    print("Plotting transfer functions...")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 1, figsize=(12, 10))
    
    # Plot amplitude response
    ax = axes[0]
    for carrier_freq, tf_data in transfer_functions.items():
        freqs = tf_data['frequencies']
        amplitude_db = 20 * np.log10(tf_data['H_amplitude'] + 1e-12)
        
        # Plot around harmonics of carrier frequency
        ax.plot(freqs / 1e3, amplitude_db, alpha=0.6, 
               label=f'{carrier_freq/1e3:.0f} kHz carrier')
    
    ax.set_xlabel('Frequency [kHz]')
    ax.set_ylabel('|H(ω)| [dB]')
    ax.set_title('Transfer Function - Amplitude Response')
    ax.legend(ncol=3, fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_xlim([0, 50])  # Adjust as needed
    
    # Plot phase response
    ax = axes[1]
    for carrier_freq, tf_data in transfer_functions.items():
        freqs = tf_data['frequencies']
        phase_deg = np.degrees(tf_data['H_phase'])
        
        ax.plot(freqs / 1e3, phase_deg, alpha=0.6,
               label=f'{carrier_freq/1e3:.0f} kHz carrier')
    
    ax.set_xlabel('Frequency [kHz]')
    ax.set_ylabel('arg(H(ω)) [degrees]')
    ax.set_title('Transfer Function - Phase Response')
    ax.legend(ncol=3, fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_xlim([0, 50])
    
    plt.tight_layout()
    save_figure(fig, '02_transfer_function.png')
    plt.close()


def analyze_dispersion_relation(transfer_functions):
    """
    Analyze dispersion relation from transfer function phase.
    
    Parameters
    ----------
    transfer_functions : dict
        Dictionary of transfer function data
        
    Notes
    -----
    The dispersion relation ω(k) describes how frequency relates to wavenumber.
    Phase delay gives information about group and phase velocity.
    """
    print("Analyzing dispersion relation...")
    
    # TODO: Implement dispersion analysis
    # This will involve:
    # 1. Extracting phase vs frequency
    # 2. Computing group delay: τ_g = -dφ/dω
    # 3. Comparing to theoretical dispersion relation
    # 4. Plotting phase velocity and group velocity
    
    print("  (Analysis to be implemented)\n")


def save_transfer_functions(transfer_functions):
    """
    Save transfer functions to file for later use.
    
    Parameters
    ----------
    transfer_functions : dict
        Dictionary of transfer function data
    """
    print("Saving transfer functions...")
    
    # Save as numpy file for easy loading
    output_path = config.PROCESSED_DATA_DIR / 'transfer_functions.npy'
    np.save(output_path, transfer_functions, allow_pickle=True)
    print(f"  Saved: {output_path}\n")


def main():
    """Main execution function."""
    print("="*60)
    print("STEP 2: TRANSFER FUNCTION EXTRACTION")
    print("="*60)
    print()
    
    # Extract transfer functions
    transfer_functions = extract_transfer_functions_from_calibration()
    
    # Plot results
    plot_transfer_function(transfer_functions)
    
    # Analyze dispersion
    analyze_dispersion_relation(transfer_functions)
    
    # Save for next step
    save_transfer_functions(transfer_functions)
    
    print("="*60)
    print("TRANSFER FUNCTION EXTRACTION COMPLETE")
    print("="*60)
    print(f"Transfer functions saved for {len(transfer_functions)} frequencies")
    print()
    print("Next step: Run 03_reconstruct_signal.py")


if __name__ == "__main__":
    main()
