import warnings

from qiskit.circuit.library import n_local
from qiskit.primitives import StatevectorEstimator
from qiskit_algorithms import VQE, AdaptVQE, NumPyMinimumEigensolver
from qiskit_algorithms.optimizers import COBYLA, L_BFGS_B, SPSA
from qiskit_nature.second_q.algorithms import GroundStateEigensolver
from qiskit_nature.second_q.circuit.library import UCCSD, HartreeFock
from qiskit_nature.second_q.drivers import PySCFDriver
from qiskit_nature.second_q.mappers import InterleavedQubitMapper, JordanWignerMapper
from qiskit_nature.units import DistanceUnit

# Silence warnings about unknown solver options
warnings.filterwarnings("ignore", message="Unknown solver options: iprint")

# Silence warnings about unknown solver options
warnings.filterwarnings("ignore", message="Unknown solver options: iprint")

# PySCF driver for HeH+ molecular system
driver = PySCFDriver(
    atom="He 0 0 0; H 0 0 0.772",  # Helium-hydride ion (HeH+)
    basis="sto3g",
    charge=1,  # HeH+ has a +1 charge
    spin=0,
    unit=DistanceUnit.ANGSTROM,
)

# Solve eigenstate problem using PySCF driver
eigenstate_problem = driver.run()

# Jordan-Wigner mapping for second-quantized to qubit operator
mapper = JordanWignerMapper()
interleaved_mapper = InterleavedQubitMapper(mapper)

# Map second-quantized Hamiltonian to qubit operator
qubit_operator = interleaved_mapper.map(eigenstate_problem.hamiltonian.second_q_op())
qubits_needed = qubit_operator.num_qubits

# NumPy minimum eigensolver for reference calculation
numpy_solver = NumPyMinimumEigensolver()


# TwoLocal ansatz for VQE with different optimization algorithms
# Repetitions: r=1, 2, 3
# Rotation blocks: ry (Y-axis rotations)
# Entanglement blocks: cx (CNOT gates)
# Entanglement scheme: full (all qubit pairs entangled)

# ===== COBYLA Optimizer =====
print("\nOptimizer: COBYLA")
for r in range(1, 4):
    two_local_circuit = n_local(
        num_qubits=qubits_needed,
        rotation_blocks=["ry"],
        entanglement_blocks=["cx"],
        entanglement="full",
        reps=r,
        parameter_prefix="y",
    )

    # VQE algorithm with StatevectorEstimator and COBYLA optimizer
    another_solver = VQE(StatevectorEstimator(), two_local_circuit, COBYLA())

    # Ground state eigensolver using the quantum solver
    calculation = GroundStateEigensolver(interleaved_mapper, another_solver)

    # Solve for ground state
    result = calculation.solve(eigenstate_problem)
    ground_state_energy = result.total_energies[0]

    print(f"    Reps: {r}, Ground State Energy: {ground_state_energy:.7}")

# ===== L-BFGS-B Optimizer =====
print("\nOptimizer: L-BFGS-B")
for r in range(1, 4):
    two_local_circuit = n_local(
        num_qubits=qubits_needed,
        rotation_blocks=["ry"],
        entanglement_blocks=["cx"],
        entanglement="full",
        reps=r,
        parameter_prefix="y",
    )

    # VQE algorithm with StatevectorEstimator and L-BFGS-B optimizer
    another_solver = VQE(StatevectorEstimator(), two_local_circuit, L_BFGS_B())

    # Ground state eigensolver using the quantum solver
    calculation = GroundStateEigensolver(interleaved_mapper, another_solver)

    # Solve for ground state
    result = calculation.solve(eigenstate_problem)
    ground_state_energy = result.total_energies[0]

    print(f"    Reps: {r}, Ground State Energy: {ground_state_energy:.7}")

# ===== SPSA Optimizer =====
print("\nOptimizer: SPSA")
for r in range(1, 4):
    two_local_circuit = n_local(
        num_qubits=qubits_needed,
        rotation_blocks=["ry"],
        entanglement_blocks=["cx"],
        entanglement="full",
        reps=r,
        parameter_prefix="y",
    )

    # VQE algorithm with StatevectorEstimator and SPSA optimizer
    another_solver = VQE(StatevectorEstimator(), two_local_circuit, SPSA())

    # Ground state eigensolver using the quantum solver
    calculation = GroundStateEigensolver(interleaved_mapper, another_solver)

    # Solve for ground state
    result = calculation.solve(eigenstate_problem)
    ground_state_energy = result.total_energies[0]

    print(f"    Reps: {r}, Ground State Energy: {ground_state_energy:.7}")

print("\n")
