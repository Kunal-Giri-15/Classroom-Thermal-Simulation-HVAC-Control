"""
Streamlit Dashboard for Classroom Thermal Simulation

Interactive web application for visualizing and exploring
classroom thermal dynamics and HVAC control strategies.
"""

import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from simulation import run_simulation
from scenario import get_scenario, list_scenarios


def main():
    """Main Streamlit application."""
    
    st.set_page_config(
        page_title="Classroom Thermal Simulation",
        page_icon="🌡️",
        layout="wide"
    )
    
    st.title("🌡️ Classroom Thermal Simulation & HVAC Control")
    st.markdown("**Interactive 24-hour thermal dynamics simulator with rule-based HVAC control**")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Trade-off mode toggle
        tradeoff_mode = st.checkbox(
            "⚖️ Enable Comfort vs Energy Trade-off Mode",
            value=False,
            help="Compare strict vs relaxed comfort bands to analyze energy savings"
        )
        
        st.markdown("---")
        
        # Scenario selection
        st.subheader("Scenario Selection")
        scenarios = list_scenarios()
        scenario_name = st.selectbox(
            "Choose a predefined scenario:",
            options=list(scenarios.keys()),
            format_func=lambda x: x.replace('_', ' ').title()
        )
        
        st.info(scenarios[scenario_name])
        
        # Advanced settings toggle
        use_custom = st.checkbox("🔧 Use Custom Parameters", value=False)
        
        if use_custom:
            st.subheader("Custom Parameters")
            
            # Initial conditions
            initial_temp = st.slider(
                "Initial Indoor Temp (°C)",
                min_value=18.0,
                max_value=32.0,
                value=24.0,
                step=0.5
            )
            
            # Building properties
            insulation = st.slider(
                "Insulation Factor",
                min_value=0.01,
                max_value=0.3,
                value=0.1,
                step=0.01,
                help="Lower = better insulation"
            )
            
            # HVAC properties
            cooling_rate = st.slider(
                "HVAC Cooling Rate (°C/step)",
                min_value=0.1,
                max_value=1.5,
                value=0.5,
                step=0.1
            )
            
            # Comfort band (only shown if trade-off mode is OFF)
            if not tradeoff_mode:
                st.write("**Comfort Temperature Range**")
                comfort_min = st.slider(
                    "Minimum (°C)",
                    min_value=18.0,
                    max_value=25.0,
                    value=22.0,
                    step=0.5
                )
                comfort_max = st.slider(
                    "Maximum (°C)",
                    min_value=23.0,
                    max_value=30.0,
                    value=26.0,
                    step=0.5
                )
            else:
                # In trade-off mode, comfort bands are fixed
                comfort_min = 22.0  # Will be overridden
                comfort_max = 27.0  # Will be overridden
                st.info("ℹ️ Comfort bands are fixed in trade-off mode")
            
            # Outdoor temperature
            st.write("**Outdoor Temperature Profile**")
            outdoor_base = st.slider(
                "Base Temperature (°C)",
                min_value=15.0,
                max_value=40.0,
                value=28.0,
                step=1.0
            )
            outdoor_amplitude = st.slider(
                "Daily Variation (°C)",
                min_value=2.0,
                max_value=15.0,
                value=6.0,
                step=1.0
            )
            
            # Occupancy
            st.write("**Occupancy Schedule**")
            start_hour = st.slider(
                "Start Hour",
                min_value=0,
                max_value=23,
                value=9
            )
            end_hour = st.slider(
                "End Hour",
                min_value=1,
                max_value=24,
                value=17
            )
            
            # Build custom config
            config = build_custom_config(
                initial_temp, insulation, cooling_rate,
                comfort_min, comfort_max,
                outdoor_base, outdoor_amplitude,
                start_hour, end_hour
            )
        else:
            # Use predefined scenario
            config = get_scenario(scenario_name)
        
        # Run simulation button
        st.markdown("---")
        run_button = st.button("▶️ Run Simulation", type="primary", use_container_width=True)
    
    # Main content area
    if run_button or 'results' not in st.session_state:
        if tradeoff_mode:
            # Run trade-off comparison
            with st.spinner("Running trade-off analysis..."):
                comparison_data = run_tradeoff_comparison(config)
                st.session_state.tradeoff_mode = True
                st.session_state.comparison_data = comparison_data
                st.session_state.config = config
        else:
            # Run single simulation
            with st.spinner("Running simulation..."):
                results = run_simulation(
                    outdoor_temperature=config['outdoor_temperature'],
                    initial_indoor_temperature=config['initial_indoor_temperature'],
                    insulation_factor=config['insulation_factor'],
                    hvac_cooling_rate=config['hvac_cooling_rate'],
                    comfort_band=config['comfort_band'],
                    occupancy_schedule=config['occupancy_schedule']
                )
                st.session_state.tradeoff_mode = False
                st.session_state.results = results
                st.session_state.config = config
    
    # Display results based on mode
    if 'results' in st.session_state or 'comparison_data' in st.session_state:
        if st.session_state.get('tradeoff_mode', False):
            display_tradeoff_results(
                st.session_state.comparison_data,
                st.session_state.config
            )
        else:
            display_results(st.session_state.results, st.session_state.config)


