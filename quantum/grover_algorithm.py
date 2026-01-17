from typing import Iterable
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate, ZGate


def grover_circuit(wanted_states: Iterable[int], qubit_num: int, round_num: int = 0) -> QuantumCircuit:
    """Implementation of Grovel algorithm in simple scenario with given list of basis states to find

    Args:
        wanted_states: list of states that we want to find, represented as integers
        qubit_num: number of qubits
        round_num: number of rounds, changed to optimal number of rounds in default case
    Returns:
         quantum circuit for Grover algorithm
     """

    if round_num == 0:
        round_num = int(np.round(np.sqrt(2 ** qubit_num) * np.pi / 4))

    oracle_matrix = np.eye(2 ** qubit_num)
    for i in wanted_states:
        oracle_matrix[i, i] = -1

    oracle_gate = UnitaryGate(oracle_matrix)
    multi_control_zgate = ZGate().control(num_ctrl_qubits=qubit_num - 1, ctrl_state=('1' * (qubit_num - 1)))

    qc = QuantumCircuit(qubit_num)
    qc.h(range(qubit_num))
    for _ in range(round_num):
        # application of U_oracle
        qc.append(oracle_gate, range(qubit_num))
        # application of U_diffuser
        qc.h(range(qubit_num))
        qc.x(range(qubit_num))
        qc.append(multi_control_zgate, range(qubit_num))
        qc.x(range(qubit_num))
        qc.h(range(qubit_num))

    qc.measure_all()
    return qc
