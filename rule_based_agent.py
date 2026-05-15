from agent_core import StudyRoomAgent
from environment import StudyRoomEnvironment


class RuleBasedAgent(StudyRoomAgent):
    """Expert-system style agent using hand-crafted production rules.

    Rules are evaluated in priority order; the first matching condition fires.
    This implements forward chaining with first-match conflict resolution.

    Rule priority rationale:
      1. Temperature — highest physiological impact on cognition
      2. Noise        — second highest impact on focus
      3. Light        — important but less acute than the above
      4. Music        — applied only when all physical conditions are optimal
                        and focus is still below target (extension task)
      5. NO_OP        — fallback when everything is already ideal
    """

    RULES = [
        # Temperature rules
        (lambda s: s['temperature'] > 24,   'COOL_ROOM'),
        (lambda s: s['temperature'] < 20,   'HEAT_ROOM'),

        # Noise rule
        (lambda s: s['noise_level'] > 45,   'MUTE_NOISE'),

        # Light rules
        (lambda s: s['light_level'] < 400,  'INCREASE_LIGHT'),
        (lambda s: s['light_level'] > 600,  'REDUCE_LIGHT'),

        # Extension task — PLAY_FOCUS_MUSIC
        # Fires when physical environment is already optimal but focus is still
        # below target and music is not yet playing.
        (lambda s: (
            20 <= s['temperature'] <= 24
            and 400 <= s['light_level'] <= 600
            and s['noise_level'] <= 45
            and s['student_focus_score'] < 0.75
            and not s['music_playing']
        ), 'PLAY_FOCUS_MUSIC'),

        # Default fallback
        (lambda s: True, 'NO_OP'),
    ]

    def reason(self, state: dict) -> str:
        """Forward chain through rules and return the first matching action."""
        for condition, action in self.RULES:
            if condition(state):
                return action
        return 'NO_OP'


if __name__ == '__main__':
    env = StudyRoomEnvironment()
    agent = RuleBasedAgent(env)
    agent.run(steps=15)
