import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from collections import deque
import copy

DARK_SLATE = "#55597A"
MEDIUM_BLUE = "#98A3BC"
LIGHT_BEIGE = "#D9CEC2"
CREAM = "#F5EBD9"
st.set_page_config(
    page_title="CPU Scheduling Simulator",
    page_icon="⚙️",
    layout="wide"
)
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    
    * {{
        font-family: 'Inter', sans-serif;
    }}
    
    .main {{
        background-color: {CREAM};
    }}
    
    .stApp {{
        background-color: {CREAM};
    }}
    
    .main-header {{
        font-size: 2.5rem;
        font-weight: 700;
        color: {DARK_SLATE};
        text-align: center;
        margin-bottom: 2rem;
        padding: 1.5rem;
        background: linear-gradient(135deg, {CREAM} 0%, {LIGHT_BEIGE} 100%);
        border-radius: 15px;
        box-shadow: 0 4px 6px rgba(85, 89, 122, 0.1);
    }}
    
    .section-header {{
        font-size: 1.5rem;
        font-weight: 600;
        color: {DARK_SLATE};
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid {MEDIUM_BLUE};
    }}
    
    .metric-card {{
        background: linear-gradient(135deg, {DARK_SLATE} 0%, {MEDIUM_BLUE} 100%);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        color: white;
        box-shadow: 0 4px 6px rgba(85, 89, 122, 0.2);
        transition: transform 0.3s ease;
    }}
    
    .metric-card:hover {{
        transform: translateY(-5px);
    }}
    
    .metric-value {{
        font-size: 2rem;
        font-weight: 700;
        margin: 0.5rem 0;
    }}
    
    .metric-label {{
        font-size: 0.9rem;
        opacity: 0.9;
    }}
    
    .sidebar .sidebar-content {{
        background-color: {DARK_SLATE};
        color: {CREAM};
    }}
    
    .stSidebar {{
        background-color: {DARK_SLATE};
    }}
    
    .stButton>button {{
        background-color: {MEDIUM_BLUE};
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }}
    
    .stButton>button:hover {{
        background-color: {DARK_SLATE};
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(85, 89, 122, 0.3);
    }}
    
    .expander {{
        background-color: {LIGHT_BEIGE};
        border-radius: 8px;
        padding: 1rem;
        margin: 0.5rem 0;
    }}
    
    .process-info {{
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid {MEDIUM_BLUE};
        margin: 0.5rem 0;
    }}
    
    .best-algorithm {{
        background: linear-gradient(135deg, {MEDIUM_BLUE} 0%, {DARK_SLATE} 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(85, 89, 122, 0.2);
    }}
    
    div[data-testid="stMetricValue"] {{
        color: {DARK_SLATE};
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 24px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        height: 50px;
        padding-left: 20px;
        padding-right: 20px;
        background-color: {LIGHT_BEIGE};
        border-radius: 8px;
        color: {DARK_SLATE};
        font-weight: 600;
    }}
    
    .stTabs [aria-selected="true"] {{
        background-color: {DARK_SLATE};
        color: white;
    }}
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-header">⚙️ CPU Process Scheduling Simulator</p>', unsafe_allow_html=True)
def fcfs(processes):
    processes = sorted(processes, key=lambda x: x["arrival"])
    time = 0
    result = []
    for p in processes:
        if time < p["arrival"]:
            time = p["arrival"]
        start = time
        finish = start + p["burst"]
        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]
        result.append({
            "id": p["id"], 
            "start": start,  
            "finish": finish,
            "waiting": waiting,  
            "turnaround": turnaround,
            "burst": p["burst"],
            "arrival": p["arrival"]
        })
        time = finish
    return result

