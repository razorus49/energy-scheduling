# Energy Sale Scheduling

### Sets
* $T$: Set of all time steps ($t \in T$), where $T = \{1, \dots, 12\}$.

### Parameters
* $P_t$: Price at time $t \in T$
* $Q_t$: Charging energy at time $t \in T$
* $S^0$: Initial storage charge state (also acting as storage capacity limit)
* $W^{\max}$: Maximum power sold

### Decision Variables
* $w_t$: Power sold at time $t \in T$
* $s_t$: Energy stored at time $t \in T$

### Objective Function
Maximize total revenue from energy sales over the time horizon:

$$\max Z = \sum_{t \in T} (P_t \cdot w_t)$$

### Constraints
1. **Maximum Power Limit:**
   $$w_t \le W^{\max} \quad \forall t \in T$$

2. **Storage Capacity Limit:**
   $$s_t \le S^0 \quad \forall t \in T$$

3. **Energy Balance (for $t \ge 2$):**
   $$s_t - s_{t-1} = Q_t - w_t \quad \forall t \in T : t \ge 2$$

4. **Initial Energy Balance (at $t = 1$):**
   $$s_1 - S^0 = Q_1 - w_1$$

5. **Non-Negativity:**
   $$w_t, s_t \ge 0 \quad \forall t \in T$$
