#based on https://quantum.cloud.ibm.com/learning/en/courses/use-a-qc-today/build-and-run-your-first-quantum-program
import qiskit
# Core Qiskit imports
from qiskit import QuantumCircuit  #define qubits and apply operations
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager  #circuit optimization

#IBM Runtime specific imports
from qiskit_ibm_runtime import SamplerV2 as Sampler, QiskitRuntimeService

#matplotlib
import matplotlib.pyplot as plt

def run_curcuit_and_get_counts(circuit, backend, shots=1000):
    """
    Runs a quantum circuit on a specified backend and returns the measurement counts.

    :param circuit (QuantumCircuit): the quantum circuit to run
    :param backend: the qiskit backend (real device/hardware or simulator
    :param shots (int): number of shots to run the circuit
    :return: dict: the measurement counts
    """

    #transpile circuit for specific backend
    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pm.run(circuit)

    #circuit excecution and data collection
    sampler = Sampler(mode=backend)

    #run the job and get results
    job = sampler.run([isa_circuit], shots=shots)
    result = job.result()

    return result[0].data.meas.get_counts()

def bell_state_phi_plus(circuit):
    # apply hadamard gate to the first qubit to bring it into superposition
    circuit.h(0)

    # apply c-not gate, first qubit control & second qbit target
    circuit.cx(0, 1)

def bell_state_phi_minus(circuit):
    # apply hadamard gate to the first qubit to bring it into superposition
    circuit.h(0)

    # apply c-not gate, first qubit control & second qbit target
    circuit.cx(0, 1)

    # apply z gate to change the phase to negative
    circuit.z(0)

def bell_state_psi_plus(circuit):
    # apply hadamard gate to the first qubit to bring it into superposition
    circuit.h(0)

    # apply c-not gate, first qubit control & second qbit target
    circuit.cx(0, 1)

    # apply x gate to switch the probabilities |0> and |1>
    circuit.x(0)

def bell_state_psi_minus(circuit):
    # apply hadamard gate to the first qubit to bring it into superposition
    circuit.h(0)

    # apply c-not gate, first qubit control & second qbit target
    circuit.cx(0, 1)

    # apply x gate to switch the probabilities |0> and |1>
    circuit.x(0)

    # apply z gate to change the phase to negative
    circuit.z(0)

if __name__ == '__main__':
    #quantumcircuit with 2 qubits
    circuit = QuantumCircuit(2)

    bell_state_psi_minus(circuit)

    #now the qubits are entanglement -> measureing one tells something about the other
    circuit.measure_all()
    circuit.draw("mpl")
    plt.show()

    backend = AerSimulator()
    counts = run_curcuit_and_get_counts(circuit, backend, shots=1000)
    plot_histogram(counts)
    plt.show()