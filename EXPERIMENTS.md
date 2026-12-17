# E00 · Three tests of the computational method

Pilot run in a V8 JavaScript runtime. The script is deterministic. Inputs are synthetic and have no status as dimensions, manufacturing tolerances or operating limits for a wheelchair.

## 1. Can testing one error at a time miss interference?

Consider a rectangular insert between parallel walls. H is channel half-width, w and L are insert half-width and half-length, x is lateral offset and a is yaw. Let s reduce H and g increase w. Lengths are in mm and input angles are in degrees. The smaller side clearance is

$$
d=H-s-|x|-(w+g)|\cos a|-L|\sin a|.
$$

| Interface analogue | H, w, L | Bounds on abs(x), abs(a), s, g | Nominal d | Worst single change | Worst joint d |
|---|---|---|---:|---:|---:|
| External for A or B | 120, 100, 150 | 10, 3°, 2, 2 | 20 | 10 | −1.7106 |
| Internal for C | 64, 60, 40 | 2, 1°, 1, 1 | 4 | 2 | −0.6888 |

Each box permits all combinations. Shrink and growth range from zero to their bounds. The extreme corner minimizes d because the derivative of projected half-width with respect to absolute yaw in radians, L cos(a) − (w+g) sin(a), stays positive over each interval. The code checks this at the limiting angle. A corner transformation independently checks the formula at selected points including both signs.

**Finding.** Both boxes contain interference despite passing each single-variable test. The numbers cannot rank A, B or C. A physical path might exclude a corner or introduce deformation. A positive side gap alone says nothing about vertical clearance, contact forces, pinch points or turning access.

## 2. Is an accurate observation enough to authorize later motion?

Three bits represent actual engagement, last observed engagement and activity. Start disengaged with no observation or activity. Breadth-first search explores every reachable state under each event set. Check “active implies engaged” and separately check that engaged activity is reachable. The latter catches a controller that always refuses to start. It does not establish completion.

| Added event | Shortest sampled-controller counterexample |
|---|---|
| None | None in the nominal graph |
| Slip | Engage → sample → slip → request |
| Shared false indication | False indication → request |
| Loss during operation | Engage → sample → request → lose engagement |

The observation was accurate when taken in the slip trace. A second model forces activity off whenever true engagement is absent. It passes by construction. It assumes perfect independent inhibition with zero delay. Stopping time, residual motion, a failed inhibit, local power loss and restoration of support are open questions.

## 3. Can the solver be accurate while the support assumption matters?

A nondimensional linear Euler–Bernoulli beam has unit length, bending rigidity and distributed load. Base translation is fixed. A rotational spring has normalized stiffness k. Static equilibrium gives root moment 1/2. Integrating curvature and adding root rotation gives tip displacement

$$
u(1)=1/8+1/(2k).
$$

| Root model | Exact tip displacement | Computed, 16 elements |
|---|---:|---:|
| Fixed | 0.125 | 0.125 |
| k = 40 | 0.1375 | 0.1375 |
| k = 4 | 0.25 | 0.25 |

The cubic Hermite element solution matches tip displacement to the reported precision even on one element. The moment inferred from curvature at the root rises from 0.416667 on one element to 0.499674 on 16. At fixed section geometry this error propagates to bending stress. Check each output separately.

**Finding.** A change in boundary assumption doubles displacement. Refining the mesh cannot decide which boundary represents a physical joint. This benchmark omits contact, plasticity, fatigue and actual chair geometry. Its normalized deflections are mathematical coefficients. Physical interpretation requires scales consistent with small-deflection theory.
