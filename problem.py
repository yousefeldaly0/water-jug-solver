"""Water Jug Problem state space and transition model.
A state is a tuple of water amounts, one per jug, e.g. (0, 3) or (8, 0, 0).
"""


class WaterJugProblem:
    def __init__(self, capacities, target, initial=None):
        self.capacities = tuple(capacities)
        self.target = target
        self.n = len(self.capacities)
        self.initial = tuple(initial) if initial else (0,) * self.n

    def initial_state(self):
        return self.initial

    def is_goal(self, state):
        """Goal: at least one jug holds exactly the target amount."""
        return self.target in state

    def successors(self, state):
        """Return list of (action_description, new_state)."""
        caps, n = self.capacities, self.n
        result = []
        for i in range(n):
            if state[i] < caps[i]:  # fill i
                s = list(state); s[i] = caps[i]
                result.append((f"Fill jug {i+1}", tuple(s)))
            if state[i] > 0:  # empty i
                s = list(state); s[i] = 0
                result.append((f"Empty jug {i+1}", tuple(s)))
            for j in range(n):  # pour i -> j
                if i != j and state[i] > 0 and state[j] < caps[j]:
                    amount = min(state[i], caps[j] - state[j])
                    s = list(state)
                    s[i] -= amount
                    s[j] += amount
                    result.append((f"Pour jug {i+1} -> jug {j+1}", tuple(s)))
        return result

    def predecessors(self, state):
        """Return list of (action_description, prev_state) such that applying
        action_description to prev_state produces state."""
        caps, n = self.capacities, self.n
        result = []
        for i in range(n):
            if state[i] == caps[i]:  # could have come from Fill jug i
                for w in range(caps[i]):
                    s = list(state); s[i] = w
                    result.append((f"Fill jug {i+1}", tuple(s)))
            if state[i] == 0:  # could have come from Empty jug i
                for w in range(1, caps[i] + 1):
                    s = list(state); s[i] = w
                    result.append((f"Empty jug {i+1}", tuple(s)))
            for j in range(n):  # could have come from Pour jug i -> j
                if i != j and (state[i] == 0 or state[j] == caps[j]):
                    max_amt = min(caps[i] - state[i], state[j])
                    for amount in range(1, max_amt + 1):
                        s = list(state)
                        s[i] += amount
                        s[j] -= amount
                        result.append((f"Pour jug {i+1} -> jug {j+1}", tuple(s)))
        return result
