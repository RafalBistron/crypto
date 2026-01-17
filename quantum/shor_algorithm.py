from typing import Tuple
import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from quantum.utils import is_power, get_greatest_common_divisor, get_least_common_multiple, \
    represent_rational_as_fraction


class Shor:
    """
    Class representing the Shor algorithm for factoring integers. Works best for product of two primes.

    Attributes:
        N - number to factorize
        n - number of qubits necessary to binary encode N
        pass_manager - pass manager from qiskit.transpiler used to compile quantum circuit, based on real backend or simulator
        sampler - sampler from qiskit_ibm_runtime used to execute quantum circuit, based on real backend or simulator
    """

    def __init__(self, n: int, pass_manager, sampler):
        """
        Initializes the Shor instance, set the pass_manager for circuit compilation and sampler to run the experiment

        Args:
            n: number to factorize via Shor algorithm
            pass_manager: pass manager to be used to compile quantum circuit
            sampler: sampler from qiskit_ibm_runtime to be used to execute quantum circuit
        """
        self.n = n
        self.qbit_number = int(np.ceil(np.log2(self.n)))
        self.pass_manager = pass_manager
        self.sampler = sampler

    def get_shor_circuit(self, a: int) -> QuantumCircuit:
        """
        Generate quantum circuit from Shor algorithm, used to find the period of function a^x modulo self.N

        Args:
            a: integer which exponent will be examined

        Returns:
            quantum circuit for Shor algorithm
        """
        qc = QuantumCircuit(3 * self.qbit_number, 2 * self.qbit_number)
        # prepare qubits in superposition
        qc.h(range(2 * self.qbit_number))
        # prepare ancilla qubit in '1' state
        qc.x(3 * self.qbit_number - 1)
        qc.barrier()

        # generate unitary matrix corresponding to multiplication by a
        u_multi = np.zeros((2 ** self.qbit_number, 2 ** self.qbit_number)).astype(complex)
        for i in range(2 ** self.qbit_number):
            if i < self.n:
                u_multi[i, (i * a) % self.n] = 1
            else:
                u_multi[i, i] = 1

        # apply conditional a^(2^i) multiplication on ancilla qubits
        for i in range(2 * self.qbit_number)[::-1]:
            u_control_gate = UnitaryGate(u_multi).control(1)
            qc.append(u_control_gate, [i] + list(range(2 * self.qbit_number, 3 * self.qbit_number)))
            u_multi = u_multi @ u_multi
        qc.barrier()

        # apply inverse Fourier transform to extract periodicity
        for i in range(2 * self.qbit_number):
            for k in range(i):
                qc.cp(np.pi / 2 ** (i - k), k, i)
            qc.h(i)
        qc.barrier()
        qc.measure(range(2 * self.qbit_number), range(2 * self.qbit_number))

        return qc

    def run(self, n_trials: int = 10, n_shots: int = 100, show_circuit: bool = False) -> Tuple[int, int]:
        """
        Execute entire Shir algorithm.

        Args:
            n_trials: how many times the algorithm will be executed each time with new random integer *a* for which the cyclicity of function a**x modulo self.N would be checked
            n_shots: how many samples from Shor circuit will be obtained to determine the periodicity
            show_circuit: true, if consecutive quantum circuits should be displayed

        Returns:
            Return two numbers p,q such that p*q = self.N, if the algorithm fail in given number of trials, the output is 1,self.N
        """
        # check simple cases
        if self.n % 2 == 0:
            return self.n // 2, 2
        root, power = is_power(self.n)
        if power != -1:
            return root, root ** (power - 1)

        for _ in range(n_trials):
            # generate random integer
            a = np.random.randint(3, self.n)
            # and check if it is coprime with N
            a_gcd = get_greatest_common_divisor(self.n, a)
            if a_gcd != 1:
                return a_gcd, self.n // a_gcd

                # construct and compile quantum circuit
            circuit = self.get_shor_circuit(a)
            compiled_qc = self.pass_manager.run(circuit)
            if show_circuit:
                # not so elegant way to present quantum circuit, but always works if you use it via notebook
                print(compiled_qc.draw(output="mpl", fold=100, idle_wires=False, style="iqp"))

            # run quantum circuit
            self.sampler.options.default_shots = n_shots
            result = self.sampler.run([compiled_qc]).result()
            counts = result[0].data.c.get_counts()
            relevant_keys = [k for k, v in counts.items() if
                             v > n_shots * 0.5 / self.n]  # discard outputs with irrelevant frequencies

            # translate outputs into numbers
            bits_to_int = lambda bits: int(bits, base=2)
            outputs = np.array(list(map(bits_to_int, relevant_keys)))
            outputs[outputs == 0] = (2 ** (2 * self.qbit_number))

            # find the order r a^r == 1 mod self.N as least common multiple of denominators
            order_candidate_list = np.zeros(outputs.size).astype(int)
            for i in range(outputs.size):
                order_candidate_list[i] = represent_rational_as_fraction(outputs[i] / (2 ** (2 * self.qbit_number)))[1]
            order_candidate_list[order_candidate_list >= self.n - 1] = 1
            final_order = get_least_common_multiple(order_candidate_list)

            # evaluate the candidate for factor of self.N
            if final_order % 2 == 0:
                factor = get_greatest_common_divisor(self.n, a ** (final_order // 2) + 1)
                if factor != 1 and factor != self.n and self.n % factor == 0:
                    return factor, self.n // factor

        print("Fail to factor N = ", self.n)
        return 1, self.n
