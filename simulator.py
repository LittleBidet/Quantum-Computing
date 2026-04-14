import random
import numpy as np
from collections import defaultdict

# This tracks the quantum state as gates are applied and qubits are measured
class QuantumSimulator:
    # n = number of qubits
    # m = number of classical bits
    def __init__(self, n, m):
        self.n = n 
        self.m = m
        self.cbits = [0] * m
        self.state = [0j] * (2**n)
        self.state[0] = 1.0 + 0j

    def x(self,q):
        assert(0 <= q and q < self.n)
        new_state = [0j] * (1 << self.n)
        for basis in range(1 << self.n):
            flipped = basis ^ (1 << q)
            new_state[flipped] = self.state[basis]
        self.state = new_state

    def t(self,q):
        assert(0 <= q and q < self.n)
        phase = np.exp(1j * np.pi / 4)
        for basis in range(1 << self.n):
            if (basis >> q) & 1:
                self.state[basis] *= phase

    def s(self,q):
        assert(0 <= q and q < self.n)
        for basis in range(1 << self.n):
            if (basis >> q) & 1:
                self.state[basis] *= 1j

    def z(self,q):
        assert(0 <= q and q < self.n)
        for basis in range(1 << self.n):
            if (basis >> q) & 1:
                self.state[basis] *= -1

    def cx(self,qa, qb):
        assert(0 <= qa and qa < self.n)
        assert(0 <= qb and qb < self.n)
        assert(qa != qb)

        new_state = [0j] * (1 << self.n)
        for basis in range(1 << self.n):
            if (basis >> qa) & 1:
                target_basis = basis ^ (1 << qb)
                new_state[target_basis] = self.state[basis]
            else:
                new_state[basis] = self.state[basis]
        self.state = new_state

    def h(self,q):
        assert(0 <= q and q < self.n)
        new_state = [0j] * (1 << self.n)
        inv_sqrt2 = 1 / np.sqrt(2)

        for basis in range(1 << self.n):
            amp = self.state[basis]
            partner = basis ^ (1 << q)
            if ((basis >> q) & 1) == 0:
                new_state[basis] += inv_sqrt2 * amp
                new_state[partner] += inv_sqrt2 * amp
            else:
                new_state[basis] -= inv_sqrt2 * amp
                new_state[partner] += inv_sqrt2 * amp
        self.state = new_state

    def measure(self,qbit,cbit):
        assert(0 <= qbit and qbit < self.n)
        assert(0 <= cbit and cbit < self.m)

        p1 = 0.0
        for basis in range(1 << self.n):
            if (basis >> qbit) & 1:
                p1 += abs(self.state[basis]) ** 2
        p0 = 1.0 - p1

        outcome = 1 if random.random() < p1 else 0
        self.cbits[cbit] = outcome

        norm = np.sqrt(p1 if outcome == 1 else p0)
        for basis in range(1 << self.n):
            bit = (basis >> qbit) & 1
            if bit != outcome:
                self.state[basis] = 0j
            elif norm > 0:
                self.state[basis] /= norm

    def to_string(self):
        return "".join([str(c) for c in self.cbits])


# Creates a quantum circuit that can be simulated many times
class QuantumCircuit:
    def __init__(self, n, m):
        self.n = n 
        self.m = m
        self.circuit = []
    def x(self, q):
        self.circuit.append(('x',q))
    def t(self, q):
        self.circuit.append(('t',q))
    def s(self, q):
        self.circuit.append(('s',q))
    def z(self, q):
        self.circuit.append(('z',q))
    def h(self, q):
        self.circuit.append(('h',q))
    def cx(self, qa, qb):
        self.circuit.append(('cx',(qa,qb)))
    def measure(self, q, c):
        self.circuit.append(('measure',(q,c)))

    def run_circuit(self,shots=1000):
        results = defaultdict(int)
        for _ in range(shots):
            qs = QuantumSimulator(self.n, self.m)
            for (instruction, params) in self.circuit:
                if instruction == 'x':
                    qs.x(params)
                if instruction == 't':
                    qs.t(params)
                if instruction == 's':
                    qs.s(params)
                if instruction == 'z':
                    qs.z(params)
                if instruction == 'h':
                    qs.h(params)
                if instruction == 'cx':
                    qs.cx(params[0], params[1])
                if instruction == 'measure':
                    qs.measure(params[0], params[1])
            results[qs.to_string()]+=1
        print(dict(results))


# test
qc = QuantumCircuit(1,1)
qc.x(0)
qc.measure(0,0)
qc.run_circuit()

qc = QuantumCircuit(1,1)
qc.h(0)
qc.z(0)
qc.h(0)
qc.measure(0,0)
qc.run_circuit()

qc = QuantumCircuit(1,1)
qc.h(0)
qc.t(0)
qc.h(0)
qc.measure(0,0)
qc.run_circuit()

qc = QuantumCircuit(2,2)
qc.h(0)
qc.h(1)
qc.measure(0,0)
qc.measure(1,1)
qc.run_circuit()

qc = QuantumCircuit(2,2)
qc.h(0)
qc.cx(0,1)
qc.measure(0,0)
qc.measure(1,1)
qc.run_circuit()

# test CCX
qc = QuantumCircuit(3,3)
qc.h(0)
qc.h(1)
qc.ccx(0,1,2)
qc.measure(0,0)
qc.measure(1,1)
qc.measure(2,2)
qc.run_circuit()

# test CCZ
qc = QuantumCircuit(3,3)
qc.h(0)
qc.h(1)
# H_2, CCZ_{012}, H_2 should be the same as CCX_{012}
qc.h(2)
qc.ccz(0,1,2)
qc.h(2)
qc.measure(0,0)
qc.measure(1,1)
qc.measure(2,2)
qc.run_circuit()

# test CSWAP
qc = QuantumCircuit(3,3)
qc.h(0)
qc.h(1)
qc.cswap(0,1,2)
qc.measure(0,0)
qc.measure(1,1)
qc.measure(2,2)
qc.run_circuit()
