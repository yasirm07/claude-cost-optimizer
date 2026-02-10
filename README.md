# 💰 Claude Cost Optimizer

**Analyze your Claude API usage and discover cost-saving opportunities**

A Streamlit dashboard that helps you understand your Claude API spending patterns and identifies ways to optimize costs by intelligently routing tasks to the most cost-effective model.

![Dashboard Preview](https://img.shields.io/badge/status-demo-blue)

## 🎯 What It Does

- **Usage Analytics**: Visualize spending trends over time, by model, and by task type
- **Smart Optimization**: Identifies API calls that could use cheaper models without sacrificing quality
- **Cost Simulator**: Interactive tool to explore different model routing strategies
- **Savings Insights**: Quantifies potential monthly savings from optimization opportunities

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/yasirm07/claude-cost-optimizer.git
cd claude-cost-optimizer

# Install dependencies
pip install -r requirements.txt

# Generate sample data (for demo)
python data_generator.py

# Run the dashboard
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

## 📊 Features

### 1. Overview Dashboard
- Total spend and API call volume
- Average cost per call
- Daily spending trends

### 2. Model & Task Analysis
- Spending breakdown by model (Opus, Sonnet, Haiku)
- Cost distribution across task types (coding, writing, research, chat)

### 3. Optimization Engine
- Identifies calls where cheaper models could have been used
- Calculates potential savings per suggestion
- Shows top opportunities ranked by savings

### 4. Interactive Cost Simulator
- Adjust model distribution with sliders
- See projected costs in real-time
- Compare against current spending

## 🔑 Connect Your Real Data

**Currently in demo mode** with sample data. To analyze your actual Claude API usage:

1. Get your OpenRouter API key from https://openrouter.ai/keys
2. Update the data loading function in `app.py` to fetch from OpenRouter API:

```python
import requests

def load_real_data(api_key: str):
    """Fetch real usage data from OpenRouter."""
    headers = {"Authorization": f"Bearer {api_key}"}
    response = requests.get(
        "https://openrouter.ai/api/v1/generation?limit=1000",
        headers=headers
    )
    data = response.json()
    # Process and return DataFrame
    ...
```

3. The dashboard will automatically show your real usage patterns

## 💡 Insights You'll Gain

**Example findings from the demo data:**

- 🎯 **60% of tasks use Sonnet** when Haiku could handle simple queries
- 💰 **Potential savings of $1.50/month** by smart routing
- 📈 **Coding tasks cost 40%** of total spend (biggest optimization opportunity)
- ⚡ **Chat tasks** are perfect candidates for Haiku (85% cheaper)

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Charts**: Plotly
- **Data**: Pandas
- **Analysis**: Python 3.11+

## 📈 Model Pricing (per 1M tokens)

| Model | Input | Output |
|-------|-------|--------|
| **Opus 4** | $15 | $75 |
| **Sonnet 4.5** | $3 | $15 |
| **Haiku 3.5** | $0.25 | $1.25 |

## 🎓 Use Cases

- **Personal API optimization**: Reduce your monthly Claude API costs
- **Team analytics**: Understand usage patterns across your organization
- **Product insights**: Show cost-conscious product thinking to recruiters/interviewers
- **Model selection**: Learn which model fits which task type best

## 📝 Sample Data

The demo includes 30 days of realistic usage:
- **314 API calls** across Opus, Sonnet, and Haiku
- **Total spend**: $6.01
- **Task distribution**: 40% coding, 25% writing, 20% research, 15% chat

Generated to reflect real-world usage patterns.

## 🚢 Deployment

Deploy to Streamlit Cloud (free):

1. Push this repo to GitHub
2. Go to https://share.streamlit.io
3. Connect your repo
4. Deploy!

Your dashboard will be live at `https://[your-app-name].streamlit.app`

## 🤝 Contributing

Built as a product demo for AI cost optimization. Feel free to fork and extend!

## 📄 License

MIT

---

**Built by Yasir Mohammad** | [GitHub](https://github.com/yasirm07) | [LinkedIn](https://linkedin.com/in/yasirm)

*Demonstrating product thinking + data analysis for AI cost optimization*
