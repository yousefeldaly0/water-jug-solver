"""Water Jug Problem state space and non-uniform cost transition model.

A state is a tuple of water amounts, one per jug, e.g. (0, 3) or (8, 0, 0).

Non-uniform Water-Conservation Action Costs:
  - Fill jug i      : cost = caps[i] - state[i]  (liters drawn from tap, >= 1)
  - Empty jug i     : cost = state[i]            (liters wasted down drain, >= 1)
  - Pour jug i -> j : cost = 1                   (cheap transfer of existing water)

Because Fill and Empty cost water proportional to volume while Pour costs only 1,
minimizing step count (BFS) and minimizing total water cost (UCS / A*) produce
genuinely different optimal solutions.
"""


class WaterJugProblem:
    def __init__(self, capacities, target, initial=None):
        self.capacities = tuple(capacities)
        self.target = target
        self.n = len(self.capacities)
        self.initial = tuple(initial) if initial is not None else (0,) * self.n

    def initial_state(self):
        return self.initial

    def is_goal(self, state):
        """Goal: at least one jug holds exactly the target amount."""
        return self.target in state

    def successors(self, state):
        """Return list of (action_description, new_state, step_cost)."""
        caps, n = self.capacities, self.n
        result = []
        for i in range(n):
            if state[i] < caps[i]:  # fill i
                added = caps[i] - state[i]
                s = list(state)
                s[i] = caps[i]
                result.append((f"Fill jug {i+1}", tuple(s), added))
            if state[i] > 0:  # empty i
                dumped = state[i]
                s = list(state)
                s[i] = 0
                result.append((f"Empty jug {i+1}", tuple(s), dumped))
            for j in range(n):  # pour i -> j
                if i != j and state[i] > 0 and state[j] < caps[j]:
                    amount = min(state[i], caps[j] - state[j])
                    s = list(state)
                    s[i] -= amount
                    s[j] += amount
                    result.append((f"Pour jug {i+1} -> jug {j+1}", tuple(s), 1))
        return result

    def predecessors(self, state):
        """Return list of (action_description, prev_state, step_cost) such that
        applying action_description to prev_state produces state with step_cost."""
        caps, n = self.capacities, self.n
        result = []
        for i in range(n):
            if state[i] == caps[i]:  # could have come from Fill jug i
                for w in range(caps[i]):
                    s = list(state)
                    s[i] = w
                    result.append((f"Fill jug {i+1}", tuple(s), caps[i] - w))
            if state[i] == 0:  # could have come from Empty jug i
                for w in range(1, caps[i] + 1):
                    s = list(state)
                    s[i] = w
                    result.append((f"Empty jug {i+1}", tuple(s), w))
            for j in range(n):  # could have come from Pour jug i -> j
                if i != j and (state[i] == 0 or state[j] == caps[j]):
                    max_amt = min(caps[i] - state[i], state[j])
                    for amount in range(1, max_amt + 1):
                        s = list(state)
                        s[i] += amount
                        s[j] -= amount
                        result.append((f"Pour jug {i+1} -> jug {j+1}", tuple(s), 1))
        return result

    def step_cost(self, state, action, nxt):
        """Return exact cost for a valid transition (state --action--> nxt)."""
        for a, s, c in self.successors(state):
            if a == action and s == nxt:
                return c
        raise ValueError(f"Illegal transition: {state} --({action})--> {nxt}")

    def path_cost(self, path):
        """Validate path [(action, state), ...] from initial_state and return total cost."""
        cur = self.initial_state()
        total = 0
        for action, nxt in path:
            total += self.step_cost(cur, action, nxt)
            cur = nxt
        return total
