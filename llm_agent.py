import os

from dotenv import load_dotenv
from openai import OpenAI

from agent_core import StudyRoomAgent
from environment import StudyRoomEnvironment

load_dotenv()


class LLMAgent(StudyRoomAgent):
    """Agent that uses an OpenAI LLM as its reasoning engine.

    Instead of hard-coded IF-THEN rules, the agent serialises the current
    environment state into a natural language prompt and asks the LLM to
    choose the best action. This demonstrates how modern agentic systems
    use LLMs as a flexible, adaptive reasoning core.
    """

    VALID_ACTIONS = [
        'COOL_ROOM', 'HEAT_ROOM',
        'INCREASE_LIGHT', 'REDUCE_LIGHT',
        'MUTE_NOISE',
        'PLAY_FOCUS_MUSIC',
        'NO_OP',
    ]

    def __init__(self, env: StudyRoomEnvironment, model: str = 'gpt-4o-mini'):
        super().__init__(env)
        api_key = os.environ.get('OPENAI_API_KEY')
        if not api_key:
            raise EnvironmentError(
                'OPENAI_API_KEY not found. '
                'Copy .env.example to .env and add your key.'
            )
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def reason(self, state: dict) -> str:
        """Ask the LLM to choose the best action given the current state."""
        prompt = f"""You are an AI controller for a smart study room.
Current sensor readings:
  - Temperature : {state['temperature']:.1f}°C  (ideal: 20–24°C)
  - Light level : {state['light_level']} lux     (ideal: 400–600 lux)
  - Noise level : {state['noise_level']} dB      (ideal: ≤ 45 dB)
  - Focus music : {'ON' if state['music_playing'] else 'OFF'}
  - Focus score : {state['student_focus_score']:.3f}  (goal: > 0.75)

Choose EXACTLY ONE action from this list:
{self.VALID_ACTIONS}

Rules:
- Fix the most impactful problem first (temperature > noise > light).
- Use PLAY_FOCUS_MUSIC only when all physical conditions are already ideal.
- Reply with ONLY the action name — no explanation, no punctuation.
"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{'role': 'user', 'content': prompt}],
                max_tokens=20,
                temperature=0,
            )
            action = response.choices[0].message.content.strip().upper()
            return action if action in self.VALID_ACTIONS else 'NO_OP'
        except Exception as exc:
            print(f'  [LLMAgent] API error: {exc} — defaulting to NO_OP')
            return 'NO_OP'


if __name__ == '__main__':
    env = StudyRoomEnvironment()
    agent = LLMAgent(env)
    agent.run(steps=10)
