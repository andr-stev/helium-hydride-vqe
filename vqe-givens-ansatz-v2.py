from qiskit.primitives import StatevectorEstimator
from qiskit_algorithms import VQE, NumPyMinimumEigensolver
from qiskit_algorithms.optimizers import SLSQP
from qiskit_nature.second_q.algorithms import GroundStateEigensolver
from qiskit_nature.second_q.circuit.library import UCCSD, HartreeFock
from qiskit_nature.second_q.drivers import PySCFDriver
from qiskit_nature.second_q.mappers import InterleavedQubitMapper, JordanWignerMapper
from qiskit_nature.units import DistanceUnit

# PySCF driver for generating electronic structure problem
# HeH+ molecule: Helium at origin, Hydrogen at 0.772 Å
# Uses sto-3G basis set with +1 charge and spin-0
driver = PySCFDriver(
    atom="He 0 0 0; H 0 0 0.772",  # HeH+ molecule
    basis="sto3g",
    charge=1,  # HeH+ has a +1 charge
    spin=0,
    unit=DistanceUnit.ANGSTROM,
)

# Generate electronic structure eigenstate problem
# Contains Hamiltonian and initial guess
eigenstate_problem = driver.run()

# Jordan-Wigner mapping to qubit operators
# Maps second-quantized operators to qubit representation
mapper = JordanWignerMapper()
interleaved_mapper = InterleavedQubitMapper(mapper)

# NumPy solver for finding minimum eigenvalue
numpy_solver = NumPyMinimumEigensolver()

# UCCSD ansatz for correlated ground state
# Uses Jordan-Wigner interleaved encoding with Hartree-Fock initial state
ansatz = UCCSD(
    eigenstate_problem.num_spatial_orbitals,
    eigenstate_problem.num_particles,
    interleaved_mapper,
    initial_state=HartreeFock(
        eigenstate_problem.num_spatial_orbitals,
        eigenstate_problem.num_particles,
        interleaved_mapper,
    ),
)

# VQE solver configuration
# Combines StatevectorEstimator with UCCSD ansatz and SLSQP optimizer
vqe_solver = VQE(StatevectorEstimator(), ansatz, SLSQP())
vqe_solver.initial_point = [0.0] * ansatz.num_parameters

# Ground state eigensolver wrapping VQE with qubit mapping
calculation = GroundStateEigensolver(interleaved_mapper, vqe_solver)

# Solve for ground state energy
result = calculation.solve(eigenstate_problem)

# Extract ground state energy from results
gnd_state_energy = result.total_energies[0]
corres_eigenvec = result.groundstate

# Display VQE results
# print(f"\nVQE Results:\n{result}")
print(f"\nGround State Energy: {gnd_state_energy} Hartree")
