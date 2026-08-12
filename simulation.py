"""
Classroom Thermal Simulation & Energy-Efficient HVAC Control

A discrete-time thermal simulator for a classroom with rule-based HVAC control.
Simulates 24 hours with 10-minute timesteps (144 total steps).
"""

import numpy as np


def run_simulation(
    outdoor_temperature,
    initial_indoor_temperature,
    insulation_factor,
    hvac_cooling_rate,
    comfort_band,
    occupancy_schedule
):
    """
    Run a 24-hour classroom thermal simulation.
    
    Parameters:
    -----------
    outdoor_temperature : np.ndarray
        Outdoor temperature at each timestep (length 144, °C)
    initial_indoor_temperature : float
        Starting indoor temperature (°C)
    insulation_factor : float
        How quickly outdoor temp influences indoor temp (0-1)
        Lower = better insulation
    hvac_cooling_rate : float
        Temperature decrease per timestep when HVAC is ON (°C)
    comfort_band : tuple
        (T_min, T_max) comfort temperature range (°C)
    occupancy_schedule : np.ndarray
        Binary occupancy status at each timestep (length 144)
        1 = occupied, 0 = not occupied
    
    Returns:
    --------
    dict : Simulation results with keys:
        - 'indoor_temperature': Indoor temp at each timestep (°C)
        - 'hvac_state': HVAC status (1=ON, 0=OFF)
        - 'energy_consumption': Energy used per timestep (abstract units)
        - 'comfort_status': Comfort status (1=comfortable, 0=discomfort)
    """
    
    # Validate inputs
    timesteps = 144
    assert len(outdoor_temperature) == timesteps, "Outdoor temp must have 144 values"
    assert len(occupancy_schedule) == timesteps, "Occupancy must have 144 values"
    
    # Extract comfort bounds
    T_min, T_max = comfort_band
    
    # Initialize output arrays
    indoor_temperature = np.zeros(timesteps)
    hvac_state = np.zeros(timesteps, dtype=int)
    energy_consumption = np.zeros(timesteps)
    comfort_status = np.zeros(timesteps, dtype=int)
    
    # Set initial indoor temperature
    indoor_temperature[0] = initial_indoor_temperature
    
    # Main simulation loop
    for t in range(timesteps):
        current_indoor = indoor_temperature[t]
        current_outdoor = outdoor_temperature[t]
        is_occupied = occupancy_schedule[t]
        
        # HVAC Control Logic (Rule-based)
        # Turn ON if occupied AND too hot
        if is_occupied == 1 and current_indoor > T_max:
            hvac_state[t] = 1
        else:
            hvac_state[t] = 0
        
        # Energy consumption (1 unit per timestep when HVAC is ON)
        energy_consumption[t] = hvac_state[t]
        
        # Comfort status (comfortable if within band during occupancy)
        if is_occupied == 1:
            if T_min <= current_indoor <= T_max:
                comfort_status[t] = 1
            else:
                comfort_status[t] = 0
        else:
            # Not occupied = not applicable (mark as comfortable)
            comfort_status[t] = 1
        
        # Indoor temperature update for next timestep
        if t < timesteps - 1:
            # Heat gain from outdoor temperature (scaled by insulation)
            temp_diff = current_outdoor - current_indoor
            heat_gain = insulation_factor * temp_diff
            
            # Cooling effect from HVAC
            if hvac_state[t] == 1:
                cooling_effect = -hvac_cooling_rate
            else:
                cooling_effect = 0
            
            # Update indoor temperature
            indoor_temperature[t + 1] = current_indoor + heat_gain + cooling_effect
    
    # Return all results
    return {
        'indoor_temperature': indoor_temperature,
        'hvac_state': hvac_state,
        'energy_consumption': energy_consumption,
        'comfort_status': comfort_status
    }


def create_default_outdoor_temperature():
    """
    Generate a synthetic outdoor temperature profile for 24 hours.
    Smooth sinusoidal pattern with daily variation.
    
    Returns:
    --------
    np.ndarray : Outdoor temperature for 144 timesteps (°C)
    """
    timesteps = 144
    hours = np.linspace(0, 24, timesteps)
    
    # Sinusoidal pattern: cooler at night, warmer during day
    # Peak around 14:00, minimum around 02:00
    base_temp = 28  # Average temperature
    amplitude = 6   # Temperature swing
    phase_shift = -8  # Peak at 14:00
    
    outdoor_temp = base_temp + amplitude * np.sin(2 * np.pi * (hours + phase_shift) / 24)
    
    return outdoor_temp


def create_default_occupancy_schedule():
    """
    Generate default occupancy schedule.
    Occupied from 09:00 to 17:00 (8 hours).
    
    Returns:
    --------
    np.ndarray : Binary occupancy for 144 timesteps
    """
    timesteps = 144
    occupancy = np.zeros(timesteps, dtype=int)
    
    # 09:00 = timestep 54 (9 * 6)
    # 17:00 = timestep 102 (17 * 6)
    start_step = 9 * 6
    end_step = 17 * 6
    
    occupancy[start_step:end_step] = 1
    
    return occupancy


# Example usage
if __name__ == "__main__":
    # Generate synthetic inputs
    outdoor_temp = create_default_outdoor_temperature()
    occupancy = create_default_occupancy_schedule()
    
    # Run simulation with default parameters
    results = run_simulation(
        outdoor_temperature=outdoor_temp,
        initial_indoor_temperature=24.0,
        insulation_factor=0.1,
        hvac_cooling_rate=0.5,
        comfort_band=(22.0, 26.0),
        occupancy_schedule=occupancy
    )
    
    # Print summary statistics
    print("=== Simulation Complete ===")
    print(f"Total timesteps: {len(results['indoor_temperature'])}")
    print(f"Initial indoor temp: {results['indoor_temperature'][0]:.2f}°C")
    print(f"Final indoor temp: {results['indoor_temperature'][-1]:.2f}°C")
    print(f"Total energy consumed: {results['energy_consumption'].sum():.0f} units")
    print(f"HVAC ON time: {results['hvac_state'].sum()} timesteps")
    print(f"Comfort violations: {(results['comfort_status'] == 0).sum()} timesteps")
    print(f"Min indoor temp: {results['indoor_temperature'].min():.2f}°C")
    print(f"Max indoor temp: {results['indoor_temperature'].max():.2f}°C")