"""
Quantum Pseudo-Colorization Demo

This script demonstrates quantum-inspired colorization of grayscale images.
For each pixel, we create a small quantum circuit that:
1. Encodes the grayscale intensity as a rotation angle
2. Uses controlled rotations to generate color information
3. Measures to get discrete color values

This is an educational example to understand:
- Rotation gates (RY, RZ)
- Controlled gates (CNOT, controlled rotations)
- Quantum measurement and probability
- How quantum circuits can process classical data
"""

import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from braket.circuits import Circuit
from braket.devices import LocalSimulator
from tqdm import tqdm
import os
import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass


COLOR_PALETTE = {
    '00': np.array([0, 0, 255]),      # Blue
    '01': np.array([0, 255, 0]),      # Green
    '10': np.array([255, 255, 0]),    # Yellow
    '11': np.array([255, 0, 0])       # Red
}


def load_and_preprocess_image(image_path, target_size=(16, 16)):
    """
    Load an image and preprocess it for quantum colorization.
    
    Args:
        image_path: Path to the input image
        target_size: Target size (height, width)
    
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


def create_colorization_circuit(intensity):
    """
    Create a quantum circuit for colorizing a single pixel.
    
    Circuit structure (3 qubits):
    - q0: Intensity qubit (encodes grayscale value)
    - q1: Color bit 1
    - q2: Color bit 2
    
    The circuit works as follows:
    1. Apply RY rotation to q0 based on intensity
    2. Apply controlled rotations from q0 to q1 and q2
    3. Apply additional rotations to create color variation
    4. Measure q1 and q2 to get 2-bit color index
    
    Args:
        intensity: Grayscale intensity value [0, 1]
    
    Returns:
        Braket Circuit object
    """
    circuit = Circuit()
    
    theta_intensity = np.pi * intensity
    circuit.ry(0, theta_intensity)
    
    
    theta_color1 = np.pi * (0.5 + 0.5 * intensity)
    circuit.cnot(0, 1)  # Entangle q0 and q1
    circuit.ry(1, theta_color1)
    
    theta_color2 = np.pi * (0.3 + 0.7 * intensity)
    circuit.cnot(0, 2)  # Entangle q0 and q2
    circuit.ry(2, theta_color2)
    
    circuit.cnot(1, 2)
    
    return circuit


def simulate_pixel_colorization(intensity, shots=1000):
    """
    Simulate the quantum colorization circuit for a single pixel.
    
    Args:
        intensity: Grayscale intensity value [0, 1]
        shots: Number of measurement shots
    
    Returns:
        Most probable 2-bit color code as string
    """
    circuit = create_colorization_circuit(intensity)
    
    device = LocalSimulator()
    task = device.run(circuit, shots=shots)
    result = task.result()
    
    counts = result.measurement_counts
    
    color_counts = {}
    for state, count in counts.items():
        if len(state) >= 2:
            color_bits = state[-2:]  # Get last 2 bits (q1, q0)
            color_code = color_bits[::-1] if len(color_bits) == 2 else '00'
            color_counts[color_code] = color_counts.get(color_code, 0) + count
    
    if color_counts:
        most_probable_color = max(color_counts.items(), key=lambda x: x[1])[0]
    else:
        most_probable_color = '00'
    
    return most_probable_color


def colorize_image(grayscale_image, shots=1000):
    """
    Colorize an entire grayscale image using quantum circuits.
    
    Args:
        grayscale_image: 2D numpy array of grayscale intensities [0, 1]
        shots: Number of measurement shots per pixel
    
    Returns:
        3D numpy array of RGB color image
    """
    height, width = grayscale_image.shape
    color_image = np.zeros((height, width, 3), dtype=np.uint8)
    
    print(f"\n{'='*60}")
    print(f"Quantum Colorization Process")
    print(f"{'='*60}")
    print(f"Processing {height}x{width} = {height*width} pixels")
    print(f"Each pixel uses a 3-qubit quantum circuit")
    print(f"Measurement shots per pixel: {shots}")
    print(f"\nColor Palette:")
    for code, rgb in COLOR_PALETTE.items():
        print(f"  {code}: RGB{tuple(rgb)}")
    
    print(f"\nProcessing pixels...")
    for i in tqdm(range(height), desc="Rows"):
        for j in range(width):
            intensity = grayscale_image[i, j]
            
            color_code = simulate_pixel_colorization(intensity, shots=shots)
            
            rgb_color = COLOR_PALETTE.get(color_code, COLOR_PALETTE['00'])
            color_image[i, j] = rgb_color
    
    print(f"\nColorization complete!")
    
    return color_image


def visualize_quantum_circuit_example(output_dir):
    """
    Create and visualize an example quantum colorization circuit.
    
    Args:
        output_dir: Directory to save the circuit diagram
    """
    print(f"\n{'='*60}")
    print(f"Example Quantum Circuit for Single Pixel")
    print(f"{'='*60}")
    
    example_intensity = 0.7
    circuit = create_colorization_circuit(example_intensity)
    
    print(f"\nCircuit for pixel with intensity = {example_intensity}")
    print(f"\nCircuit Structure:")
    print(f"  q0: Intensity qubit (encodes grayscale value)")
    print(f"  q1: Color bit 1")
    print(f"  q2: Color bit 2")
    print(f"\nGates Applied:")
    print(f"  1. RY(θ) on q0: Encodes intensity as rotation angle")
    print(f"  2. CNOT(q0, q1): Entangles intensity with color bit 1")
    print(f"  3. RY(θ₁) on q1: Rotates color bit 1")
    print(f"  4. CNOT(q0, q2): Entangles intensity with color bit 2")
    print(f"  5. RY(θ₂) on q2: Rotates color bit 2")
    print(f"  6. CNOT(q1, q2): Creates interference between color bits")
    
    print(f"\n{circuit}")
    
    os.makedirs(output_dir, exist_ok=True)
    circuit_path = os.path.join(output_dir, 'colorization_circuit.txt')
    with open(circuit_path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f"Example Quantum Colorization Circuit\n")
        f.write(f"Pixel intensity: {example_intensity}\n")
        f.write(f"{'='*60}\n\n")
        f.write(str(circuit))
    
    print(f"\nCircuit diagram saved to: {circuit_path}")


def visualize_results(grayscale_image, color_image, output_dir):
    """
    Visualize the grayscale input and colorized output.
    
    Args:
        grayscale_image: Original grayscale image
        color_image: Quantum-colorized image
        output_dir: Directory to save visualizations
    """
    os.makedirs(output_dir, exist_ok=True)
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    axes[0].imshow(grayscale_image, cmap='gray', vmin=0, vmax=1)
    axes[0].set_title('Original Grayscale Image')
    axes[0].axis('off')
    
    axes[1].imshow(color_image)
    axes[1].set_title('Quantum-Colorized Image')
    axes[1].axis('off')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'quantum_colorization_results.png')
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"\nVisualization saved to: {output_path}")
    plt.close()
    
    grayscale_path = os.path.join(output_dir, 'grayscale_input.png')
    color_path = os.path.join(output_dir, 'quantum_colorized_output.png')
    
    Image.fromarray((grayscale_image * 255).astype(np.uint8), mode='L').save(grayscale_path)
    Image.fromarray(color_image, mode='RGB').save(color_path)
    
    print(f"Grayscale image saved to: {grayscale_path}")
    print(f"Colorized image saved to: {color_path}")


def main():
    """
    Main function to demonstrate quantum colorization.
    """
    print("="*60)
    print("Quantum Pseudo-Colorization Demo")
    print("="*60)
    print("\nThis demo shows how quantum circuits can colorize grayscale images.")
    print("Each pixel is processed by a 3-qubit quantum circuit that:")
    print("  1. Encodes grayscale intensity as a quantum rotation")
    print("  2. Uses controlled gates to generate color information")
    print("  3. Measures to get a discrete color from a 4-color palette\n")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    input_image = os.path.join(project_root, 'images/input/sample_grayscale.jpg')
    output_dir = os.path.join(project_root, 'images/output')
    
    grayscale_image = load_and_preprocess_image(input_image, target_size=(16, 16))
    
    visualize_quantum_circuit_example(output_dir)
    
    color_image = colorize_image(grayscale_image, shots=500)
    
    visualize_results(grayscale_image, color_image, output_dir)
    
    print(f"\n{'='*60}")
    print("Quantum Colorization Demo Complete!")
    print(f"{'='*60}")
    print("\nKey Takeaways:")
    print("1. Rotation gates (RY) encode classical data as quantum states")
    print("2. CNOT gates create entanglement between qubits")
    print("3. Controlled rotations transfer information between qubits")
    print("4. Measurement converts quantum probabilities to classical colors")
    print("5. Different rotation angles create different color mappings")
    print("\nNote: This is a pedagogical example. Classical colorization")
    print("methods are more practical, but this demonstrates quantum concepts!")


if __name__ == '__main__':
    main()
