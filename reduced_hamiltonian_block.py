

import numpy as np
from qiskit.quantum_info import Statevector

from hamiltonian import HeH_HAMILTONIAN


def REDUCED_HAMILTONIAN_BLOCK(hamiltonian, basis_low_to_high):
    """Compute ground state energy and eigenvector from a reduced Hamiltonian block.

    This function extracts a submatrix of the Hamiltonian corresponding to a selected
    basis subspace, diagonalizes it, and returns the lowest eigenvalue and its
    corresponding eigenvector.

    Args:
        hamiltonian: Hamiltonian instance with a `to_matrix()` method to extract the
                    full Hamiltonian matrix.
        basis_low_to_high: List of binary strings representing computational basis
                          states (e.g., ["0011", "1001"]) that define the reduced
                          subspace for diagonalization.

    Returns:
        tuple: (ground_state_energy, ground_state_eigenvector) where:
            - ground_state_energy: The lowest eigenvalue of the reduced block.
            - ground_state_eigenvector: The corresponding eigenvector as a 1D array.
    """

    matrix_from_hamiltonian = hamiltonian.to_matrix()
    dim_of_block = len(basis_low_to_high)

    # Initialize the Hamiltonian block matrix
    hamiltonian_block = np.zeros((dim_of_block, dim_of_block), dtype="complex")

    # Fill the block matrix with matrix elements <i|H|j> for basis states
    for i, row in enumerate(basis_low_to_high):
        state_for_bra = Statevector.from_label(row).conjugate()
        bra = np.array(state_for_bra).T

        for j, col in enumerate(basis_low_to_high):
            state_for_ket = Statevector.from_label(col)
            ket = np.array(state_for_ket)
            entry = bra @ matrix_from_hamiltonian @ ket
            hamiltonian_block[i][j] = entry

    # Diagonalize the reduced Hamiltonian block
    eigenvals, eigenvectors = np.linalg.eigh(hamiltonian_block)

    return eigenvals[0], eigenvectors[:, 0]


# Basis states for the reduced subspace (reachable states in the Hilbert space)
basis = ["0011", "1001", "0110", "1100"]

# Complete computational basis (includes invalid/unreachable states)
full_basis = [
    "0000",
    "0001",
    "0010",
    "0011",
    "0100",
    "0101",
    "0110",
    "0111",
    "1000",
    "1001",
    "1010",
    "1011",
    "1100",
    "1101",
    "1110",
    "1111"
]

# Create HeH Hamiltonian instance
myhamilt = HeH_HAMILTONIAN()

# Compute ground state energy and eigenvector using reduced basis
ground_state_energy, eigvec = REDUCED_HAMILTONIAN_BLOCK(myhamilt, basis)

# Convert eigenvector to real values and display the ground state composition:
eigvec = np.real(eigvec)
print(f"Ground State Energy: {ground_state_energy:.7}")
print(f"Eigenvector: {eigvec[0]:.6}|0011> {eigvec[1]:.6}|1001> + {eigvec[2]:.5}|0110> + {eigvec[3]:.6}|1100>")

# Compute ground state energy using the complete basis (includes unreachable states)
full_ground_state_energy, full_eigvec = REDUCED_HAMILTONIAN_BLOCK(myhamilt, full_basis)
print(f"Lowest Energy (Full Basis, Including Unreachable States): {full_ground_state_energy:.7}")