def build_custom_config(initial_temp, insulation, cooling_rate,
                       comfort_min, comfort_max,
                       outdoor_base, outdoor_amplitude,
                       start_hour, end_hour):
    """Build custom configuration from user inputs."""
    
    timesteps = 144
    hours = np.linspace(0, 24, timesteps)
    
    # Generate outdoor temperature
    outdoor_temp = outdoor_base + outdoor_amplitude * np.sin(
        2 * np.pi * (hours - 8) / 24
    )
    
    # Generate occupancy
    occupancy = np.zeros(timesteps, dtype=int)
    start_step = start_hour * 6
    end_step = end_hour * 6
    occupancy[start_step:end_step] = 1
    
    return {
        'name': 'Custom',
        'description': 'User-defined parameters',
        'outdoor_temperature': outdoor_temp,
        'initial_indoor_temperature': initial_temp,
        'insulation_factor': insulation,
        'hvac_cooling_rate': cooling_rate,
        'comfort_band': (comfort_min, comfort_max),
        'occupancy_schedule': occupancy
    }


def run_tradeoff_comparison(base_config):
    """
    Run trade-off comparison between strict and relaxed comfort modes.
    
    Parameters:
    -----------
    base_config : dict
        Base configuration (comfort band will be overridden)
    
    Returns:
    --------
    dict : Comparison data containing:
        - results_strict: Simulation results with strict comfort band
        - results_relaxed: Simulation results with relaxed comfort band
        - metrics_strict: Computed metrics for strict mode
        - metrics_relaxed: Computed metrics for relaxed mode
        - comparison_metrics: Derived comparison metrics
        - config_strict: Configuration used for strict mode
        - config_relaxed: Configuration used for relaxed mode
    """
    
    # Fixed comfort bands for trade-off analysis
    STRICT_COMFORT_BAND = (23.0, 25.0)
    RELAXED_COMFORT_BAND = (22.0, 27.0)
    
    # Create config for strict mode
    config_strict = base_config.copy()
    config_strict['comfort_band'] = STRICT_COMFORT_BAND
    
    # Create config for relaxed mode
    config_relaxed = base_config.copy()
    config_relaxed['comfort_band'] = RELAXED_COMFORT_BAND
    
    # Run simulation with STRICT comfort band
    results_strict = run_simulation(
        outdoor_temperature=config_strict['outdoor_temperature'],
        initial_indoor_temperature=config_strict['initial_indoor_temperature'],
        insulation_factor=config_strict['insulation_factor'],
        hvac_cooling_rate=config_strict['hvac_cooling_rate'],
        comfort_band=config_strict['comfort_band'],
        occupancy_schedule=config_strict['occupancy_schedule']
    )
    
    # Run simulation with RELAXED comfort band
    results_relaxed = run_simulation(
        outdoor_temperature=config_relaxed['outdoor_temperature'],
        initial_indoor_temperature=config_relaxed['initial_indoor_temperature'],
        insulation_factor=config_relaxed['insulation_factor'],
        hvac_cooling_rate=config_relaxed['hvac_cooling_rate'],
        comfort_band=config_relaxed['comfort_band'],
        occupancy_schedule=config_relaxed['occupancy_schedule']
    )
    
    # Compute metrics for STRICT mode
    metrics_strict = compute_metrics(
        results_strict,
        config_strict['occupancy_schedule']
    )
    
    # Compute metrics for RELAXED mode
    metrics_relaxed = compute_metrics(
        results_relaxed,
        config_relaxed['occupancy_schedule']
    )
    
    # Compute comparison metrics
    comparison_metrics = compute_comparison_metrics(
        metrics_strict,
        metrics_relaxed
    )
    
    return {
        'results_strict': results_strict,
        'results_relaxed': results_relaxed,
        'metrics_strict': metrics_strict,
        'metrics_relaxed': metrics_relaxed,
        'comparison_metrics': comparison_metrics,
        'config_strict': config_strict,
        'config_relaxed': config_relaxed
    }


