# Quantum Image Processing with Amazon Braket

A comprehensive educational project demonstrating quantum computing concepts through image processing. This project uses Amazon Braket Python SDK to convert grayscale images to color using quantum circuits.

**Learning Objectives:**
- Understand fundamental quantum gates and their operations
- Learn how to build quantum circuits
- See practical applications of quantum computing
- Explore quantum image processing techniques

## Table of Contents

1. [Introduction to Quantum Computing](#introduction-to-quantum-computing)
2. [Quantum Gates Explained](#quantum-gates-explained)
3. [Quantum Circuits](#quantum-circuits)
4. [Project Overview](#project-overview)
5. [Installation & Setup](#installation--setup)
6. [Running the Demos](#running-the-demos)
7. [Understanding the Code](#understanding-the-code)
8. [Advanced Topics](#advanced-topics)
9. [Troubleshooting](#troubleshooting)

---

## Introduction to Quantum Computing

### What is a Qubit?

A **qubit** (quantum bit) is the basic unit of quantum information. Unlike classical bits that can only be 0 or 1, qubits can exist in a **superposition** of both states simultaneously.

**Mathematical Representation:**
```
|ψ⟩ = α|0⟩ + β|1⟩
```

Where:
- `|0⟩` and `|1⟩` are the basis states (like classical 0 and 1)
- `α` and `β` are complex probability amplitudes
- `|α|² + |β|² = 1` (probabilities must sum to 1)

**Example:**
```
|ψ⟩ = (1/√2)|0⟩ + (1/√2)|1⟩
```
This qubit has 50% probability of being measured as 0 and 50% as 1.

### Key Quantum Concepts

1. **Superposition**: A qubit can be in multiple states at once until measured
2. **Entanglement**: Qubits can be correlated in ways impossible for classical bits
3. **Measurement**: Observing a qubit collapses it to either |0⟩ or |1⟩
4. **Interference**: Quantum amplitudes can add or cancel, affecting probabilities

---

## Quantum Gates Explained

Quantum gates are operations that manipulate qubits. They are the building blocks of quantum circuits.

### 1. Hadamard Gate (H)

**Purpose**: Creates equal superposition from a definite state

**Matrix Representation:**
```
H = (1/√2) [ 1   1 ]
           [ 1  -1 ]
```

**Effect:**
```
H|0⟩ = (1/√2)(|0⟩ + |1⟩)  →  50% chance of 0, 50% chance of 1
H|1⟩ = (1/√2)(|0⟩ - |1⟩)  →  50% chance of 0, 50% chance of 1 (with phase)
```

**Visual Representation:**
```
Before:  |0⟩ ────────────  (100% in state 0)
After:   |0⟩ ──[H]────── (50% in state 0, 50% in state 1)
```

**Use in Image Processing**: Creates superposition over all pixel positions, allowing parallel processing of all pixels simultaneously.

**Example Code:**
```python
from braket.circuits import Circuit

circuit = Circuit()
circuit.h(0)  # Apply Hadamard to qubit 0
```

### 2. Pauli-X Gate (X)

**Purpose**: Quantum NOT gate - flips |0⟩ to |1⟩ and vice versa

**Matrix Representation:**
```
X = [ 0  1 ]
    [ 1  0 ]
```

**Effect:**
```
X|0⟩ = |1⟩
X|1⟩ = |0⟩
```

**Visual Representation:**
```
|0⟩ ──[X]──  →  |1⟩
|1⟩ ──[X]──  →  |0⟩
```

**Use in Image Processing**: Inverts pixel values or prepares specific states.

**Example Code:**
```python
circuit.x(0)  # Apply X gate to qubit 0
```

### 3. Rotation Gates (RY, RZ)

**Purpose**: Rotate qubit state by a specific angle

**RY Gate (Rotation around Y-axis):**
```
RY(θ) = [ cos(θ/2)  -sin(θ/2) ]
        [ sin(θ/2)   cos(θ/2) ]
```

**Effect:**
```
RY(θ)|0⟩ = cos(θ/2)|0⟩ + sin(θ/2)|1⟩
```

**Visual Representation:**
```
θ = 0°:    |0⟩ ──[RY(0)]──   →  |0⟩  (no change)
θ = 90°:   |0⟩ ──[RY(π/2)]── →  (1/√2)(|0⟩ + |1⟩)  (equal superposition)
θ = 180°:  |0⟩ ──[RY(π)]──   →  |1⟩  (complete flip)
```

**Use in Image Processing**: Encodes pixel intensity as rotation angle. Brighter pixels → larger rotation angles.

**Example Code:**
```python
import numpy as np

# Encode pixel intensity (0.7) as rotation angle
intensity = 0.7
theta = np.pi * intensity  # θ = 126°
circuit.ry(0, theta)
```

**RZ Gate (Rotation around Z-axis):**
```
RZ(θ) = [ e^(-iθ/2)     0      ]
        [    0       e^(iθ/2)  ]
```

**Effect**: Adds phase to the |1⟩ component (doesn't affect measurement probabilities directly, but important for interference)

### 4. CNOT Gate (Controlled-NOT)

**Purpose**: Creates entanglement between two qubits

**How it works:**
- If control qubit is |0⟩ → do nothing to target qubit
- If control qubit is |1⟩ → apply X gate to target qubit

**Matrix Representation (2-qubit gate):**
```
CNOT = [ 1  0  0  0 ]
       [ 0  1  0  0 ]
       [ 0  0  0  1 ]
       [ 0  0  1  0 ]
```

**Visual Representation:**
```
Control: ──●──
           │
Target:  ──⊕──

Where ● is control and ⊕ is NOT operation
```

**Truth Table:**
```
Control | Target (before) | Target (after)
--------|-----------------|---------------
   0    |       0         |       0
   0    |       1         |       1
   1    |       0         |       1  (flipped!)
   1    |       1         |       0  (flipped!)
```

**Use in Image Processing**: Transfers information from intensity qubit to color qubits, creating correlations between pixel brightness and color.

**Example Code:**
```python
circuit.cnot(0, 1)  # Control: qubit 0, Target: qubit 1
```

### 5. Controlled Rotation Gates

**Purpose**: Apply rotation only when control qubit is |1⟩

**Visual Representation:**
```
Control: ──●──
           │
Target:  ──[RY(θ)]──
```

**Effect:**
- If control = |0⟩: target unchanged
- If control = |1⟩: apply RY(θ) to target

**Use in Image Processing**: Conditionally applies color transformations based on pixel intensity.

### 6. Measurement

**Purpose**: Collapse quantum state to classical bit (0 or 1)

**Visual Representation:**
```
Qubit: ──[Gates]──[M]──  →  Classical bit (0 or 1)
```

**Effect**: 
- Quantum state |ψ⟩ = α|0⟩ + β|1⟩
- Measurement gives:
  - 0 with probability |α|²
  - 1 with probability |β|²

**Important**: Measurement is irreversible and destroys superposition!

---

## Quantum Circuits

A **quantum circuit** is a sequence of quantum gates applied to qubits, followed by measurements.

### Circuit Diagram Notation

```
q0: ──[H]────●─────[RY(θ)]──[M]──
              │
q1: ──[X]────⊕─────────────[M]──
```

**Reading the diagram:**
- Each horizontal line represents a qubit
- Gates are applied left to right (time flows →)
- Vertical lines show gates acting on multiple qubits
- [M] indicates measurement

### Example: Creating Entanglement

**Goal**: Create a Bell state (maximally entangled state)

**Circuit:**
```
q0: ──[H]────●──[M]──
              │
q1: ──────────⊕──[M]──
```

**Step-by-step:**
1. Start: `|00⟩` (both qubits in state 0)
2. Apply H to q0: `(1/√2)(|0⟩ + |1⟩)|0⟩ = (1/√2)(|00⟩ + |10⟩)`
3. Apply CNOT: `(1/√2)(|00⟩ + |11⟩)` ← **Entangled!**
4. Measure: Get either 00 or 11 (never 01 or 10)

**Code:**
```python
from braket.circuits import Circuit

circuit = Circuit()
circuit.h(0)        # Hadamard on qubit 0
circuit.cnot(0, 1)  # CNOT with control=0, target=1
```

---

## Project Overview

This project contains two educational demos:

### Demo 1: FRQI Encoding (4x4 Image)

**What it does**: Encodes a small grayscale image into a quantum state using FRQI (Flexible Representation of Quantum Images).

**Quantum Concepts Demonstrated:**
- Superposition (Hadamard gates)
- Amplitude encoding (rotation gates)
- Multi-qubit circuits

**Circuit Structure:**
```
Address qubits (create superposition over pixel positions):
q0: ──[H]────●────────────────
q1: ──[H]────│────●───────────
q2: ──[H]────│────│────●──────
q3: ──[H]────│────│────│────●─
              │    │    │    │
Intensity qubit (stores pixel brightness):
q4: ──────────[RY(θ₀)]─[RY(θ₁)]─[RY(θ₂)]─[RY(θ₃)]──
```

**Key Insight**: The Hadamard gates create superposition over all 16 pixel positions (2^4 = 16), allowing the quantum circuit to "process" all pixels in parallel!

### Demo 2: Quantum Pseudo-Colorization (16x16 Image)

**What it does**: Converts grayscale pixels to colors using quantum circuits.

**Quantum Concepts Demonstrated:**
- Encoding classical data as quantum rotations
- Controlled gates for information transfer
- Measurement and probability
- Quantum-classical hybrid processing

**Circuit Structure (per pixel):**
```
Intensity qubit:
q0: ──[RY(π·intensity)]────●────●─────────
                            │    │
Color bit 1:                │    │
q1: ────────────────────────⊕────[RY(θ₁)]──●──[M]──
                                            │
Color bit 2:                                │
q2: ────────────────────────────────────────⊕──[M]──
```

**How it works:**
1. Encode grayscale intensity as rotation angle on q0
2. Use CNOT to entangle q0 with color qubits q1 and q2
3. Apply additional rotations to create color variation
4. Measure q1 and q2 to get 2-bit color code (00, 01, 10, 11)
5. Map color code to RGB values from palette

---

## Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/sunkaramallikarjuna369/quantumlearning.git
cd quantumlearning
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Installed packages:**
- `amazon-braket-sdk`: Amazon Braket Python SDK
- `amazon-braket-default-simulator`: Local quantum simulator (free!)
- `pillow`: Image processing
- `numpy`: Numerical computations
- `matplotlib`: Visualization
- `tqdm`: Progress bars

### Step 4: Verify Installation

```bash
python -c "from braket.circuits import Circuit; from braket.devices import LocalSimulator; print('✓ Amazon Braket installed successfully!')"
```

---

## Running the Demos

### Demo 1: FRQI Encoding

This demo shows how to encode a 4x4 grayscale image into a quantum state.

```bash
cd src
python frqi_encoding.py
```

**What you'll see:**
1. Image loading and preprocessing
2. Circuit creation with detailed explanations
3. Quantum simulation results
4. Visualizations saved to `images/output/`

**Output files:**
- `images/output/frqi_circuit.txt`: Circuit diagram
- `images/output/frqi_encoding_results.png`: Visualization

**Expected runtime**: ~5-10 seconds

### Demo 2: Quantum Colorization

This demo colorizes a 16x16 grayscale image using quantum circuits.

```bash
python quantum_colorization.py
```

**What you'll see:**
1. Image preprocessing
2. Example circuit explanation
3. Progress bar showing pixel-by-pixel processing
4. Before/after comparison

**Output files:**
- `images/output/colorization_circuit.txt`: Example circuit
- `images/output/quantum_colorization_results.png`: Side-by-side comparison
- `images/output/grayscale_input.png`: Input image
- `images/output/quantum_colorized_output.png`: Colorized output

**Expected runtime**: ~2-5 minutes (depends on image size and shots)

**Color Palette:**
- `00` (binary) → Blue RGB(0, 0, 255)
- `01` (binary) → Green RGB(0, 255, 0)
- `10` (binary) → Yellow RGB(255, 255, 0)
- `11` (binary) → Red RGB(255, 0, 0)

---

## Understanding the Code

### FRQI Encoding Explained

**File**: `src/frqi_encoding.py`

**Key Function**: `create_frqi_circuit(image_array)`

```python
# Step 1: Create superposition over pixel positions
for i in range(num_address_qubits):
    circuit.h(i)  # Apply Hadamard to each address qubit

# Step 2: Encode pixel intensities
for pixel_idx in range(num_pixels):
    intensity = pixels[pixel_idx]
    theta = 2 * np.arcsin(np.sqrt(intensity))
    # Apply controlled rotation based on pixel position
    # (simplified in demo for educational purposes)
```

**Why this works:**
- Hadamard gates create uniform superposition: `(1/√16)Σ|i⟩` for i=0 to 15
- Each pixel position |i⟩ gets its own rotation angle θᵢ
- The quantum state encodes all 16 pixels simultaneously!

### Quantum Colorization Explained

**File**: `src/quantum_colorization.py`

**Key Function**: `create_colorization_circuit(intensity)`

```python
# Step 1: Encode intensity
theta_intensity = np.pi * intensity
circuit.ry(0, theta_intensity)

# Step 2: Transfer to color qubits
circuit.cnot(0, 1)  # Entangle with color bit 1
circuit.ry(1, theta_color1)

circuit.cnot(0, 2)  # Entangle with color bit 2
circuit.ry(2, theta_color2)

# Step 3: Create interference
circuit.cnot(1, 2)
```

**Why this works:**
- RY rotation encodes intensity as quantum amplitude
- CNOT gates transfer information to color qubits
- Different rotation angles create different color mappings
- Measurement probabilities determine final color

**Example**: For intensity = 0.7 (bright pixel)
1. `RY(0.7π)` on q0 → high probability of |1⟩
2. CNOT transfers this to q1 and q2
3. Additional rotations bias toward certain colors
4. Measurement likely gives `11` → Red (bright colors for bright pixels)

---

## Advanced Topics

### 1. Multi-Controlled Gates

**Challenge**: How do we apply a rotation only when address qubits match a specific pixel?

**Example**: Apply rotation only when address = `0101` (pixel 5)

**Solution**: Use multi-controlled gates with X gates for bit flipping

```python
# Pseudo-code for pixel 5 (binary: 0101)
circuit.x(0)  # Flip bit 0 (we want 0, not 1)
circuit.x(2)  # Flip bit 2 (we want 0, not 1)
# Now apply controlled rotation when all qubits are 1
# (which corresponds to original address 0101)
```

**Note**: Full implementation requires gate decomposition or ancilla qubits.

### 2. Quantum Measurement and Probability

**Key Concept**: Measurement is probabilistic!

**Example**: State `|ψ⟩ = 0.6|0⟩ + 0.8|1⟩`
- Probability of measuring 0: `|0.6|² = 0.36` (36%)
- Probability of measuring 1: `|0.8|² = 0.64` (64%)

**In our colorization**:
- We run multiple "shots" (measurements)
- More shots → more accurate probability estimation
- 500-1000 shots per pixel is usually sufficient

### 3. Quantum Advantage?

**Important Note**: This project is **educational**, not practical!

**Why classical is better for colorization:**
- Classical algorithms are faster and more accurate
- Quantum advantage requires specific problem structures
- Current quantum hardware has noise and errors

**Where quantum helps:**
- Certain optimization problems
- Quantum simulation
- Cryptography
- Machine learning (in research)

**Our goal**: Learn quantum concepts through a visual, intuitive example!

### 4. Using AWS Quantum Hardware (Optional)

**Warning**: Running on real quantum hardware or managed simulators costs money!

**To use AWS SV1 simulator:**

```python
from braket.aws import AwsDevice

# Configure AWS credentials first
device = AwsDevice("arn:aws:braket:::device/quantum-simulator/amazon/sv1")

# Run circuit (costs ~$0.075 per task + $0.00145 per shot)
task = device.run(circuit, shots=1000)
result = task.result()
```

**Prerequisites:**
1. AWS account with Braket access
2. AWS credentials configured (`aws configure`)
3. Sufficient AWS credits or payment method

**Cost estimate** (as of 2024):
- SV1 simulator: ~$0.075 per task + $0.00145 per shot
- For our colorization (256 pixels × 500 shots): ~$200-300
- **Recommendation**: Stick with LocalSimulator for learning!

---

## Troubleshooting

### Windows-Specific Issues

#### Issue: UnicodeEncodeError when saving circuit diagrams

**Error message:**
```
UnicodeEncodeError: 'charmap' codec can't encode character '\u2500' in position X
```

**Cause**: Windows uses cp1252 encoding by default, which doesn't support Unicode box-drawing characters in circuit diagrams.

**Solution 1** (Recommended): The scripts have been updated to use UTF-8 encoding automatically. Make sure you're using the latest version.

**Solution 2**: If you still see console output issues, set UTF-8 encoding before running:

**Command Prompt (cmd.exe):**
```cmd
chcp 65001
python frqi_encoding.py
```

**PowerShell:**
```powershell
$env:PYTHONUTF8=1
python frqi_encoding.py
```

**Permanent fix** (add to system environment variables):
- Variable: `PYTHONUTF8`
- Value: `1`

**Solution 3**: View circuit diagram files in a UTF-8 compatible editor:
- VS Code (default UTF-8)
- Notepad++ (set encoding to UTF-8)
- Windows Notepad (Windows 10+, default UTF-8)

### General Issues

### Issue: "ModuleNotFoundError: No module named 'braket'"

**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "ImportError: cannot import name 'LocalSimulator'"

**Solution**: Install the local simulator
```bash
pip install amazon-braket-default-simulator
```

### Issue: Colorization is very slow

**Solutions**:
1. Reduce image size: Change `target_size=(8, 8)` in code
2. Reduce shots: Change `shots=100` (less accurate but faster)
3. Use fewer pixels for testing

### Issue: Circuit diagrams not displaying properly

**Solution**: Circuit diagrams are text-based. View them in a monospace font editor or terminal.

### Issue: "AWS credentials not found" (when trying AWS devices)

**Solution**: 
```bash
aws configure
# Enter your AWS Access Key ID, Secret Access Key, and region
```

Or stick with LocalSimulator (no AWS account needed)!

### Issue: Out of memory errors

**Solution**: 
- Reduce image size (fewer pixels = fewer circuits)
- Reduce shots per pixel
- Close other applications

---

## Learning Path

### Beginner (You are here!)

1. ✓ Run both demos
2. ✓ Read the quantum gates section
3. ✓ Understand circuit diagrams
4. ✓ Modify color palette in `quantum_colorization.py`
5. ✓ Try different rotation angles

### Intermediate

1. Modify the circuit to use 8 colors (3 color qubits instead of 2)
2. Implement different gate sequences (try RZ gates)
3. Experiment with different image sizes
4. Add more quantum gates (T gate, S gate)
5. Visualize measurement probability distributions

### Advanced

1. Implement full FRQI with multi-controlled gates
2. Try NEQR (Novel Enhanced Quantum Representation)
3. Implement quantum edge detection
4. Use quantum amplitude amplification
5. Explore quantum machine learning for image classification

---

## Additional Resources

### Quantum Computing Basics
- [IBM Quantum Learning](https://learning.quantum.ibm.com/)
- [Microsoft Quantum Katas](https://github.com/microsoft/QuantumKatas)
- [Qiskit Textbook](https://qiskit.org/textbook/)

### Amazon Braket
- [Amazon Braket Documentation](https://docs.aws.amazon.com/braket/)
- [Braket Python SDK](https://github.com/aws/amazon-braket-sdk-python)
- [Braket Examples](https://github.com/aws/amazon-braket-examples)

### Quantum Image Processing
- FRQI Paper: "Flexible Representation of Quantum Images" (Le et al., 2011)
- NEQR Paper: "Novel Enhanced Quantum Representation" (Zhang et al., 2013)
- Quantum Image Processing Survey: [arXiv:1801.01465](https://arxiv.org/abs/1801.01465)

### Books
- "Quantum Computing: An Applied Approach" by Jack Hidary
- "Programming Quantum Computers" by Eric Johnston et al.
- "Quantum Computation and Quantum Information" by Nielsen & Chuang (advanced)

---

## Project Structure

```
quantumlearning/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .gitignore                         # Git ignore rules
│
├── src/                               # Source code
│   ├── frqi_encoding.py              # FRQI demo (4x4 image)
│   └── quantum_colorization.py       # Colorization demo (16x16 image)
│
├── images/
│   ├── input/                        # Input images
│   │   └── sample_grayscale.jpg     # Sample grayscale image
│   └── output/                       # Generated outputs (not in git)
│       ├── frqi_circuit.txt
│       ├── frqi_encoding_results.png
│       ├── colorization_circuit.txt
│       ├── quantum_colorization_results.png
│       ├── grayscale_input.png
│       └── quantum_colorized_output.png
│
└── notebooks/                        # Jupyter notebooks (optional)
```

---

## Contributing

This is an educational project! Contributions are welcome:

1. Fork the repository
2. Create a feature branch
3. Add your improvements
4. Submit a pull request

**Ideas for contributions:**
- More quantum gates demonstrations
- Different image processing algorithms
- Interactive Jupyter notebooks
- Additional visualizations
- Performance optimizations

---

## License

This project is for educational purposes. Feel free to use and modify for learning!

---

## Acknowledgments

- **Amazon Braket** team for the excellent quantum computing platform
- **Quantum image processing** researchers for FRQI and NEQR representations
- **Open source community** for Python libraries (NumPy, Pillow, Matplotlib)

---

## Summary: Key Takeaways

### Quantum Gates You Learned

1. **Hadamard (H)**: Creates superposition
2. **Pauli-X (X)**: Quantum NOT gate
3. **RY/RZ**: Rotation gates for encoding data
4. **CNOT**: Creates entanglement
5. **Measurement**: Collapses quantum state to classical bit

### Quantum Concepts You Explored

1. **Superposition**: Qubits can be in multiple states simultaneously
2. **Entanglement**: Qubits can be correlated in quantum ways
3. **Measurement**: Probabilistic collapse to classical states
4. **Quantum Circuits**: Sequences of gates that process quantum information

### Practical Skills You Gained

1. Using Amazon Braket Python SDK
2. Building quantum circuits
3. Running quantum simulations locally
4. Visualizing quantum results
5. Understanding quantum-classical hybrid algorithms

---

**Happy Quantum Computing! 🚀**

*Remember: Quantum computing is still emerging. This project teaches concepts through a fun, visual example. The real power of quantum computing will come from solving problems that are intractable for classical computers!*
