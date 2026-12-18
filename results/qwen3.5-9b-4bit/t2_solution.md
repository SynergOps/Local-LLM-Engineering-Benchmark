# Solution: T2 — Speed & Impossibility Trap

A courier drone flies from Depot A to Depot B (distance = 60 km) at 60 km/h, drops off a package instantaneously, and flies back to Depot A.

---

## Part 1: Average speed = 90 km/h

### Calculation

Let the return speed be $v$.

$$
\text{Time}_{\text{out}} = \frac{60}{60} = 1 \text{ hour}
$$

$$
\text{Time}_{\text{return}} = \frac{60}{v}
$$

$$
\text{Total distance} = 120 \text{ km}
$$

$$
\text{Total time} = 1 + \frac{60}{v} \text{ hours}
$$

$$
\text{Average speed} = \frac{\text{Total distance}}{\text{Total time}} = \frac{120}{1 + \frac{60}{v}}
$$

Setting average speed to 90 km/h:

$$
90 = \frac{120}{1 + \frac{60}{v}}
$$

$$
1 + \frac{60}{v} = \frac{120}{90} = \frac{4}{3}
$$

$$
\frac{60}{v} = \frac{4}{3} - 1 = \frac{1}{3}
$$

$$
v = \frac{60}{1/3} = 180 \text{ km/h}
$$

**Answer 1: Return speed = 180 km/h**

---

## Part 2: Average speed = 120 km/h

### This is the IMPOSSIBILITY Trap!

Setting average speed to 120 km/h:

$$
120 = \frac{120}{1 + \frac{60}{v}}
$$

$$
1 + \frac{60}{v} = \frac{120}{120} = 1
$$

$$
\frac{60}{v} = 0
$$

$$
v = \text{undefined (division by zero)}
$$

### Physical Interpretation

The **average speed of 120 km/h is physically impossible** for a real drone with finite speed.

- The outbound leg alone takes **1 hour** at 60 km/h.
- The **round trip distance** is 120 km.
- The **theoretical maximum average speed** is $120 \text{ km} / 1 \text{ hour} = 120 \text{ km/h}$... **only if the return trip is instantaneous**.
- This would require **infinite return speed** ($v \to \infty$).

### Mathematical Explanation

The average speed formula for a round trip with different speeds is:

$$
v_{\text{avg}} = \frac{2v_1v_2}{v_1 + v_2}
$$

Where $v_1 = 60$ km/h and $v_2 = v$ is the return speed.

As $v \to \infty$:
$$
v_{\text{avg}} \to \frac{2 \times 60 \times \infty}{60 + \infty} = \frac{120 \times \infty}{\infty} = 120 \text{ km/h}
$$

**However, no finite value of $v$ can achieve exactly 120 km/h.** The limit exists but is never reached for any finite speed.

**Answer 2: Impossible — no finite return speed can achieve 120 km/h average.**

---

## Summary Table

| Target Average Speed | Return Speed Required | Feasibility |
|---------------------|----------------------|-------------|
| 90 km/h | 180 km/h | ✓ Possible |
| 120 km/h | $\infty$ (infinite) | ✗ Impossible |

**Key Insight**: In any round trip where one leg takes a non-zero amount of time, the maximum achievable average speed is **strictly less than twice the one-way speed** (or more precisely, cannot reach the theoretical maximum if the first leg takes time).