def compute_metrics(results, occupancy_schedule):
    """
    Compute key metrics from simulation results.
    
    Parameters:
    -----------
    results : dict
        Simulation results from run_simulation()
    occupancy_schedule : np.ndarray
        Binary occupancy schedule
    
    Returns:
    --------
    dict : Computed metrics
    """
    
    # Total energy consumption
    total_energy = float(results['energy_consumption'].sum())
    
    # HVAC runtime (total timesteps when HVAC was ON)
    hvac_runtime = int(results['hvac_state'].sum())
    
    # Comfort violations (only during occupied periods)
    occupied_mask = occupancy_schedule == 1
    comfort_during_occupancy = results['comfort_status'][occupied_mask]
    comfort_violations = int((comfort_during_occupancy == 0).sum())
    
    # Average indoor temperature
    avg_indoor_temp = float(results['indoor_temperature'].mean())
    
    # Additional useful metrics
    min_indoor_temp = float(results['indoor_temperature'].min())
    max_indoor_temp = float(results['indoor_temperature'].max())
    
    # Total occupied timesteps (for percentage calculations)
    total_occupied_steps = int(occupied_mask.sum())
    
    # Comfort violation percentage during occupancy
    if total_occupied_steps > 0:
        comfort_violation_pct = (comfort_violations / total_occupied_steps) * 100
    else:
        comfort_violation_pct = 0.0
    
    return {
        'total_energy': total_energy,
        'hvac_runtime': hvac_runtime,
        'hvac_runtime_minutes': hvac_runtime * 10,
        'comfort_violations': comfort_violations,
        'comfort_violations_minutes': comfort_violations * 10,
        'comfort_violation_pct': comfort_violation_pct,
        'avg_indoor_temp': avg_indoor_temp,
        'min_indoor_temp': min_indoor_temp,
        'max_indoor_temp': max_indoor_temp,
        'total_occupied_steps': total_occupied_steps
    }


def compute_comparison_metrics(metrics_strict, metrics_relaxed):
    """
    Compute derived comparison metrics between strict and relaxed modes.
    
    Parameters:
    -----------
    metrics_strict : dict
        Metrics from strict comfort mode
    metrics_relaxed : dict
        Metrics from relaxed comfort mode
    
    Returns:
    --------
    dict : Comparison metrics
    """
    
    # Energy saved (absolute and percentage)
    energy_saved_absolute = metrics_strict['total_energy'] - metrics_relaxed['total_energy']
    if metrics_strict['total_energy'] > 0:
        energy_saved_pct = (energy_saved_absolute / metrics_strict['total_energy']) * 100
    else:
        energy_saved_pct = 0.0
    
    # HVAC runtime reduction
    runtime_saved = metrics_strict['hvac_runtime'] - metrics_relaxed['hvac_runtime']
    runtime_saved_minutes = runtime_saved * 10
    if metrics_strict['hvac_runtime'] > 0:
        runtime_saved_pct = (runtime_saved / metrics_strict['hvac_runtime']) * 100
    else:
        runtime_saved_pct = 0.0
    
    # Increase in comfort violations
    violations_increase = metrics_relaxed['comfort_violations'] - metrics_strict['comfort_violations']
    violations_increase_minutes = violations_increase * 10
    if metrics_strict['comfort_violations'] > 0:
        violations_increase_pct = (violations_increase / metrics_strict['comfort_violations']) * 100
    else:
        # Handle case where strict mode had zero violations
        if violations_increase > 0:
            violations_increase_pct = float('inf')  # Infinite increase
        else:
            violations_increase_pct = 0.0
    
    # Temperature range comparison
    temp_range_strict = metrics_strict['max_indoor_temp'] - metrics_strict['min_indoor_temp']
    temp_range_relaxed = metrics_relaxed['max_indoor_temp'] - metrics_relaxed['min_indoor_temp']
    temp_range_diff = temp_range_relaxed - temp_range_strict
    
    return {
        'energy_saved_absolute': energy_saved_absolute,
        'energy_saved_pct': energy_saved_pct,
        'runtime_saved': runtime_saved,
        'runtime_saved_minutes': runtime_saved_minutes,
        'runtime_saved_pct': runtime_saved_pct,
        'violations_increase': violations_increase,
        'violations_increase_minutes': violations_increase_minutes,
        'violations_increase_pct': violations_increase_pct,
        'temp_range_strict': temp_range_strict,
        'temp_range_relaxed': temp_range_relaxed,
        'temp_range_diff': temp_range_diff
    }


def generate_heatmap_data(indoor_temp, outdoor_temp, hvac_state, comfort_band, grid_rows=6, grid_cols=8):
    """
    Generate illustrative heatmap data for classroom visualization.
    
    IMPORTANT: This is a DERIVED VISUALIZATION ONLY.
    Not a physical airflow or CFD simulation.
    Values do NOT feed back into simulation logic.
    
    Parameters:
    -----------
    indoor_temp : float
        Simulated indoor temperature at current timestep
    outdoor_temp : float
        Outdoor temperature at current timestep
    hvac_state : int
        HVAC state (1=ON, 0=OFF)
    comfort_band : tuple
        (T_min, T_max) comfort range
    grid_rows : int
        Number of grid rows
    grid_cols : int
        Number of grid columns
    
    Returns:
    --------
    np.ndarray : 2D array of derived temperature values for visualization
    """
    
    # Initialize grid with base indoor temperature
    heatmap = np.full((grid_rows, grid_cols), indoor_temp, dtype=float)
    
    # Apply edge bias (walls influenced slightly by outdoor temperature)
    # This is a VISUALIZATION-ONLY effect
    edge_bias_strength = 0.15  # Small bias factor
    
    for i in range(grid_rows):
        for j in range(grid_cols):
            # Calculate distance to nearest edge (normalized 0-1)
            dist_to_edge = min(
                i / grid_rows,
                (grid_rows - 1 - i) / grid_rows,
                j / grid_cols,
                (grid_cols - 1 - j) / grid_cols
            )
            
            # Edge cells get more outdoor influence
            edge_factor = (1 - dist_to_edge) * edge_bias_strength
            heatmap[i, j] += edge_factor * (outdoor_temp - indoor_temp)
    
    # Apply HVAC bias (uniform cooling when ON)
    # This is a VISUALIZATION-ONLY effect
    if hvac_state == 1:
        hvac_cooling_bias = -0.3  # Small uniform cooling offset
        heatmap += hvac_cooling_bias
    
    return heatmap


