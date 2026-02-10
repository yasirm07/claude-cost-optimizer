"""Claude Cost Optimizer - Streamlit Dashboard

A tool to analyze and optimize Claude API usage costs.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
from pathlib import Path

# Page config
st.set_page_config(
    page_title="Claude Cost Optimizer",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Pricing data
PRICING = {
    "anthropic/claude-opus-4": {"input": 15, "output": 75, "name": "Opus 4"},
    "anthropic/claude-sonnet-4.5": {"input": 3, "output": 15, "name": "Sonnet 4.5"},
    "anthropic/claude-haiku-3.5": {"input": 0.25, "output": 1.25, "name": "Haiku 3.5"},
}

MODEL_COLORS = {
    "anthropic/claude-opus-4": "#FF6B6B",
    "anthropic/claude-sonnet-4.5": "#4ECDC4",
    "anthropic/claude-haiku-3.5": "#95E1D3",
}

@st.cache_data
def load_data():
    """Load usage data from JSON file."""
    data_path = Path(__file__).parent / "sample_data.json"
    
    if not data_path.exists():
        st.error("Sample data not found. Run data_generator.py first.")
        return pd.DataFrame()
    
    with open(data_path) as f:
        data = json.load(f)
    
    df = pd.DataFrame(data)
    df['created_at'] = pd.to_datetime(df['created_at'])
    df['date'] = df['created_at'].dt.date
    df['model_name'] = df['model'].map(lambda x: PRICING.get(x, {}).get('name', x))
    
    return df

def calculate_optimization_opportunities(df):
    """Identify calls that could use cheaper models."""
    opportunities = []
    
    for idx, row in df.iterrows():
        current_model = row['model']
        task_type = row['task_type']
        tokens_out = row['tokens_completion']
        
        # Simple heuristic: suggest Haiku for short outputs in simple tasks
        if current_model == "anthropic/claude-sonnet-4.5":
            if task_type == "chat" and tokens_out < 400:
                suggested_model = "anthropic/claude-haiku-3.5"
                current_cost = row['total_cost']
                
                # Calculate what it would cost with Haiku
                pricing_haiku = PRICING[suggested_model]
                new_cost = (
                    row['tokens_prompt'] / 1_000_000 * pricing_haiku['input'] +
                    row['tokens_completion'] / 1_000_000 * pricing_haiku['output']
                )
                
                savings = current_cost - new_cost
                
                if savings > 0:
                    opportunities.append({
                        'id': row['id'],
                        'date': row['created_at'],
                        'task_type': task_type,
                        'current_model': PRICING[current_model]['name'],
                        'suggested_model': PRICING[suggested_model]['name'],
                        'current_cost': current_cost,
                        'new_cost': new_cost,
                        'savings': savings,
                    })
        
        elif current_model == "anthropic/claude-opus-4":
            # Suggest downgrade from Opus
            if task_type in ["chat", "writing"] and tokens_out < 800:
                suggested_model = "anthropic/claude-sonnet-4.5"
                current_cost = row['total_cost']
                
                pricing_sonnet = PRICING[suggested_model]
                new_cost = (
                    row['tokens_prompt'] / 1_000_000 * pricing_sonnet['input'] +
                    row['tokens_completion'] / 1_000_000 * pricing_sonnet['output']
                )
                
                savings = current_cost - new_cost
                
                if savings > 0:
                    opportunities.append({
                        'id': row['id'],
                        'date': row['created_at'],
                        'task_type': task_type,
                        'current_model': PRICING[current_model]['name'],
                        'suggested_model': PRICING[suggested_model]['name'],
                        'current_cost': current_cost,
                        'new_cost': new_cost,
                        'savings': savings,
                    })
    
    return pd.DataFrame(opportunities)

def main():
    st.title("💰 Claude Cost Optimizer")
    st.markdown("**Analyze your Claude API usage and discover cost-saving opportunities**")
    
    # Data source notice
    st.info("📊 **Demo Mode**: Currently showing sample data (30 days, ~300 API calls). Connect your OpenRouter API key to analyze real usage.")
    
    # Load data
    df = load_data()
    
    if df.empty:
        st.stop()
    
    # Sidebar filters
    st.sidebar.header("Filters")
    
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(df['date'].min(), df['date'].max()),
        min_value=df['date'].min(),
        max_value=df['date'].max()
    )
    
    if len(date_range) == 2:
        mask = (df['date'] >= date_range[0]) & (df['date'] <= date_range[1])
        df_filtered = df[mask]
    else:
        df_filtered = df
    
    selected_models = st.sidebar.multiselect(
        "Models",
        options=df['model_name'].unique(),
        default=df['model_name'].unique()
    )
    
    df_filtered = df_filtered[df_filtered['model_name'].isin(selected_models)]
    
    # Key Metrics
    st.header("📈 Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_cost = df_filtered['total_cost'].sum()
    total_calls = len(df_filtered)
    avg_cost_per_call = total_cost / total_calls if total_calls > 0 else 0
    total_tokens = df_filtered['tokens_prompt'].sum() + df_filtered['tokens_completion'].sum()
    
    col1.metric("Total Spend", f"${total_cost:.2f}")
    col2.metric("API Calls", f"{total_calls:,}")
    col3.metric("Avg Cost/Call", f"${avg_cost_per_call:.4f}")
    col4.metric("Total Tokens", f"{total_tokens:,}")
    
    # Spend over time
    st.header("💵 Spend Trends")
    
    daily_spend = df_filtered.groupby('date')['total_cost'].sum().reset_index()
    daily_spend = daily_spend.sort_values('date')
    
    fig_spend = px.line(
        daily_spend,
        x='date',
        y='total_cost',
        title='Daily Spend',
        labels={'total_cost': 'Cost ($)', 'date': 'Date'},
    )
    fig_spend.update_traces(line_color='#4ECDC4', line_width=2)
    fig_spend.update_layout(hovermode='x unified')
    st.plotly_chart(fig_spend, use_container_width=True)
    
    # Model breakdown
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Spend by Model")
        model_spend = df_filtered.groupby('model_name')['total_cost'].sum().reset_index()
        model_spend = model_spend.sort_values('total_cost', ascending=False)
        
        fig_model = px.pie(
            model_spend,
            values='total_cost',
            names='model_name',
            color='model_name',
            color_discrete_map={
                'Opus 4': MODEL_COLORS['anthropic/claude-opus-4'],
                'Sonnet 4.5': MODEL_COLORS['anthropic/claude-sonnet-4.5'],
                'Haiku 3.5': MODEL_COLORS['anthropic/claude-haiku-3.5'],
            }
        )
        st.plotly_chart(fig_model, use_container_width=True)
    
    with col2:
        st.subheader("Spend by Task Type")
        task_spend = df_filtered.groupby('task_type')['total_cost'].sum().reset_index()
        task_spend = task_spend.sort_values('total_cost', ascending=False)
        
        fig_task = px.bar(
            task_spend,
            x='task_type',
            y='total_cost',
            color='task_type',
            labels={'total_cost': 'Cost ($)', 'task_type': 'Task Type'},
        )
        st.plotly_chart(fig_task, use_container_width=True)
    
    # Optimization Opportunities
    st.header("🎯 Cost Optimization Opportunities")
    
    opportunities = calculate_optimization_opportunities(df_filtered)
    
    if not opportunities.empty:
        total_savings = opportunities['savings'].sum()
        num_opportunities = len(opportunities)
        
        st.success(f"**Found {num_opportunities} optimization opportunities** with potential savings of **${total_savings:.2f}**")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Top Opportunities")
            top_opp = opportunities.nlargest(10, 'savings')[['date', 'task_type', 'current_model', 'suggested_model', 'savings']]
            top_opp['date'] = pd.to_datetime(top_opp['date']).dt.strftime('%Y-%m-%d %H:%M')
            top_opp['savings'] = top_opp['savings'].apply(lambda x: f"${x:.4f}")
            st.dataframe(top_opp, use_container_width=True, hide_index=True)
        
        with col2:
            st.subheader("Savings by Suggestion")
            suggestion_savings = opportunities.groupby('suggested_model')['savings'].sum().reset_index()
            suggestion_savings = suggestion_savings.sort_values('savings', ascending=False)
            
            for _, row in suggestion_savings.iterrows():
                st.metric(f"Switch to {row['suggested_model']}", f"${row['savings']:.2f}")
    else:
        st.info("No optimization opportunities found with current settings.")
    
    # Interactive Simulator
    st.header("🔧 Cost Simulator")
    st.markdown("Explore how different model choices affect your costs")
    
    col1, col2 = st.columns(2)
    
    with col1:
        haiku_pct = st.slider(
            "% of tasks routed to Haiku",
            min_value=0,
            max_value=100,
            value=int(len(df_filtered[df_filtered['model'] == 'anthropic/claude-haiku-3.5']) / len(df_filtered) * 100) if len(df_filtered) > 0 else 20,
            step=5
        )
    
    with col2:
        opus_pct = st.slider(
            "% of tasks routed to Opus",
            min_value=0,
            max_value=100,
            value=int(len(df_filtered[df_filtered['model'] == 'anthropic/claude-opus-4']) / len(df_filtered) * 100) if len(df_filtered) > 0 else 20,
            step=5
        )
    
    sonnet_pct = 100 - haiku_pct - opus_pct
    
    if sonnet_pct < 0:
        st.warning("Total percentage cannot exceed 100%. Adjust the sliders.")
    else:
        # Simulate new distribution
        avg_call_tokens_in = df_filtered['tokens_prompt'].mean()
        avg_call_tokens_out = df_filtered['tokens_completion'].mean()
        
        simulated_cost = (
            (haiku_pct / 100) * total_calls * (
                avg_call_tokens_in / 1_000_000 * PRICING['anthropic/claude-haiku-3.5']['input'] +
                avg_call_tokens_out / 1_000_000 * PRICING['anthropic/claude-haiku-3.5']['output']
            ) +
            (sonnet_pct / 100) * total_calls * (
                avg_call_tokens_in / 1_000_000 * PRICING['anthropic/claude-sonnet-4.5']['input'] +
                avg_call_tokens_out / 1_000_000 * PRICING['anthropic/claude-sonnet-4.5']['output']
            ) +
            (opus_pct / 100) * total_calls * (
                avg_call_tokens_in / 1_000_000 * PRICING['anthropic/claude-opus-4']['input'] +
                avg_call_tokens_out / 1_000_000 * PRICING['anthropic/claude-opus-4']['output']
            )
        )
        
        savings_vs_current = total_cost - simulated_cost
        savings_pct = (savings_vs_current / total_cost * 100) if total_cost > 0 else 0
        
        st.metric(
            "Projected Cost with New Distribution",
            f"${simulated_cost:.2f}",
            delta=f"-${savings_vs_current:.2f} ({savings_pct:.1f}%)" if savings_vs_current > 0 else f"+${-savings_vs_current:.2f} ({-savings_pct:.1f}%)",
            delta_color="normal" if savings_vs_current > 0 else "inverse"
        )
        
        # Show breakdown
        st.markdown("**Projected Monthly Breakdown:**")
        breakdown_df = pd.DataFrame({
            'Model': ['Haiku 3.5', 'Sonnet 4.5', 'Opus 4'],
            'Distribution': [f'{haiku_pct}%', f'{sonnet_pct}%', f'{opus_pct}%'],
            'Est. Cost': [
                f"${haiku_pct/100 * total_calls * (avg_call_tokens_in/1_000_000*PRICING['anthropic/claude-haiku-3.5']['input'] + avg_call_tokens_out/1_000_000*PRICING['anthropic/claude-haiku-3.5']['output']):.2f}",
                f"${sonnet_pct/100 * total_calls * (avg_call_tokens_in/1_000_000*PRICING['anthropic/claude-sonnet-4.5']['input'] + avg_call_tokens_out/1_000_000*PRICING['anthropic/claude-sonnet-4.5']['output']):.2f}",
                f"${opus_pct/100 * total_calls * (avg_call_tokens_in/1_000_000*PRICING['anthropic/claude-opus-4']['input'] + avg_call_tokens_out/1_000_000*PRICING['anthropic/claude-opus-4']['output']):.2f}",
            ]
        })
        st.dataframe(breakdown_df, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()
