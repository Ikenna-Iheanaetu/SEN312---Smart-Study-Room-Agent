import random


class StudyRoomEnvironment:
    """Simulated environment for the Study Room Agent."""

    IDEAL = {'temp': (20, 24), 'light': (400, 600), 'noise': (30, 45)}

    # Focus score boost applied when focus music is playing
    MUSIC_FOCUS_BONUS = 0.05

    def __init__(self):
        self.state = {
            'temperature': random.uniform(15, 35),
            'light_level': random.randint(100, 900),
            'noise_level': random.randint(35, 85),
            'student_focus_score': 0.5,
            'music_playing': False,
        }

    def get_state(self) -> dict:
        """Perception: Return a snapshot of current environment state."""
        return self.state.copy()

    def apply_action(self, action: str) -> str:
        """Apply an agent action and return feedback."""
        if action == 'COOL_ROOM':
            self.state['temperature'] = max(15, self.state['temperature'] - 2)
        elif action == 'HEAT_ROOM':
            self.state['temperature'] = min(35, self.state['temperature'] + 2)
        elif action == 'INCREASE_LIGHT':
            self.state['light_level'] = min(1000, self.state['light_level'] + 100)
        elif action == 'REDUCE_LIGHT':
            self.state['light_level'] = max(0, self.state['light_level'] - 100)
        elif action == 'MUTE_NOISE':
            self.state['noise_level'] = max(30, self.state['noise_level'] - 10)
        elif action == 'PLAY_FOCUS_MUSIC':
            # Extension task: play ambient focus music when environment is
            # already optimal but focus score is still below target.
            # Music is idempotent — toggling it on again has no extra effect.
            self.state['music_playing'] = True
        elif action == 'NO_OP':
            pass

        self._update_focus_score()
        return f"Action '{action}' applied. New state: {self.state}"

    def _update_focus_score(self):
        """Compute focus score from environmental conditions."""
        t = self.state['temperature']
        l = self.state['light_level']
        n = self.state['noise_level']

        temp_ok = 1.0 if 20 <= t <= 24 else max(0.0, 1 - abs(t - 22) * 0.08)
        light_ok = 1.0 if 400 <= l <= 600 else max(0.0, 1 - abs(l - 500) * 0.002)
        noise_ok = 1.0 if n <= 45 else max(0.0, 1 - (n - 45) * 0.03)

        base_score = (temp_ok + light_ok + noise_ok) / 3

        # Music provides a small bonus only when conditions are already decent
        music_bonus = self.MUSIC_FOCUS_BONUS if self.state['music_playing'] else 0.0

        self.state['student_focus_score'] = round(min(1.0, base_score + music_bonus), 3)
