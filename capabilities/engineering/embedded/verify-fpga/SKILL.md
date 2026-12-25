---
name: verify-fpga
description: "Chooses an open toolchain and device, simulates, proves properties and separates what is demonstrated from what is assumed. Use it with Verilog, SystemVerilog, VHDL, Yosys, nextpnr, cocotb or formal verification (HDL, RTL, simulation)."
---

# Design and verify on FPGA with open tools

## Choose the device with the toolchain

Yosys being able to synthesise a family does not mean a complete flow to the final file exists. Check **chip, package and blocks** in the version you will use.

| Family | Open toolchain |
|---|---|
| Lattice iCE40 | Yosys, nextpnr, IceStorm. The most proven for small logic |
| Lattice ECP5 | Yosys, nextpnr, Trellis. More capacity |
| Gowin | Apicula: depends a lot on the model |
| Others | Look at the status before buying |

## Verify in layers

1. **Contract:** reset, latency, what happens if it reads and writes at once, what happens full and empty.
2. **Static analysis** with Verilator. Correct widths, latches and multiple assignments.
3. **Simulation** with automatic checking: Icarus, Verilator, GHDL or cocotb. Looking at waves helps debugging; it is not a test.
4. **Formal** with SBY for control, queues and protocols.
5. **Synthesis and placement:** resources and **frequency after routing**.
6. **Board.**

## Reading a formal result

- **Bounded to N cycles** without failure: there is no failure up to N. Nothing more.
- Complete **proof**: holds for every reachable state, under the given assumptions.
- **Cover:** a path exists. It shows the property is not vacuous.
- Unknown, timed out or missing tool is **not proven**.

Assumptions that are too strong make everything pass. Insert an error on purpose, one per property: if the proof stays green, it is useless.

## Where it fails most

Unsynchronised clock crossings, asynchronous reset release, uninitialised values that a two-state simulator hides, memory that is not inferred, and missing clock constraints: without them, the timing report says nothing.

## Deliver

Versions, seed, constraints, timing report, tests run and those not run. A good simulation demonstrates neither timing nor electrical behaviour.
