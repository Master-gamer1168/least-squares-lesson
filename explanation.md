# Least Squares: the best solution to a system with no solution

*Companion notes to `least_squares.mp4`, following the same order as the video.*

## 1. An impossible request

There are three measurements: at time t = 0 we see b = 6, at t = 1 we see 0, and at t = 2 we see 0. We want a straight line **b = C + Dt** that passes through all three points:

```
C + 0·D = 6
C + 1·D = 0
C + 2·D = 0
```

That's three equations with only two unknowns. The last two give D = 0 and C = 0, and then the first one says 0 = 6. **The system is inconsistent.** No line hits all three points.

Real data almost always behaves like this. Measurements are noisy, and there are many more observations than parameters. So the useful question is not "what is the solution?" but **"what is the best we can do?"**

## 2. Matrix form and the column picture

In matrix form this is **Ax = b**:

```
    ⎡1 0⎤         ⎡6⎤
A = ⎢1 1⎥   x = ⎡C⎤   b = ⎢0⎥
    ⎣1 2⎦       ⎣D⎦       ⎣0⎦
```

The key shift is to read Ax by columns: **Ax = C·a₁ + D·a₂**, a combination of the columns of A. So "can we solve Ax = b?" becomes a different question: *is b a combination of the columns of A?*

## 3. Geometry: the column space

The columns a₁ = (1,1,1) and a₂ = (0,1,2) are vectors in ℝ³. All of their combinations fill a plane through the origin. That plane is the **column space** C(A).

The vector b = (6,0,0) sticks out of that plane. Being inconsistent means exactly that: **b is not in the column space.**

So we ask the question again. Every choice of x lands at some point Ax on the plane and leaves an error vector

> **e = b − Ax**

We want the x that makes ‖e‖ as small as possible, which means finding the point on the plane closest to b.

## 4. Perpendicularity gives the normal equations

The closest point is the one directly "below" b: the **orthogonal projection** p. At that point the error is perpendicular to the plane, so it is perpendicular to every column:

```
a₁ᵀe = 0,  a₂ᵀe = 0    ⟺    Aᵀe = 0    ⟺    Aᵀ(b − Ax̂) = 0
```

Rearranging gives the **normal equations**:

> ## AᵀA x̂ = Aᵀb

We started with 3 equations, 2 unknowns, and no solution. Now we have 2 equations and 2 unknowns. If the columns of A are independent, AᵀA is invertible and there is **exactly one** best solution.

**Why the perpendicular point is the closest one.** Take any other point Ax on the plane. Then b − Ax = (b − p) + (p − Ax). The first piece is e, which is perpendicular to the plane. The second piece lies in the plane. By Pythagoras,
‖b − Ax‖² = ‖e‖² + ‖p − Ax‖² ≥ ‖e‖².
Equality holds only when Ax = p.

## 5. Running the numbers

```
AᵀA = ⎡3 3⎤     Aᵀb = ⎡6⎤     ⎡3 3⎤⎡C⎤ = ⎡6⎤   ⟹   x̂ = ⎡ 5⎤
      ⎣3 5⎦           ⎣0⎦     ⎣3 5⎦⎣D⎦   ⎣0⎦           ⎣−3⎦
```

The best line is **b = 5 − 3t**.

- Projection: p = Ax̂ = (5, 2, −1)
- Error: e = b − p = (1, −2, 1)
- Check: a₁ᵀe = 1 − 2 + 1 = 0 and a₂ᵀe = 0 − 2 + 2 = 0 ✓

## 6. Why "least squares"

Return to the 2-D plot. The line misses the three points by +1, −2, and +1. Those **vertical misses are the components of e**.

If you draw each miss as an actual square, the total area is 1 + 4 + 1 = 6 = ‖e‖². Moving the line in any direction makes the total area bigger. The best line **minimizes the sum of squared errors**, and that is where the name comes from.

This gives two ways to see the same problem:

| Data picture (ℝ², one point per observation) | Vector picture (ℝᵐ, one axis per observation) |
|---|---|
| minimize total area of the squares | find the shortest error vector |
| calculus: set ∂/∂C = ∂/∂D = 0 | geometry: make e ⟂ column space |

Both views give AᵀAx̂ = Aᵀb. For the calculus route: the gradient of ‖b − Ax‖² is −2Aᵀ(b − Ax), and setting it to zero gives the same equation.

## 7. The general picture

- With **m** data points, b lives in ℝᵐ. We can't draw that anymore, but the reasoning is the same: project b onto C(A).
- The projection matrix is **P = A(AᵀA)⁻¹Aᵀ**, and p = Pb. It satisfies P² = P (projecting twice changes nothing) and Pᵀ = P.
- To fit a **parabola**, add a column t² to A. To fit a plane, add another variable. The model only needs to be linear in its *parameters*, not in t.
- The same idea shows up in linear regression, polynomial and curve fitting, GPS and surveying, signal processing, and the final layer of many machine-learning models.

**Practical note:** forming AᵀA squares the condition number, so numerical libraries usually solve least squares with a QR factorization or the SVD (`numpy.linalg.lstsq`). The answer is the same; the arithmetic is more stable.

> **The best solution to an unsolvable system is the one whose error is perpendicular to everything you could have done. The best you can do is the shadow of the truth.**

---

### Re-rendering the video

`least_squares.py` renders every frame with matplotlib, pipes the frames to ffmpeg, and adds narration made with macOS `say`. It needs `numpy`, `matplotlib` and `imageio-ffmpeg`:

```bash
python least_squares.py
```

To preview a single frame, pass a time in seconds:

```bash
python least_squares.py still 120
```
