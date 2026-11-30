import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.primitives import StatevectorEstimator
from scipy.optimize import minimize

from givens_rotations import GivensRotations
from hamiltonian import HeH_HAMILTONIAN

# Helium-hydride (HeH) molecule Hamiltonian instance
my_helium_hydride_hamiltonian = HeH_HAMILTONIAN()

# Number of qubits used in the Givens ansatz
number_of_qubits_for_givens_ansatz = my_helium_hydride_hamiltonian.num_qubits


# Initialize 4-qubit quantum circuit for VQE calculation
ansatz_circuit = QuantumCircuit(4)

# Initial X-gate excitations on qubits 0 and 1
ansatz_circuit.x(0)
ansatz_circuit.x(1)

# Define Givens rotation parameters
theta1 = Parameter("θ1")
theta2 = Parameter("θ2")
theta3 = Parameter("θ3")

# Create Givens rotation gates for parameterized optimization
givens_gate_1_theta_one = GivensRotations.G1_ROTATION(theta1)
givens_gate_1_theta_two = GivensRotations.G1_ROTATION(theta2)
givens_gate_2_theta_three = GivensRotations.G2_ROTATION(theta3)

# Compose Givens rotation gates onto the circuit
ansatz_circuit = ansatz_circuit.compose(givens_gate_1_theta_one, [0, 2])
ansatz_circuit = ansatz_circuit.compose(givens_gate_1_theta_two, [1, 3])
ansatz_circuit = ansatz_circuit.compose(givens_gate_2_theta_three, ansatz_circuit.qubits)


def PARAMETERIZED_CIRCUIT(params):
    """Execute parameterized VQE circuit and return energy expectation value.

    This function constructs a parameterized quantum circuit using the Givens ansatz,
    evaluates it using the StatevectorEstimator, and returns the computed energy.

    Args:
        params: Array of Givens rotation angles (theta1, theta2, theta3).

    Returns:
        float: Energy expectation value from the quantum circuit evaluation.
    """
    primitive_unified_block = (ansatz_circuit, my_helium_hydride_hamiltonian, params)

    estimator = StatevectorEstimator()

    job = estimator.run([primitive_unified_block])
    result = job.result()
    energy = result[0].data.evs
    return energy


# Initial guess for Givens rotation angles (all zeros)
initial_guess = np.zeros(3)

# Perform Nelder-Mead optimization to find minimum energy
optimization = minimize(PARAMETERIZED_CIRCUIT, initial_guess, method="Nelder-Mead")

# Extract optimal parameters and corresponding energy
min_angles = optimization.x
min_energy = optimization.fun


# Output optimization results
print(f"Minimum Energy: {min_energy:.10} Hartree")
print(f"Optimal Angles: {min_angles}")
