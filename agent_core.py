from environment import StudyRoomEnvironment


class StudyRoomAgent:
    """Base class for all Study Room Agent variants."""

    GOAL_THRESHOLD = 0.75

    def __init__(self, env: StudyRoomEnvironment):
        self.env = env
        self.history = []
        self.step_count = 0

    def perceive(self) -> dict:
        """Gather current environment state."""
        return self.env.get_state()

    def reason(self, state: dict) -> str:
        """Select an action based on current state. Override in subclasses."""
        raise NotImplementedError('Subclasses must implement reason()')

    def act(self, action: str) -> str:
        """Execute action in environment and return feedback."""
        return self.env.apply_action(action)

    def evaluate(self, state: dict) -> float:
        """Return current performance metric."""
        return state['student_focus_score']

    def run(self, steps: int = 10):
        """Run the full Perception-Action loop for N steps."""
        print(f'\n--- Starting {self.__class__.__name__} for {steps} steps ---')
        for _ in range(steps):
            self.step_count += 1
            state = self.perceive()
            action = self.reason(state)
            self.act(action)
            new_state = self.perceive()
            score = self.evaluate(new_state)
            self.history.append({'step': self.step_count, 'action': action, 'focus': score})
            print(f'  Step {self.step_count:02d} | Action: {action:<22} | Focus Score: {score:.3f}')
            if score >= self.GOAL_THRESHOLD:
                print('  >>> GOAL ACHIEVED! Optimal study environment reached.')
                break

        self._print_summary()

    def _print_summary(self):
        final = self.history[-1]['focus'] if self.history else 0.0
        goal_reached = any(h['focus'] >= self.GOAL_THRESHOLD for h in self.history)
        print(f'\n--- Summary: {self.step_count} steps | Final Focus Score: {final:.3f} | '
              f'Goal: {"REACHED" if goal_reached else "NOT REACHED"} ---\n')
