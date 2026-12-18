# Proposed next experiment: configurable incremental grid computation

Status: proposal, not implemented or measured. This extends the MCPU goal of retained state, configurable reactions and prepared outputs. The grid, operators and sizes below are new architectural suggestions, not previously established requirements.

## Useful computation

Start with a 256 x 256 grid of unsigned 16-bit cells (128 KiB of cell values), representing a map or sensor field. Maintain exact region counts, sums, sums of squares and threshold states. Display mean/variance from those integer statistics without introducing floating-point disagreements in the core. A configurable dependency table maps cells or tiles to affected regions; a cell update changes only those regions. Use signed 64-bit update arithmetic with checked bounds.

The CPU loads region definitions, dependencies and rules once. The FPGA retains the grid and derived state, applies incoming updates, and returns changed region summaries and threshold alerts. The initial design has a bounded vocabulary of operators; it is not a compiler for arbitrary code. Later, vary region count, fan-out and parallel lanes until measured compute, storage, memory-port, routing or transport limits are identified.

## Semantic contract first

Version 1 commits outputs at explicit frame/epoch barriers. Every accepted update changes retained cell state in order, including repeated writes to the same cell. Coalescing a final summary within an epoch is allowed; silently discarding intermediate alerts is not allowed unless alerts are explicitly defined only at the epoch boundary. Timers are explicit events. Configuration changes commit atomically at a barrier and invalidate/rebuild affected derived state. Count initialization and reconfiguration costs separately and include them when reporting application-level performance.

A bounded dirty queue may deduplicate affected regions, but input backpressure must prevent overflow; no accepted update may vanish. Failed commands leave state intact. Tests cover backpressure, epoch ordering, reset, duplicate writes, mode changes and dependency invalidation.

## Fair comparisons

1. A full recomputation reference establishes correctness by deriving every output from the grid at each committed epoch.
2. An efficient CPU incremental implementation uses the same dependency tables and avoids redundant work too. This is the principal performance competitor, not an intentionally wasteful scanner.
3. FPGA incremental execution uses the same integer rules and output contract.

Test two input contracts separately: complete snapshots (both implementations must detect changes) and addressed update streams (both receive already identified updates). Do not give the FPGA free change lists while charging CPU performance for finding them. Include identical, sparse, clustered, dense, bursty and adversarial traces plus dependency fan-out sweeps. Reconcile every aggregate and alert with the full reference at barriers.

## Measurement stages

First, use preloaded/generated traces to measure FPGA internal cycles without a UART input bottleneck. Label CPU cached-memory component timings and FPGA internally fed timings separately; neither is end-to-end deployment proof. Record operation counts, latency, source stalls, queue high-water marks and FPGA resource utilization as scale increases. Use repeated, alternating-order CPU trials and retain variability.

Then measure a real input/output path, including all transport and preparation costs. UART may configure and retrieve summaries, but previous data show it cannot support a PC acceleration claim for these RAM-resident workloads. Choose a suitable faster input path only after the computational case is established; PCIe is not required for the first feasibility test. No power/energy claim without actual measurement.

## Success and stopping criteria

Correctness is exact agreement at every committed epoch, including dense/reconfiguration controls. A practical advantage requires beating the efficient CPU implementation on a clearly specified workload and measurement boundary. A useful result may instead be bounded deterministic latency or concurrent reactions. If the CPU already eliminates the redundant work efficiently and wins, record that outcome rather than weakening its baseline. Prior 18x and 5.36x ratios do not predict this experiment's performance.