import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.primitives import StatevectorEstimator

from givens_rotations import GivensRotations
from hamiltonian import HeH_HAMILTONIAN

from scipy.optimize import minimize

my_helium_hydride_hamiltonian = HeH_HAMILTONIAN()
number_of_qubits_for_givens_ansatz = my_helium_hydride_hamiltonian.num_qubits


ansatz_circuit = QuantumCircuit(4)

ansatz_circuit.x(0)
ansatz_circuit.x(1)

theta1 = Parameter("θ1")
theta2 = Parameter("θ2")
theta3 = Parameter("θ3")

# first_givens_gate_G1 = XXPlusYYGate(theta = 2*theta1, beta = 0, label="G1(θ1)")
# second_givens_gate_G1 = XXPlusYYGate(theta = 2*theta2, beta = 0, label="G1(θ2)")
#
# ansatz_circuit = ansatz_circuit.compose(first_givens_gate_G1, [0, 2])
# ansatz_circuit = ansatz_circuit.compose(second_givens_gate_G1, [1, 3])

givens_gate_1_theta_one = GivensRotations.G1_ROTATION(theta1)
givens_gate_1_theta_two = GivensRotations.G1_ROTATION(theta2)
givens_gate_2_theta_three = GivensRotations.G2_ROTATION(theta3)

ansatz_circuit = ansatz_circuit.compose(givens_gate_1_theta_one, [0, 2])
ansatz_circuit = ansatz_circuit.compose(givens_gate_1_theta_two, [1, 3])
ansatz_circuit = ansatz_circuit.compose(givens_gate_2_theta_three, ansatz_circuit.qubits)


print(ansatz_circuit.draw("text"))


def PARAMETERIZED_CIRCUIT(params):
    primitive_unified_block = (ansatz_circuit, my_helium_hydride_hamiltonian, params)

    estimator = StatevectorEstimator()

    job = estimator.run([primitive_unified_block])
    result = job.result()
    energy = result[0].data.evs
    return energy


initial_guess = np.zeros(3)
optimization = minimize(PARAMETERIZED_CIRCUIT, initial_guess, method="Nelder-Mead")
min_angles = optimization.x
min_energy = optimization.fun


print(f"Minimum Energy: {min_energy}")
print(f"Angles: {min_angles}")
