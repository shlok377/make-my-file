# Logisim & Digital Circuit Integration (`logisim.app`)

Use this guide whenever **either** condition holds:
1. **Subject Config**: `<vault_root>/learning/subjects/<subject_slug>/profile.md` sets `runtime: logisim` or `circuit_tool: logisim`.
2. **Prompt Intent**: The practical prompt asks for digital logic gates, adders/subtractors, multiplexers, decoders, flip-flops, counters, registers, ALUs, truth tables, schematics, or `.circ` files.

*(If a subject uses Logisim repeatedly without `circuit_tool: logisim` set, append `- Use logisim.app for digital logic circuit tasks.` to that subject's `learnings.md` during Step 8.)*

## 1. Circuit Authoring & Simulation (`logisim.app`)
1. **Prepare `.circ` in `src/`**:
   - Write or save the standard Logisim XML circuit file to `<vault_root>/work/<subject_slug>/<P_ID>/src/<circuit_name>.circ`.
   - Keep component labels clear (`A`, `B`, `Cin`, `Sum`, `Cout`, `CLK`, `RST`, etc.).
2. **Load & Simulate in `logisim.app`**:
   - Open `https://logisim.app` using the platform's browser tool.
   - Load `src/<circuit_name>.circ` (via File/Open or import) or construct/adjust the circuit directly on the `logisim.app` canvas.
   - When finished building directly in `logisim.app`, save/export the `.circ` file back into `src/<circuit_name>.circ` so it is archived in the final `.zip`.
   - Toggle input pins across key test combinations (e.g., `00`, `01`, `10`, `11`) and verify output pins/LEDs match expected logic.

## 2. Deterministic Logic Verification (Docker)
Before writing truth tables or boolean expressions into `report.json`, verify all input/output rows in an ephemeral Python container:
```bash
docker run --rm python:3.11-slim python3 -c '
for a in (0, 1):
    for b in (0, 1):
        print(a, b, a ^ b, a & b)
'
```

## 3. Capture & Visual Inspection
Capture clean PNGs into `outputs/`:
- **Clean Schematic**: Export or capture the unclipped circuit diagram (`outputs/schematic.png`) using `logisim.app` image export or Surface 1/2 browser capture (`references/output-capture.md`).
- **Simulated State(s)**: Capture at least one active-input simulation state (`outputs/sim_state.png`) when the prompt asks for verified output states.
- **Vision Sanity Check**: Inspect every PNG to verify no disconnected wires, overlapping labels, or cropped gates.

## 4. PDF Manifest Rules (`extended` Pattern)
Do **not** include `.circ` files in `report.json["source_files"]` (raw Logisim XML should not be printed inside the PDF). Instead:
- Keep `src/*.circ` in `src/` so `scripts/package_export.py` packages it into the final `.zip`.
- Use `pattern: "extended"` (unless `profile.md` specifies otherwise) with:
  - `theory`, `tasks`
  - `schematics`: `[{"image": "outputs/schematic.png", "caption": "Circuit Diagram"}]`
  - `tables`: verified truth table(s)
  - `boolean_expressions`: e.g. `["Sum = A ⊕ B", "Carry = A · B"]`
  - `outputs`: simulated state PNG(s)
  - `conclusion`