def sjf(processes):
    processes = sorted(processes, key=lambda x: x["arrival"])
    time = 0
    ready = []
    result = []
    completed = set()
    
    while len(completed) < len(processes):
        for p in processes:
            if p["arrival"] <= time and p["id"] not in completed and p not in ready:
                ready.append(p)
        
        if not ready:
            time += 1
            continue
        
        ready.sort(key=lambda x: x["burst"])
        p = ready.pop(0)
        completed.add(p["id"])
        
        start = time
        finish = start + p["burst"]
        waiting = start - p["arrival"]
        turnaround = finish - p["arrival"]
        
        result.append({
            "id": p["id"], 
            "start": start,  
            "finish": finish,
            "waiting": waiting,  
            "turnaround": turnaround,
            "burst": p["burst"],
            "arrival": p["arrival"]
        })
        time = finish
    
    return result

def round_robin(processes, quantum):
    queue = deque()
    time = 0
    processes = sorted(processes, key=lambda x: x["arrival"])
    remaining = {p["id"]: p["burst"] for p in processes}
    result = {p["id"]: {"start_times": [], "finish": 0} for p in processes}
    i = 0
    
    while len(result) > 0 and any(remaining[p["id"]] > 0 for p in processes if p["id"] in result):
        while i < len(processes) and processes[i]["arrival"] <= time:
            queue.append(processes[i])
            i += 1
        
        if not queue:
            time += 1
            continue
        
        p = queue.popleft()
        pid = p["id"]
        
        if remaining[pid] <= 0:
            continue
        
        exec_time = min(quantum, remaining[pid])
        start = time
        time += exec_time
        remaining[pid] -= exec_time
        
        if start not in result[pid]["start_times"]:
            result[pid]["start_times"].append(start)
        result[pid]["finish"] = time
        
        while i < len(processes) and processes[i]["arrival"] <= time:
            queue.append(processes[i])
            i += 1
        
        if remaining[pid] > 0:
            queue.append(p)
    
    final_result = []
    for p in processes:
        pid = p["id"]
        if pid in result:
            turnaround = result[pid]["finish"] - p["arrival"]
            waiting = turnaround - p["burst"]
            final_result.append({
                "id": pid,
                "start": result[pid]["start_times"][0] if result[pid]["start_times"] else 0,
                "finish": result[pid]["finish"],
                "waiting": waiting,
                "turnaround": turnaround,
                "burst": p["burst"],
                "arrival": p["arrival"]
            })
    
    return final_result

def get_avg(results):
    if not results:
        return 0, 0
    total_w = sum(r["waiting"] for r in results)
    total_t = sum(r["turnaround"] for r in results)
    count = len(results)
    return total_w / count, total_t / count
def draw_gantt_chart(results, algorithm_name):
    fig, ax = plt.subplots(figsize=(10, 3), facecolor=CREAM)
    ax.set_facecolor(CREAM)
    
    colors = [DARK_SLATE, MEDIUM_BLUE, LIGHT_BEIGE, '#8B9AB4', '#A8B5C7', '#C5D0E0']
    
    for i, r in enumerate(results):
        color_idx = i % len(colors)
        ax.barh(r["id"], r["finish"] - r["start"], 
                left=r["start"], color=colors[color_idx], 
                edgecolor=DARK_SLATE, linewidth=1.5, alpha=0.85)
        ax.text(r["start"] + (r["finish"] - r["start"])/2, r["id"], 
                f"{r['start']}-{r['finish']}", 
                ha='center', va='center', fontsize=9, fontweight='bold', color='white')
    
    ax.set_xlabel("Time", fontsize=11, fontweight='600', color=DARK_SLATE)
    ax.set_ylabel("Process", fontsize=11, fontweight='600', color=DARK_SLATE)
    ax.set_title(f"Gantt Chart - {algorithm_name}", fontsize=13, fontweight='bold', color=DARK_SLATE, pad=15)
    ax.set_xlim(0, max(r["finish"] for r in results) * 1.1 if results else 10)
    ax.grid(axis='x', alpha=0.3, color=MEDIUM_BLUE)
    plt.tight_layout()
    return fig

