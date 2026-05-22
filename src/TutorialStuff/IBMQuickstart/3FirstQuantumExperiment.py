#based on https://quantum.cloud.ibm.com/learning/en/courses/use-a-qc-today/your-first-quantum-experiment
import qiskit
# Core Qiskit imports
from qiskit import QuantumCircuit  #define qubits and apply operations
from qiskit.visualization import plot_histogram
from qiskit_aer import AerSimulator
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager  #circuit optimization

#IBM Runtime specific imports
from qiskit_ibm_runtime import SamplerV2 as Sampler, QiskitRuntimeService
from qiskit.quantum_info import SparsePauliOp
from qiskit_ibm_runtime import EstimatorV2 as Estimator

# other imports
import numpy as np
import matplotlib.pyplot as plt
from qiskit.quantum_info import Statevector


def bell_state(circuit):
    '''
    applies bell state psi minus to circuit
    :param circuit:
    :return:
    '''
    circuit.h(0) # apply hadamard gate to the first qubit to bring it into superposition
    circuit.cx(0, 1) # apply c-not gate, first qubit control & second qbit target
    circuit.x(1) # apply x gate to switch the probabilities |0> and |1>
    #circuit.z(1) # this additional gate lowers the systems energy to below -1
    circuit.z(0) # apply z gate to change the phase to negative


if __name__ == '__main__':

    print("------------------------------------ Starting Experiment 1 ------------------------------------")
    print("Measuring the bellstate")
    # Make state
    qc = QuantumCircuit(2)
    bell_state(qc)

    # Zustandsvektor berechnen
    state = Statevector.from_instruction(qc)
    print(state)

    # Measure state
    qc.measure_all()

    # Draw curcuit
    qc.draw("mpl")
    plt.show()

    # choose backend -> simulator
    backend = AerSimulator()
    print(backend.name)

    # transpile circuit to run on selected backend
    pm = generate_preset_pass_manager(target=backend.target, optimization_level=3)
    qc_isa = pm.run(qc)
    qc_isa.draw("mpl")
    plt.show() #no difference because simulator can do all gates

    # Load the Runtime primitive and session
    sampler = Sampler(mode=backend)

    # do the job
    job = sampler.run([qc_isa], shots=1000)
    res = job.result()
    counts = res[0].data.meas.get_counts()

    # Post-process
    print("counts = ", counts)
    plot_histogram(counts)

    print("------------------------------------- Ending Experiment 1 -------------------------------------")
    print("------------------------------------ Starting Experiment 2 ------------------------------------")
    print("Measuring the energy")

    # Parameters
    J = 1.0  # antiferromagnetic coupling (J<0)
    hx = -0.5  # transverse field strength

    # 1. Define the Hamiltonian H = J Z1 Z2 + hx (X1 + X2)
    obs = SparsePauliOp.from_list([("ZZ", J), ("XI", hx), ("IX", hx)])

    # Make state
    qc = QuantumCircuit(2)
    bell_state(qc)

    # Transpile the circuit and optimize for running on the quantum computer selected
    # Step 2: Transpile
    from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager

    target = backend.target
    pm = generate_preset_pass_manager(target=target, optimization_level=3)
    qc_isa = pm.run(qc)
    obs_isa = obs.apply_layout(layout=qc_isa.layout)

    # Execute
    estimator = Estimator(mode=backend)

    pubs = [(qc_isa, obs_isa)]
    job = estimator.run([[qc_isa, obs_isa]])
    res = job.result()

    # Post-process
    print(res[0].data.evs)
    print("------------------------------------- Ending Experiment 2 -------------------------------------")

