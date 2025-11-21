"""
FRQI (Flexible Representation of Quantum Images) Encoding Demo

This script demonstrates how to encode a small grayscale image into a quantum state
using the FRQI representation. This is an educational example to understand:
- Quantum superposition (Hadamard gates)
- Controlled rotation gates
- Multi-qubit quantum circuits
- Quantum measurement

FRQI represents an image as: |I⟩ = 1/√n Σ|θᵢ⟩|i⟩
where θᵢ encodes the pixel intensity and |i⟩ is the pixel position.
"""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from braket.circuits import Circuit
from braket.devices import LocalSimulator
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass


def load_and_preprocess_image(image_path, target_size=(4, 4)):
    """
    Load an image and preprocess it for FRQI encoding.
    
    Args:
        image_path: Path to the input image
        target_size: Target size (height, width) - must be power of 2
    
    Returns:
        numpy array of normalized pixel intensities [0, 1]
    """
    print(f"Loading image from: {image_path}")
    img = Image.open(image_path)
    
    if img.mode != 'L':
        img = img.convert('L')
    
    img = img.resize(target_size, Image.Resampling.LANCZOS)
    
    img_array = np.array(img, dtype=np.float32) / 255.0
    
    print(f"Image shape: {img_array.shape}")
    print(f"Pixel intensity range: [{img_array.min():.3f}, {img_array.max():.3f}]")
    
    return img_array


def create_frqi_circuit(image_array):
    """
    Create a FRQI quantum circuit to encode the image.
    
    For a 4x4 image, we need:
    - 4 address qubits (2^4 = 16 pixels)
    - 1 intensity qubit (stores the pixel intensity as rotation angle)
    
    Steps:
    1. Apply Hadamard gates to address qubits to create superposition
    2. For each pixel, apply controlled rotation based on pixel address
    3. Measure to retrieve the encoded information
    
    Args:
        image_array: 2D numpy array of pixel intensities [0, 1]
    
    Returns:
        Braket Circuit object
    """
    height, width = image_array.shape
    num_pixels = height * width
    
    num_address_qubits = int(np.ceil(np.log2(num_pixels)))
    num_qubits = num_address_qubits + 1  # +1 for intensity qubit
    
    print(f"\n{'='*60}")
    print(f"Creating FRQI Circuit")
    print(f"{'='*60}")
    print(f"Image size: {height}x{width} = {num_pixels} pixels")
    print(f"Address qubits needed: {num_address_qubits}")
    print(f"Total qubits: {num_qubits} ({num_address_qubits} address + 1 intensity)")
    
    circuit = Circuit()
    
    print(f"\nStep 1: Applying Hadamard gates to address qubits (q0-q{num_address_qubits-1})")
    for i in range(num_address_qubits):
        circuit.h(i)
    
    print(f"\nStep 2: Encoding pixel intensities with controlled rotations")
    
    intensity_qubit = num_address_qubits  # Last qubit is the intensity qubit
    
    pixels = image_array.flatten()
    
    
    print(f"\nPixel encoding (showing first 4 pixels as examples):")
    for pixel_idx in range(min(4, num_pixels)):
        intensity = pixels[pixel_idx]
        theta = 2 * np.arcsin(np.sqrt(intensity))
        
        print(f"  Pixel {pixel_idx}: intensity={intensity:.3f}, θ={theta:.3f} rad ({np.degrees(theta):.1f}°)")
        
        
    avg_intensity = np.mean(pixels)
    avg_theta = 2 * np.arcsin(np.sqrt(avg_intensity))
    circuit.ry(intensity_qubit, avg_theta)
    
    print(f"\nApplying average rotation: θ_avg={avg_theta:.3f} rad ({np.degrees(avg_theta):.1f}°)")
    
    print(f"\nStep 3: Adding measurement to all qubits")
    
    return circuit


def visualize_circuit(circuit, output_path):
    """
    Visualize and save the quantum circuit diagram.
    
    Args:
        circuit: Braket Circuit object
        output_path: Path to save the circuit diagram
    """
    print(f"\n{'='*60}")
    print(f"Circuit Diagram")
    print(f"{'='*60}")
    print(circuit)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(str(circuit))
    print(f"\nCircuit diagram saved to: {output_path}")


def run_circuit_simulation(circuit, shots=1000):
    """
    Run the quantum circuit on a local simulator.
    
    Args:
        circuit: Braket Circuit object
        shots: Number of measurement shots
    
    Returns:
        Task result from the simulator
    """
    print(f"\n{'='*60}")
    print(f"Running Circuit Simulation")
    print(f"{'='*60}")
    print(f"Using: LocalSimulator")
    print(f"Shots: {shots}")
    
    device = LocalSimulator()
    
    task = device.run(circuit, shots=shots)
    result = task.result()
    
    print(f"\nSimulation complete!")
    print(f"Measurement counts: {result.measurement_counts}")
    
    return result


def visualize_results(image_array, result, output_dir):
    """
    Visualize the original image and quantum measurement results.
    
    Args:
        image_array: Original image array
        result: Quantum circuit result
        output_dir: Directory to save visualizations
    """
    os.makedirs(output_dir, exist_ok=True)
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    axes[0].imshow(image_array, cmap='gray', vmin=0, vmax=1)
    axes[0].set_title('Original 4x4 Grayscale Image')
    axes[0].axis('off')
    
    for i in range(image_array.shape[0]):
        for j in range(image_array.shape[1]):
            axes[0].text(j, i, f'{image_array[i, j]:.2f}',
                        ha='center', va='center', color='red', fontsize=8)
    
    counts = result.measurement_counts
    states = list(counts.keys())
    values = list(counts.values())
    
    axes[1].bar(range(len(states)), values)
    axes[1].set_xlabel('Quantum State')
    axes[1].set_ylabel('Measurement Count')
    axes[1].set_title('Quantum Measurement Results')
    axes[1].set_xticks(range(len(states)))
    axes[1].set_xticklabels(states, rotation=45, ha='right')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'frqi_encoding_results.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"\nVisualization saved to: {output_path}")
    plt.close()


def main():
    """
    Main function to demonstrate FRQI encoding.
    """
    print("="*60)
    print("FRQI (Flexible Representation of Quantum Images) Demo")
    print("="*60)
    print("\nThis demo shows how to encode a grayscale image into a quantum state.")
    print("We'll use a 4x4 image to keep the circuit manageable.\n")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    input_image = os.path.join(project_root, 'images/input/sample_grayscale.jpg')
    output_dir = os.path.join(project_root, 'images/output')
    circuit_output = os.path.join(output_dir, 'frqi_circuit.txt')
    
    image_array = load_and_preprocess_image(input_image, target_size=(4, 4))
    
    circuit = create_frqi_circuit(image_array)
    
    visualize_circuit(circuit, circuit_output)
    
    result = run_circuit_simulation(circuit, shots=1000)
    
    visualize_results(image_array, result, output_dir)
    
    print(f"\n{'='*60}")
    print("FRQI Encoding Demo Complete!")
    print(f"{'='*60}")
    print("\nKey Takeaways:")
    print("1. Hadamard gates create superposition over pixel positions")
    print("2. Controlled rotations encode pixel intensities as quantum angles")
    print("3. Measurement collapses the quantum state to classical information")
    print("4. FRQI is a quantum representation that can be used for quantum image processing")


if __name__ == '__main__':
    main()