def create_comparison_chart(fcfs_avg, sjf_avg, rr_avg):
    algorithms = ['FCFS', 'SJF', 'RR']
    waiting_times = [fcfs_avg[0], sjf_avg[0], rr_avg[0]]
    turnaround_times = [fcfs_avg[1], sjf_avg[1], rr_avg[1]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Waiting Time',
        x=algorithms,
        y=waiting_times,
        marker_color=DARK_SLATE,
        text=[f'{w:.2f}' for w in waiting_times],
        textposition='auto',
        textfont=dict(color='white', size=11, family='Inter'),
        hovertemplate='<b>%{x}</b><br>Waiting Time: %{y:.2f}<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        name='Turnaround Time',
        x=algorithms,
        y=turnaround_times,
        marker_color=MEDIUM_BLUE,
        text=[f'{t:.2f}' for t in turnaround_times],
        textposition='auto',
        textfont=dict(color='white', size=11, family='Inter'),
        hovertemplate='<b>%{x}</b><br>Turnaround Time: %{y:.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='Algorithm Performance Comparison',
            font=dict(size=18, color=DARK_SLATE, family='Inter'),
            x=0.5
        ),
        barmode='group',
        xaxis_title=dict(
            text='Scheduling Algorithm',
            font=dict(size=13, color=DARK_SLATE, family='Inter')
        ),
        yaxis_title=dict(
            text='Time Units',
            font=dict(size=13, color=DARK_SLATE, family='Inter')
        ),
        height=500,
        plot_bgcolor=CREAM,
        paper_bgcolor=CREAM,
        font=dict(family='Inter', size=12),
        showlegend=True,
        legend=dict(
            bgcolor='rgba(245, 235, 217, 0.8)',
            bordercolor=DARK_SLATE,
            borderwidth=1
        ),
        xaxis=dict(gridcolor=LIGHT_BEIGE),
        yaxis=dict(gridcolor=LIGHT_BEIGE)
    )
    
    return fig

def create_process_table(results, algorithm_name):
    df = pd.DataFrame(results)
    df = df[['id', 'arrival', 'burst', 'start', 'finish', 'waiting', 'turnaround']]
    df.columns = ['Process ID', 'Arrival Time', 'Burst Time', 'Start Time', 
                  'Finish Time', 'Waiting Time', 'Turnaround Time']
    return df

def create_pie_chart(values, labels, title):
    fig = px.pie(
        values=values,
        names=labels,
        title=title,
        color_discrete_sequence=[DARK_SLATE, MEDIUM_BLUE, LIGHT_BEIGE],
        hole=0.4
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        textfont=dict(size=11, color='white', family='Inter'),
        marker=dict(line=dict(color=CREAM, width=2))
    )
    
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=14, color=DARK_SLATE, family='Inter'),
            x=0.5
        ),
        height=400,
        paper_bgcolor=CREAM,
        plot_bgcolor=CREAM,
        showlegend=True,
        legend=dict(
            bgcolor='rgba(245, 235, 217, 0.8)',
            bordercolor=DARK_SLATE,
            borderwidth=1
        )
    )
    
    return fig
