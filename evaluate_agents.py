import random

from environment import StudyRoomEnvironment
from rule_based_agent import RuleBasedAgent
from llm_agent import LLMAgent


def run_experiment(AgentClass, label: str, seed: int = 42, n_runs: int = 5, **kwargs) -> list:
    """Run an agent class for n_runs identical seeds and collect results."""
    results = []
    for i in range(n_runs):
        random.seed(seed + i)
        env = StudyRoomEnvironment()
        agent = AgentClass(env, **kwargs)
        agent.run(steps=20)
        final_score = agent.history[-1]['focus']
        steps_to_goal = next(
            (h['step'] for h in agent.history if h['focus'] >= 0.75),
            None,
        )
        results.append({
            'run': i + 1,
            'final_score': final_score,
            'steps_to_goal': steps_to_goal,
        })
    return results


def print_report(label: str, results: list):
    print(f'\n=== EVALUATION REPORT — {label} ===')
    for r in results:
        goal_str = f"Step {r['steps_to_goal']}" if r['steps_to_goal'] else 'Not reached'
        print(f"  Run {r['run']}: Final Score={r['final_score']:.3f} | Goal reached at: {goal_str}")

    n = len(results)
    avg_score = sum(r['final_score'] for r in results) / n
    goal_rate = sum(1 for r in results if r['steps_to_goal']) / n * 100
    successes = [r['steps_to_goal'] for r in results if r['steps_to_goal']]
    avg_steps = sum(successes) / len(successes) if successes else float('inf')

    print(f'\n  Average Final Focus Score : {avg_score:.3f}')
    print(f'  Goal Achievement Rate     : {goal_rate:.0f}%')
    print(f'  Avg Steps to Goal         : {avg_steps:.1f}')


def compare(rule_results: list, llm_results: list):
    print('\n=== HEAD-TO-HEAD COMPARISON ===')
    headers = ['Metric', 'Rule-Based', 'LLM-Driven']
    rows = [
        ('Avg Final Score',
         f"{sum(r['final_score'] for r in rule_results)/len(rule_results):.3f}",
         f"{sum(r['final_score'] for r in llm_results)/len(llm_results):.3f}"),
        ('Goal Rate',
         f"{sum(1 for r in rule_results if r['steps_to_goal'])/len(rule_results)*100:.0f}%",
         f"{sum(1 for r in llm_results if r['steps_to_goal'])/len(llm_results)*100:.0f}%"),
    ]
    col_w = 20
    print(f"  {'Metric':<{col_w}} {'Rule-Based':<{col_w}} {'LLM-Driven':<{col_w}}")
    print(f"  {'-'*col_w} {'-'*col_w} {'-'*col_w}")
    for label, rule_val, llm_val in rows:
        print(f"  {label:<{col_w}} {rule_val:<{col_w}} {llm_val:<{col_w}}")


if __name__ == '__main__':
    print('Running Rule-Based Agent evaluation...')
    rule_results = run_experiment(RuleBasedAgent, 'Rule-Based Agent')
    print_report('Rule-Based Agent', rule_results)

    print('\nRunning LLM-Driven Agent evaluation...')
    llm_results = run_experiment(LLMAgent, 'LLM-Driven Agent')
    print_report('LLM-Driven Agent', llm_results)

    compare(rule_results, llm_results)