def get_comfort_colors(heatmap, comfort_band):
    """
    Generate color array based on comfort zones.
    
    Parameters:
    -----------
    heatmap : np.ndarray
        2D temperature array
    comfort_band : tuple
        (T_min, T_max)
    
    Returns:
    --------
    np.ndarray : 2D array of zone values (0=green, 1=yellow, 2=red)
    """
    
    T_min, T_max = comfort_band
    margin = 0.5  # Degree margin for yellow zone
    
    # Initialize zone array
    zones = np.zeros_like(heatmap, dtype=int)
    
    # Classify each cell into zones
    # Zone 0 (GREEN): comfortably inside
    green_mask = (heatmap >= T_min + margin) & (heatmap <= T_max - margin)
    zones[green_mask] = 0
    
    # Zone 1 (YELLOW): near limits
    yellow_lower = (heatmap >= T_min) & (heatmap < T_min + margin)
    yellow_upper = (heatmap > T_max - margin) & (heatmap <= T_max)
    zones[yellow_lower | yellow_upper] = 1
    
    # Zone 2 (RED): outside comfort band
    red_mask = (heatmap < T_min) | (heatmap > T_max)
    zones[red_mask] = 2
    
    return zones

def display_heatmap_view(results, config):
    """
    Display classroom comfort heatmap view (illustrative visualization).
    
    Parameters:
    -----------
    results : dict
        Simulation results
    config : dict
        Configuration parameters
    """
    
    # Safety label (MANDATORY)
    st.markdown("### 🗺️ Classroom Comfort Heatmap (Illustrative)")
    st.markdown("_Derived visualization based on simulated indoor temperature. Not a physical airflow or CFD model._")
    st.markdown("---")
    
    # Time slider
    timesteps = len(results['indoor_temperature'])
    selected_timestep = st.slider(
        "Select Time",
        min_value=0,
        max_value=timesteps - 1,
        value=54,  # Default to 9 AM
        format="%d"
    )
    
    # Convert timestep to time
    hours = selected_timestep / 6
    time_str = f"{int(hours):02d}:{int((hours % 1) * 60):02d}"
    
    # Extract data for selected timestep
    indoor_temp = results['indoor_temperature'][selected_timestep]
    outdoor_temp = config['outdoor_temperature'][selected_timestep]
    hvac_state = results['hvac_state'][selected_timestep]
    comfort_band = config['comfort_band']
    T_min, T_max = comfort_band
    is_comfortable = (T_min <= indoor_temp <= T_max)

    
    # Layout: heatmap on left, context info on right
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Generate heatmap data
        heatmap_data = generate_heatmap_data(
            indoor_temp, outdoor_temp, hvac_state, comfort_band
        )
        
        # Get comfort-based colors
        comfort_deviation = get_comfort_colors(heatmap_data, comfort_band)
        
        # Create heatmap figure
        fig = go.Figure(data=go.Heatmap(
            z=comfort_deviation,  # This now contains zone values 0, 1, 2
            colorscale=[
                [0.0, '#4CAF50'],   # Green - comfortable
                [0.5, '#4CAF50'],   # Green zone end
                [0.5, '#FFC107'],   # Yellow - near limits
                [0.75, '#FFC107'],  # Yellow zone end
                [0.75, '#F44336'],  # Red - outside comfort
                [1.0, '#F44336']    # Red zone end
            ],
            colorbar=dict(
                title="Comfort<br>Status",
                ticktext=["Comfortable", "Near Limit", "Outside"],
                tickvals=[0, 1, 2],
                len=0.7
            ),
            zmin=0,
            zmax=2,
            hovertemplate='Row: %{y}<br>Col: %{x}<br>Status: %{z}<extra></extra>',
            showscale=True
        ))
        
        fig.update_layout(
            title=f"Classroom Layout at {time_str}",
            xaxis_title="",
            yaxis_title="",
            xaxis=dict(showticklabels=False),
            yaxis=dict(showticklabels=False, scaleanchor="x"),
            height=400,
            margin=dict(l=20, r=20, t=60, b=20)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 📋 Context Info")
        st.markdown(f"**Time:** {time_str}")
        st.markdown(f"**Timestep:** {selected_timestep}/143")
        st.markdown("---")
        st.markdown(f"**Indoor Temp:** {indoor_temp:.1f}°C")
        st.markdown(f"**Outdoor Temp:** {outdoor_temp:.1f}°C")
        st.markdown("---")
        
        st.markdown(f"**Comfort Band:** {T_min}°C - {T_max}°C")

        if is_comfortable:
            st.success("✓ Within Comfort")
        else:
            st.error("✗ Outside Comfort")


        
        st.markdown("---")
        
        if hvac_state == 1:
            st.markdown("**HVAC:** 🟢 ON")
        else:
            st.markdown("**HVAC:** ⚪ OFF")


def display_heatmap_view_tradeoff(comparison_data):
    """
    Display classroom comfort heatmap view for trade-off mode.
    
    Parameters:
    -----------
    comparison_data : dict
        Trade-off comparison data
    """
    
    # Safety label (MANDATORY)
    st.markdown("### 🗺️ Classroom Comfort Heatmap (Illustrative)")
    st.markdown("_Derived visualization based on simulated indoor temperature. Not a physical airflow or CFD model._")
    st.markdown("---")
    
    # Mode selector
    mode = st.radio(
        "Select Comfort Mode:",
        options=["Strict Comfort (23-25°C)", "Relaxed Comfort (22-27°C)"],
        horizontal=True
    )
    
    # Select data based on mode
    if "Strict" in mode:
        results = comparison_data['results_strict']
        config = comparison_data['config_strict']
        mode_label = "Strict"
    else:
        results = comparison_data['results_relaxed']
        config = comparison_data['config_relaxed']
        mode_label = "Relaxed"
    
    st.markdown(f"**Showing: {mode_label} Comfort Mode**")
    st.markdown("---")
    
    # Time slider
    timesteps = len(results['indoor_temperature'])
    selected_timestep = st.slider(
        "Select Time",
        min_value=0,
        max_value=timesteps - 1,
        value=54,  # Default to 9 AM
        format="%d"
    )
    
    # Convert timestep to time
    hours = selected_timestep / 6
    time_str = f"{int(hours):02d}:{int((hours % 1) * 60):02d}"
    
    # Extract data for selected timestep
    indoor_temp = results['indoor_temperature'][selected_timestep]
    outdoor_temp = config['outdoor_temperature'][selected_timestep]
    hvac_state = results['hvac_state'][selected_timestep]
    comfort_band = config['comfort_band']
    T_min, T_max = comfort_band
    is_comfortable = (T_min <= indoor_temp <= T_max)

    
    # Layout: heatmap on left, context info on right
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Generate heatmap data
        heatmap_data = generate_heatmap_data(
            indoor_temp, outdoor_temp, hvac_state, comfort_band
        )
        
        # Get comfort-based colors
        comfort_deviation = get_comfort_colors(heatmap_data, comfort_band)
        
        # Create heatmap figure
        fig = go.Figure(data=go.Heatmap(
            z=comfort_deviation,  # This now contains zone values 0, 1, 2
            colorscale=[
                [0.0, '#4CAF50'],   # Green - comfortable
                [0.5, '#4CAF50'],   # Green zone end
                [0.5, '#FFC107'],   # Yellow - near limits
                [0.75, '#FFC107'],  # Yellow zone end
                [0.75, '#F44336'],  # Red - outside comfort
                [1.0, '#F44336']    # Red zone end
            ],
            colorbar=dict(
                title="Comfort<br>Status",
                ticktext=["Comfortable", "Near Limit", "Outside"],
                tickvals=[0, 1, 2],
                len=0.7
            ),
            zmin=0,
            zmax=2,
            hovertemplate='Row: %{y}<br>Col: %{x}<br>Status: %{z}<extra></extra>',
            showscale=True
        ))
        
        fig.update_layout(
            title=f"{mode_label} Mode - Classroom Layout at {time_str}",
            xaxis_title="",
            yaxis_title="",
            xaxis=dict(showticklabels=False),
            yaxis=dict(showticklabels=False, scaleanchor="x"),
            height=400,
            margin=dict(l=20, r=20, t=60, b=20)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 📋 Context Info")
        st.markdown(f"**Mode:** {mode_label}")
        st.markdown(f"**Time:** {time_str}")
        st.markdown(f"**Timestep:** {selected_timestep}/143")
        st.markdown("---")
        st.markdown(f"**Indoor Temp:** {indoor_temp:.1f}°C")
        st.markdown(f"**Outdoor Temp:** {outdoor_temp:.1f}°C")
        st.markdown("---")
        
        st.markdown(f"**Comfort Band:** {T_min}°C - {T_max}°C")

        if is_comfortable:
            st.success("✓ Within Comfort")
        else:
            st.error("✗ Outside Comfort")

        
        st.markdown("---")
        
        if hvac_state == 1:
            st.markdown("**HVAC:** 🟢 ON")
        else:
            st.markdown("**HVAC:** ⚪ OFF")


def display_tradeoff_results(comparison_data, base_config):
    """
    Display trade-off comparison results with enhanced UI and visualizations.
    
    Parameters:
    -----------
    comparison_data : dict
        Comparison data from run_tradeoff_comparison()
    base_config : dict
        Base configuration used
    """
    
    # Title Section
    st.header("⚖️ Comfort vs Energy Trade-off Analysis")
    st.markdown("**Comparison of strict vs relaxed comfort policies under identical conditions.**")
    st.markdown("---")
    
    # Extract data
    metrics_strict = comparison_data['metrics_strict']
    metrics_relaxed = comparison_data['metrics_relaxed']
    comp_metrics = comparison_data['comparison_metrics']
    results_strict = comparison_data['results_strict']
    results_relaxed = comparison_data['results_relaxed']
    config_strict = comparison_data['config_strict']
    config_relaxed = comparison_data['config_relaxed']
    
    # Check if trade-off exists (all metrics near zero)
    has_tradeoff = (
        abs(comp_metrics['energy_saved_pct']) > 0.1 or
        abs(comp_metrics['runtime_saved_pct']) > 0.1 or
        comp_metrics['violations_increase'] > 0
    )
    
    # KPI Comparison Cards
    st.subheader("📊 Comparison Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Energy Saved",
            f"{comp_metrics['energy_saved_pct']:.1f}%",
            f"{comp_metrics['energy_saved_absolute']:.0f} units",
            delta_color="normal"
        )
    
    with col2:
        st.metric(
            "Runtime Reduction",
            f"{comp_metrics['runtime_saved_pct']:.1f}%",
            f"{comp_metrics['runtime_saved']} steps",
            delta_color="normal"
        )
    
    with col3:
        violations_increase = comp_metrics['violations_increase']
        if comp_metrics['violations_increase_pct'] == float('inf'):
            violation_display = "∞%"
        else:
            violation_display = f"{comp_metrics['violations_increase_pct']:.1f}%"
        
        st.metric(
            "Comfort Violations ↑",
            violation_display,
            f"+{violations_increase} steps",
            delta_color="inverse"
        )
    
    with col4:
        avg_temp_diff = metrics_relaxed['avg_indoor_temp'] - metrics_strict['avg_indoor_temp']
        st.metric(
            "Avg Temp Difference",
            f"{avg_temp_diff:+.2f}°C",
            help="Relaxed - Strict"
        )
    
    st.markdown("---")
    
    # Insight Message Box
    if not has_tradeoff:
        st.info("""
        **No Trade-off Detected:** In this scenario, HVAC operates continuously due to high heat transfer. 
        Comfort policy changes do not significantly affect energy consumption because the system runs at maximum capacity regardless of the comfort band.
        """)
    else:
        if comp_metrics['energy_saved_pct'] > 0:
            st.success(f"""
            **Trade-off Identified:** Relaxing the comfort band saved **{comp_metrics['energy_saved_pct']:.1f}% energy** 
            ({comp_metrics['energy_saved_absolute']:.0f} units) with a **{comp_metrics['violations_increase_pct']:.1f}% increase** 
            in comfort violations (+{comp_metrics['violations_increase']} timesteps).
            """)
        else:
            st.warning("""
            **Minimal Trade-off:** Energy savings are negligible in this scenario. 
            The HVAC system operates near capacity due to environmental conditions.
            """)
    
    st.markdown("---")
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["📈 Temperature Comparison", "📋 Detailed Metrics", "🗺️ Heatmap View"])
    
    with tab1:
        # Overlay Temperature Plot
        st.subheader("🌡️ Temperature Profile Comparison")
        
        timesteps = len(results_strict['indoor_temperature'])
        time_hours = np.linspace(0, 24, timesteps)
        
        fig = go.Figure()
        
        # Strict comfort temperature
        fig.add_trace(go.Scatter(
            x=time_hours,
            y=results_strict['indoor_temperature'],
            name='Strict Comfort (23-25°C)',
            line=dict(color='#dc3545', width=2.5),
            hovertemplate='Strict: %{y:.1f}°C at %{x:.1f}h<extra></extra>'
        ))
        
        # Relaxed comfort temperature
        fig.add_trace(go.Scatter(
            x=time_hours,
            y=results_relaxed['indoor_temperature'],
            name='Relaxed Comfort (22-27°C)',
            line=dict(color='#28a745', width=2.5, dash='dash'),
            hovertemplate='Relaxed: %{y:.1f}°C at %{x:.1f}h<extra></extra>'
        ))
        
        # Strict comfort band (23-25°C)
        fig.add_hrect(
            y0=23.0, y1=25.0,
            fillcolor='rgba(220, 53, 69, 0.1)',
            line=dict(color='rgba(220, 53, 69, 0.3)', width=1, dash='dot'),
            layer='below'
        )
        
        # Relaxed comfort band (22-27°C)
        fig.add_hrect(
            y0=22.0, y1=27.0,
            fillcolor='rgba(40, 167, 69, 0.05)',
            line=dict(color='rgba(40, 167, 69, 0.3)', width=1, dash='dot'),
            layer='below'
        )
        
        # Add annotations for comfort bands
        fig.add_annotation(
            x=23, y=25.2,
            text="Strict Band (23-25°C)",
            showarrow=False,
            font=dict(size=10, color='#dc3545'),
            bgcolor='rgba(255, 255, 255, 0.8)'
        )
        
        fig.add_annotation(
            x=23, y=27.2,
            text="Relaxed Band (22-27°C)",
            showarrow=False,
            font=dict(size=10, color='#28a745'),
            bgcolor='rgba(255, 255, 255, 0.8)'
        )
        
        fig.update_layout(
            xaxis_title="Time (hours)",
            yaxis_title="Indoor Temperature (°C)",
            template='plotly_white',
            hovermode='x unified',
            height=500,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Detailed Metrics Comparison
        st.subheader("📈 Detailed Metrics Comparison")
        st.caption("_Comfort violations are counted only during occupied timesteps._")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Strict Comfort Mode (23-25°C)**")
            st.write(f"- Total Energy: {metrics_strict['total_energy']:.0f} units")
            st.write(f"- HVAC Runtime: {metrics_strict['hvac_runtime']} steps ({metrics_strict['hvac_runtime_minutes']} min)")
            st.write(f"- Comfort Violations: {metrics_strict['comfort_violations']} steps ({metrics_strict['comfort_violations_minutes']} min)")
            st.write(f"- Violation Rate: {metrics_strict['comfort_violation_pct']:.1f}%")
            st.write(f"- Avg Indoor Temp: {metrics_strict['avg_indoor_temp']:.2f}°C")
            st.write(f"- Temp Range: {metrics_strict['min_indoor_temp']:.1f}°C - {metrics_strict['max_indoor_temp']:.1f}°C")
        
        with col2:
            st.markdown("**Relaxed Comfort Mode (22-27°C)**")
            st.write(f"- Total Energy: {metrics_relaxed['total_energy']:.0f} units")
            st.write(f"- HVAC Runtime: {metrics_relaxed['hvac_runtime']} steps ({metrics_relaxed['hvac_runtime_minutes']} min)")
            st.write(f"- Comfort Violations: {metrics_relaxed['comfort_violations']} steps ({metrics_relaxed['comfort_violations_minutes']} min)")
            st.write(f"- Violation Rate: {metrics_relaxed['comfort_violation_pct']:.1f}%")
            st.write(f"- Avg Indoor Temp: {metrics_relaxed['avg_indoor_temp']:.2f}°C")
            st.write(f"- Temp Range: {metrics_relaxed['min_indoor_temp']:.1f}°C - {metrics_relaxed['max_indoor_temp']:.1f}°C")
    
    with tab3:
        # Heatmap View for trade-off mode
        display_heatmap_view_tradeoff(comparison_data)


def display_results(results, config):
    """Display simulation results with metrics and charts."""
    
    # Key metrics at the top
    st.header("📊 Simulation Results")
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_energy = results['energy_consumption'].sum()
    hvac_on_time = results['hvac_state'].sum()
    comfort_violations = (results['comfort_status'] == 0).sum()
    avg_indoor_temp = results['indoor_temperature'].mean()
    
    with col1:
        st.metric(
            "Total Energy",
            f"{total_energy:.0f} units",
            help="Total energy consumed by HVAC"
        )
    
    with col2:
        st.metric(
            "HVAC Runtime",
            f"{hvac_on_time} steps",
            f"{hvac_on_time * 10} minutes"
        )
    
    with col3:
        st.metric(
            "Comfort Violations",
            f"{comfort_violations} steps",
            delta=f"{comfort_violations * 10} min" if comfort_violations > 0 else "None",
            delta_color="inverse"
        )
    
    with col4:
        st.metric(
            "Avg Indoor Temp",
            f"{avg_indoor_temp:.1f}°C"
        )
    
    st.markdown("---")
    
    # Additional tabs with heatmap
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Main Charts", "📊 Detailed Analysis", "📋 Data Table", "🗺️ Heatmap View"])
    
    with tab1:
        create_main_chart(results, config)
    
    with tab2:
        create_detailed_charts(results, config)
    
    with tab3:
        display_data_table(results, config)
    
    with tab4:
        display_heatmap_view(results, config)


def create_main_chart(results, config):
    """Create main interactive chart with all key variables."""
    
    timesteps = len(results['indoor_temperature'])
    time_hours = np.linspace(0, 24, timesteps)
    
    # Create subplots
    fig = make_subplots(
        rows=4, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=(
            'Temperature Profile',
            'HVAC Status',
            'Energy Consumption',
            'Comfort & Occupancy Status'
        ),
        row_heights=[0.35, 0.2, 0.2, 0.25]
    )
    
    # Row 1: Temperature
    fig.add_trace(
        go.Scatter(
            x=time_hours,
            y=results['indoor_temperature'],
            name='Indoor Temp',
            line=dict(color='#FF6B6B', width=2),
            hovertemplate='%{x:.1f}h: %{y:.1f}°C<extra></extra>'
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=time_hours,
            y=config['outdoor_temperature'],
            name='Outdoor Temp',
            line=dict(color='#4ECDC4', width=2, dash='dot'),
            hovertemplate='%{x:.1f}h: %{y:.1f}°C<extra></extra>'
        ),
        row=1, col=1
    )
    
    # Comfort band
    T_min, T_max = config['comfort_band']
    fig.add_hrect(
        y0=T_min, y1=T_max,
        fillcolor='green', opacity=0.1,
        line_width=0,
        row=1, col=1
    )
    
    fig.add_hline(
        y=T_min, line_dash="dash", line_color="green",
        opacity=0.5, row=1, col=1
    )
    fig.add_hline(
        y=T_max, line_dash="dash", line_color="green",
        opacity=0.5, row=1, col=1
    )
    
    # Row 2: HVAC Status
    fig.add_trace(
        go.Scatter(
            x=time_hours,
            y=results['hvac_state'],
            name='HVAC State',
            fill='tozeroy',
            line=dict(color='#95E1D3', width=0),
            fillcolor='rgba(149, 225, 211, 0.5)',
            hovertemplate='%{x:.1f}h: %{y}<extra></extra>'
        ),
        row=2, col=1
    )
    
    # Row 3: Energy
    fig.add_trace(
        go.Bar(
            x=time_hours,
            y=results['energy_consumption'],
            name='Energy',
            marker_color='#FFD93D',
            hovertemplate='%{x:.1f}h: %{y} units<extra></extra>'
        ),
        row=3, col=1
    )
    
    # Row 4: Comfort & Occupancy
    fig.add_trace(
        go.Scatter(
            x=time_hours,
            y=config['occupancy_schedule'],
            name='Occupancy',
            fill='tozeroy',
            line=dict(color='#A8DADC', width=0),
            fillcolor='rgba(168, 218, 220, 0.4)',
            hovertemplate='%{x:.1f}h: %{y}<extra></extra>'
        ),
        row=4, col=1
    )
    
    fig.add_trace(
        go.Scatter(
            x=time_hours,
            y=results['comfort_status'],
            name='Comfort',
            line=dict(color='#06D6A0', width=2),
            hovertemplate='%{x:.1f}h: %{y}<extra></extra>'
        ),
        row=4, col=1
    )
    
    # Update layout
    fig.update_xaxes(title_text="Time (hours)", row=4, col=1)
    fig.update_yaxes(title_text="Temperature (°C)", row=1, col=1)
    fig.update_yaxes(title_text="ON/OFF", row=2, col=1, range=[-0.1, 1.1])
    fig.update_yaxes(title_text="Units", row=3, col=1)
    fig.update_yaxes(title_text="Status", row=4, col=1, range=[-0.1, 1.1])
    
    fig.update_layout(
        height=900,
        showlegend=True,
        hovermode='x unified',
        template='plotly_white'
    )
    
    st.plotly_chart(fig, use_container_width=True)


def create_detailed_charts(results, config):
    """Create additional detailed analysis charts."""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Energy Distribution")
        
        # Cumulative energy
        cumulative_energy = np.cumsum(results['energy_consumption'])
        time_hours = np.linspace(0, 24, len(cumulative_energy))
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=time_hours,
            y=cumulative_energy,
            fill='tozeroy',
            name='Cumulative Energy',
            line=dict(color='#FFD93D', width=2),
            fillcolor='rgba(255, 217, 61, 0.3)'
        ))
        
        fig.update_layout(
            xaxis_title="Time (hours)",
            yaxis_title="Cumulative Energy (units)",
            template='plotly_white',
            height=350
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Temperature Statistics")
        
        indoor_temps = results['indoor_temperature']
        
        fig = go.Figure()
        fig.add_trace(go.Box(
            y=indoor_temps,
            name='Indoor Temperature',
            marker_color='#FF6B6B',
            boxmean='sd'
        ))
        
        # Add comfort band lines
        T_min, T_max = config['comfort_band']
        fig.add_hline(y=T_min, line_dash="dash", line_color="green", annotation_text="T_min")
        fig.add_hline(y=T_max, line_dash="dash", line_color="green", annotation_text="T_max")
        
        fig.update_layout(
            yaxis_title="Temperature (°C)",
            template='plotly_white',
            showlegend=False,
            height=350
        )
        
        st.plotly_chart(fig, use_container_width=True)


def display_data_table(results, config):
    """Display results as a data table."""
    
    timesteps = len(results['indoor_temperature'])
    time_hours = np.linspace(0, 24, timesteps)
    
    # Create DataFrame
    df = pd.DataFrame({
        'Timestep': np.arange(timesteps),
        'Time (h)': time_hours,
        'Indoor Temp (°C)': results['indoor_temperature'],
        'Outdoor Temp (°C)': config['outdoor_temperature'],
        'HVAC State': results['hvac_state'],
        'Energy (units)': results['energy_consumption'],
        'Occupancy': config['occupancy_schedule'],
        'Comfort': results['comfort_status']
    })
    
    # Format display
    st.dataframe(
        df.style.format({
            'Time (h)': '{:.2f}',
            'Indoor Temp (°C)': '{:.2f}',
            'Outdoor Temp (°C)': '{:.2f}',
            'Energy (units)': '{:.0f}'
        }),
        use_container_width=True,
        height=400
    )
    
    # Download button
    csv = df.to_csv(index=False)
    st.download_button(
        label="📥 Download Data as CSV",
        data=csv,
        file_name="thermal_simulation_results.csv",
        mime="text/csv"
    )


if __name__ == "__main__":
    main()