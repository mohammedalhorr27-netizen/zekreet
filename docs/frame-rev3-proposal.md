# Zekreet Board frame Rev 3 proposal (2026-11-04)

Doc: https://claude.ai/artifact/2ZcqgRKJBFoQVwcBL4eX9g. Status: proposal; the drawings are still Rev 2.

- Keep the mechanism: bottom hinge, two pinned telescopic steel struts (always in tension from 10° to 40°), forward floor rails 3.2 m. The Climberdad ratchet-strap link was rejected: it stretches, degrades in UV and fails without warning.
- Design overload at 40° (two 100 kg climbers, x2 dynamic, one side): strut 6.16 kN, post 10.1 kN tension, diagonal 9.8 kN compression, rail bending 9.68 kN·m (from design.py).
- Rev 3 sections:
  - Rails RHS 150x100x5 -> 150x100x4 (118 MPa)
  - Posts, diagonals and rear beam SHS 80x80x4 -> 60x60x3
  - Strut tubes 60x3/50x3 -> 50x3/40x3
  - Rails could go to RHS 120x80x4 (188 MPa) only with an engineer's sign-off.
- Steel: about 420 kg -> about 340 kg (-85 kg, about 20%). Unchanged: hinge beam, hinges, X-bracing, strongback, panel.
- Added in Rev 3:
  - Ø16 drop pins with R-clips at the angle holes
  - 8 mm grade 80 backup chain on each side (covers 10–40°)
  - 1 t chain block on the rear beam lug for changing the angle
  - Colour-coded angle holes
  - Drain holes in the tubes
- Bigger savings each give something up:
  - Fixed angle: about 30 kg saved; the base barely shrinks.
  - Cap at 30°: rail moment and strut pull -18%.
  - Wall tie: about 150 kg saved, but breaks the no-drilling rule.
  - Paint instead of galvanizing.
- Next: user says go -> update design.py and regenerate the PDFs. Get the sizes confirmed by an engineer or the welder. Quote Rev 2 vs Rev 3 at 2–3 Doha workshops.
