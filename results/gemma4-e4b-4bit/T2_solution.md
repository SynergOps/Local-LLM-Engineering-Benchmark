# T2 — Speed & Impossibility Trap Solution

## Part 1: Target Average Speed of 90 km/h
The total distance for the round trip is $60 \text{ km} + 60 \text{ km} = 120 \text{ km}$.
To achieve an average speed of $90 \text{ km/h}$ over $120 \text{ km}$, the total time allowed is $120 \text{ km} / 90 \text{ km/h} = 4/3$ hours ($\approx 1.33 \text{ hours}$).

*   Time for Leg 1 (A $\to$ B at 60 km/h): $60 \text{ km} / 60 \text{ km/h} = 1$ hour.
*   Time remaining for Leg 2 (B $\to$ A): $4/3 \text{ hr} - 1 \text{ hr} = 1/3$ hour (20 minutes).
*   Required return speed ($S_{return}$): $60 \text{ km} / (1/3 \text{ hour}) = 180 \text{ km/h}$.

**Answer to T2.1:** The drone must fly at a constant speed of **180 km/h** on the return leg.

## Part 2: Target Average Speed of 120 km/h
If the average speed for the *entire* round trip must be $120 \text{ km/h}$ over $120 \text{ km}$, the total time allowed is $120 \text{ km} / 120 \text{ km/h} = 1$ hour.

Since Leg 1 already took exactly 1 hour at 60 km/h, the drone has used up the entire allotted time budget for the round trip before starting the return journey.

**Answer to T2.2:** Achieving an average speed of 120 km/h for the entire round trip is **mathematically impossible** given that the first leg already consumed the entire 1 hour allowed for the round trip. Any return journey would make the overall average speed less than 120 km/h.