with st.sidebar:
    st.markdown(f"""
        <div style='text-align: center; padding: 1rem; background-color: {MEDIUM_BLUE}; 
                    border-radius: 10px; margin-bottom: 1.5rem;'>
            <h3 style='color: white; margin: 0;'>⚙️ Configuration</h3>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 📝 Process Input")
    
    num_processes = st.number_input(
        "Number of Processes", 
        min_value=1, 
        max_value=10, 
        value=4,
        help="Enter the number of processes (1-10)"
    )
    
    st.markdown("---")
    st.markdown("### Process Details")
    processes = []
    
    for i in range(num_processes):
        with st.expander(f"Process P{i+1}", expanded=(i==0)):
            pid = f"P{i+1}"
            arrival = st.number_input(
                f"Arrival Time", 
                min_value=0, 
                value=0, 
                key=f"arrival_{i}",
                help=f"Arrival time for {pid}"
            )
            burst = st.number_input(
                f"Burst Time", 
                min_value=1, 
                value=5, 
                key=f"burst_{i}",
                help=f"Burst time for {pid}"
            )
            processes.append({
                "id": pid, 
                "arrival": arrival, 
                "burst": burst
            })
    
    st.markdown("---")
    quantum = st.number_input(
        "Time Quantum", 
        min_value=1, 
        max_value=10, 
        value=2,
        help="Time slice for Round Robin algorithm"
    )
    
    st.markdown("---")
    run_simulation = st.button(" Run Simulation", type="primary", use_container_width=True)
if run_simulation or 'results' in st.session_state:
    st.session_state['results'] = True
    st.markdown('<p class="section-header">📋 Process Information</p>', unsafe_allow_html=True)
    input_df = pd.DataFrame(processes)
    st.dataframe(
        input_df.style.set_properties(**{
            'background-color': LIGHT_BEIGE,
            'color': DARK_SLATE,
            'border-color': MEDIUM_BLUE
        }),
        use_container_width=True
    )
    fcfs_res = fcfs(copy.deepcopy(processes))
    sjf_res = sjf(copy.deepcopy(processes))
    rr_res = round_robin(copy.deepcopy(processes), quantum)
    
    fcfs_avg = get_avg(fcfs_res)
    sjf_avg = get_avg(sjf_res)
    rr_avg = get_avg(rr_res)
    st.markdown('<p class="section-header">📊 Performance Metrics</p>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 1.2rem; margin-bottom: 0.5rem;">🔵 FCFS</div>
                <div class="metric-value">{fcfs_avg[0]:.2f}</div>
                <div class="metric-label">Avg Waiting Time</div>
                <div class="metric-value" style="margin-top: 0.75rem;">{fcfs_avg[1]:.2f}</div>
                <div class="metric-label">Avg Turnaround Time</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 1.2rem; margin-bottom: 0.5rem;">🟢 SJF</div>
                <div class="metric-value">{sjf_avg[0]:.2f}</div>
                <div class="metric-label">Avg Waiting Time</div>
                <div class="metric-value" style="margin-top: 0.75rem;">{sjf_avg[1]:.2f}</div>
                <div class="metric-label">Avg Turnaround Time</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 1.2rem; margin-bottom: 0.5rem;">🟡 Round Robin</div>
                <div class="metric-value">{rr_avg[0]:.2f}</div>
                <div class="metric-label">Avg Waiting Time</div>
                <div class="metric-value" style="margin-top: 0.75rem;">{rr_avg[1]:.2f}</div>
                <div class="metric-label">Avg Turnaround Time</div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Gantt Charts", "📊 Comparison", "📄 Detailed Results", "📉 Analytics"])
    
    with tab1:
        st.markdown("### Gantt Chart Visualizations")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.pyplot(draw_gantt_chart(fcfs_res, "FCFS"), use_container_width=True)
            st.pyplot(draw_gantt_chart(sjf_res, "SJF"), use_container_width=True)
        
        with col2:
            st.pyplot(draw_gantt_chart(rr_res, f"Round Robin (Q={quantum})"), use_container_width=True)
    
    with tab2:
        st.markdown("### Algorithm Comparison")
        st.plotly_chart(create_comparison_chart(fcfs_avg, sjf_avg, rr_avg), use_container_width=True)
        st.markdown("### 🏆 Best Algorithm")
        
        best_waiting = min([('FCFS', fcfs_avg[0]), ('SJF', sjf_avg[0]), ('RR', rr_avg[0])], key=lambda x: x[1])
        best_turnaround = min([('FCFS', fcfs_avg[1]), ('SJF', sjf_avg[1]), ('RR', rr_avg[1])], key=lambda x: x[1])
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
                <div class="best-algorithm">
                    <h3 style='margin: 0 0 0.5rem 0;'>⏱️ Best Waiting Time</h3>
                    <div style='font-size: 1.5rem; font-weight: bold;'>{best_waiting[0]}</div>
                    <div style='font-size: 1.2rem; margin-top: 0.5rem;'>{best_waiting[1]:.2f} time units</div>
                </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
                <div class="best-algorithm">
                    <h3 style='margin: 0 0 0.5rem 0;'>🔄 Best Turnaround Time</h3>
                    <div style='font-size: 1.5rem; font-weight: bold;'>{best_turnaround[0]}</div>
                    <div style='font-size: 1.2rem; margin-top: 0.5rem;'>{best_turnaround[1]:.2f} time units</div>
                </div>
            """, unsafe_allow_html=True)
    
    with tab3:
        st.markdown("### Detailed Process Results")
        
        st.markdown("#### FCFS Results")
        st.dataframe(
            create_process_table(fcfs_res, "FCFS").style.set_properties(**{
                'background-color': LIGHT_BEIGE,
                'color': DARK_SLATE,
                'border': f'1px solid {MEDIUM_BLUE}'
            }),
            use_container_width=True
        )
        
        st.markdown("#### SJF Results")
        st.dataframe(
            create_process_table(sjf_res, "SJF").style.set_properties(**{
                'background-color': LIGHT_BEIGE,
                'color': DARK_SLATE,
                'border': f'1px solid {MEDIUM_BLUE}'
            }),
            use_container_width=True
        )
        
        st.markdown(f"#### Round Robin Results (Quantum = {quantum})")
        st.dataframe(
            create_process_table(rr_res, "RR").style.set_properties(**{
                'background-color': LIGHT_BEIGE,
                'color': DARK_SLATE,
                'border': f'1px solid {MEDIUM_BLUE}'
            }),
            use_container_width=True
        )
    
    with tab4:
        st.markdown("### Performance Analytics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.plotly_chart(
                create_pie_chart(
                    [fcfs_avg[0], sjf_avg[0], rr_avg[0]],
                    ['FCFS', 'SJF', 'RR'],
                    'Average Waiting Time Distribution'
                ),
                use_container_width=True
            )
        
        with col2:
            st.plotly_chart(
                create_pie_chart(
                    [fcfs_avg[1], sjf_avg[1], rr_avg[1]],
                    ['FCFS', 'SJF', 'RR'],
                    'Average Turnaround Time Distribution'
                ),
                use_container_width=True
            )
        st.markdown("### Performance Trend")
        df_trend = pd.DataFrame({
            'Algorithm': ['FCFS', 'SJF', 'RR'],
            'Waiting Time': [fcfs_avg[0], sjf_avg[0], rr_avg[0]],
            'Turnaround Time': [fcfs_avg[1], sjf_avg[1], rr_avg[1]]
        })
        
        fig_line = px.line(
            df_trend, 
            x='Algorithm',
            y=['Waiting Time', 'Turnaround Time'],
            title='Performance Comparison Across Algorithms',
            markers=True,
            color_discrete_sequence=[DARK_SLATE, MEDIUM_BLUE]
        )
        
        fig_line.update_layout(
            plot_bgcolor=CREAM,
            paper_bgcolor=CREAM,
            font=dict(family='Inter', size=12),
            xaxis=dict(gridcolor=LIGHT_BEIGE),
            yaxis=dict(gridcolor=LIGHT_BEIGE),
            title=dict(
                text='Performance Comparison Across Algorithms',
                font=dict(size=16, color=DARK_SLATE, family='Inter'),
                x=0.5
            )
        )
        
        fig_line.update_traces(
            line=dict(width=3),
            marker=dict(size=8)
        )
        
        st.plotly_chart(fig_line, use_container_width=True)

else:
    st.info("👈 Configure processes in the sidebar and click 'Run Simulation' to start!")

# Footer
st.markdown("---")
st.markdown(f"""
<div style='text-align: center; color: {DARK_SLATE}; padding: 1rem;'>
    <p style='font-weight: 600;'>CPU Scheduling Simulator</p>
    <p style='font-size: 0.9rem; opacity: 0.8;'>FCFS • SJF • Round Robin</p>
</div>
""", unsafe_allow_html=True)