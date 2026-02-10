"""Generate realistic sample data for Claude Cost Optimizer demo."""
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict

# Model pricing (per 1M tokens)
PRICING = {
    "anthropic/claude-opus-4": {"input": 15, "output": 75},
    "anthropic/claude-sonnet-4.5": {"input": 3, "output": 15},
    "anthropic/claude-haiku-3.5": {"input": 0.25, "output": 1.25},
}

TASK_TYPES = {
    "coding": {
        "keywords": ["write", "function", "debug", "refactor", "implement"],
        "weight": 0.40,
        "avg_tokens_in": 800,
        "avg_tokens_out": 600,
    },
    "writing": {
        "keywords": ["write blog", "essay", "email", "content", "article"],
        "weight": 0.25,
        "avg_tokens_in": 500,
        "avg_tokens_out": 1200,
    },
    "research": {
        "keywords": ["analyze", "research", "summarize", "explain", "compare"],
        "weight": 0.20,
        "avg_tokens_in": 600,
        "avg_tokens_out": 800,
    },
    "chat": {
        "keywords": ["what", "how", "why", "can you", "help me"],
        "weight": 0.15,
        "avg_tokens_in": 200,
        "avg_tokens_out": 300,
    },
}

MODEL_DISTRIBUTION = {
    "anthropic/claude-sonnet-4.5": 0.60,
    "anthropic/claude-opus-4": 0.20,
    "anthropic/claude-haiku-3.5": 0.20,
}


def generate_usage_data(days: int = 30, calls_per_day: int = 10) -> List[Dict]:
    """Generate realistic usage data."""
    data = []
    start_date = datetime.now() - timedelta(days=days)
    
    for day in range(days):
        current_date = start_date + timedelta(days=day)
        num_calls = random.randint(calls_per_day - 3, calls_per_day + 5)
        
        for _ in range(num_calls):
            # Pick model based on distribution
            model = random.choices(
                list(MODEL_DISTRIBUTION.keys()),
                weights=list(MODEL_DISTRIBUTION.values())
            )[0]
            
            # Pick task type
            task_type = random.choices(
                list(TASK_TYPES.keys()),
                weights=[t["weight"] for t in TASK_TYPES.values()]
            )[0]
            
            task_info = TASK_TYPES[task_type]
            
            # Generate tokens with variance
            tokens_in = int(random.gauss(task_info["avg_tokens_in"], task_info["avg_tokens_in"] * 0.3))
            tokens_out = int(random.gauss(task_info["avg_tokens_out"], task_info["avg_tokens_out"] * 0.3))
            tokens_in = max(50, tokens_in)
            tokens_out = max(50, tokens_out)
            
            # Calculate cost
            pricing = PRICING[model]
            cost = (tokens_in / 1_000_000 * pricing["input"]) + (tokens_out / 1_000_000 * pricing["output"])
            
            # Random timestamp during the day
            hour = random.randint(8, 22)
            minute = random.randint(0, 59)
            timestamp = current_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            data.append({
                "id": f"gen-{len(data)}",
                "model": model,
                "created_at": timestamp.isoformat(),
                "tokens_prompt": tokens_in,
                "tokens_completion": tokens_out,
                "total_cost": round(cost, 6),
                "task_type": task_type,
            })
    
    return data


def save_sample_data():
    """Save generated data to JSON file."""
    data = generate_usage_data(days=30, calls_per_day=10)
    
    with open("/root/.openclaw/workspace/projects/claude-cost-optimizer/sample_data.json", "w") as f:
        json.dump(data, f, indent=2)
    
    print(f"Generated {len(data)} sample API calls")
    print(f"Total cost: ${sum(d['total_cost'] for d in data):.2f}")


if __name__ == "__main__":
    save_sample_data()
