"""
Scenario Configuration for Classroom Thermal Simulation

Defines multiple pre-configured scenarios with different parameters
for testing and demonstrating the thermal simulation.
"""

import numpy as np


def get_scenario(scenario_name):
    """
    Get a predefined scenario configuration.
    
    Parameters:
    -----------
    scenario_name : str
        Name of the scenario to retrieve
        Options: 'baseline', 'hot_day', 'well_insulated', 
                 'poor_insulation', 'extended_hours', 'strict_comfort'
    
    Returns:
    --------
    dict : Scenario configuration with all simulation parameters
    """
    
    scenarios = {
        'baseline': create_baseline_scenario(),
        'hot_day': create_hot_day_scenario(),
        'well_insulated': create_well_insulated_scenario(),
        'poor_insulation': create_poor_insulation_scenario(),
        'extended_hours': create_extended_hours_scenario(),
        'strict_comfort': create_strict_comfort_scenario()
    }
    
    if scenario_name not in scenarios:
        available = ', '.join(scenarios.keys())
        raise ValueError(f"Unknown scenario: {scenario_name}. Available: {available}")
    
    return scenarios[scenario_name]


def create_baseline_scenario():
    """
    Baseline scenario: Normal conditions with moderate settings.
    """
    return {
        'name': 'Baseline',
        'description': 'Standard classroom conditions with moderate outdoor temperature',
        'outdoor_temperature': generate_outdoor_temp(base=28, amplitude=6),
        'initial_indoor_temperature': 24.0,
        'insulation_factor': 0.1,
        'hvac_cooling_rate': 0.5,
        'comfort_band': (22.0, 26.0),
        'occupancy_schedule': generate_occupancy(start_hour=9, end_hour=17)
    }


def create_hot_day_scenario():
    """
    Hot day scenario: Higher outdoor temperatures to stress the HVAC system.
    """
    return {
        'name': 'Hot Day',
        'description': 'Very hot outdoor conditions requiring more cooling',
        'outdoor_temperature': generate_outdoor_temp(base=35, amplitude=8),
        'initial_indoor_temperature': 28.0,
        'insulation_factor': 0.1,
        'hvac_cooling_rate': 0.5,
        'comfort_band': (22.0, 26.0),
        'occupancy_schedule': generate_occupancy(start_hour=9, end_hour=17)
    }


def create_well_insulated_scenario():
    """
    Well-insulated building: Better insulation reduces outdoor influence.
    """
    return {
        'name': 'Well Insulated',
        'description': 'Excellent building insulation minimizes heat transfer',
        'outdoor_temperature': generate_outdoor_temp(base=28, amplitude=6),
        'initial_indoor_temperature': 24.0,
        'insulation_factor': 0.05,  # Better insulation = lower factor
        'hvac_cooling_rate': 0.5,
        'comfort_band': (22.0, 26.0),
        'occupancy_schedule': generate_occupancy(start_hour=9, end_hour=17)
    }


def create_poor_insulation_scenario():
    """
    Poorly insulated building: Higher outdoor temperature influence.
    """
    return {
        'name': 'Poor Insulation',
        'description': 'Poor building insulation allows rapid heat transfer',
        'outdoor_temperature': generate_outdoor_temp(base=28, amplitude=6),
        'initial_indoor_temperature': 24.0,
        'insulation_factor': 0.2,  # Poor insulation = higher factor
        'hvac_cooling_rate': 0.5,
        'comfort_band': (22.0, 26.0),
        'occupancy_schedule': generate_occupancy(start_hour=9, end_hour=17)
    }


def create_extended_hours_scenario():
    """
    Extended occupancy: Longer classroom usage from 8 AM to 8 PM.
    """
    return {
        'name': 'Extended Hours',
        'description': 'Extended occupancy schedule (08:00 - 20:00)',
        'outdoor_temperature': generate_outdoor_temp(base=28, amplitude=6),
        'initial_indoor_temperature': 24.0,
        'insulation_factor': 0.1,
        'hvac_cooling_rate': 0.5,
        'comfort_band': (22.0, 26.0),
        'occupancy_schedule': generate_occupancy(start_hour=8, end_hour=20)
    }


def create_strict_comfort_scenario():
    """
    Strict comfort requirements: Narrower temperature band.
    """
    return {
        'name': 'Strict Comfort',
        'description': 'Narrower comfort band requiring precise temperature control',
        'outdoor_temperature': generate_outdoor_temp(base=28, amplitude=6),
        'initial_indoor_temperature': 24.0,
        'insulation_factor': 0.1,
        'hvac_cooling_rate': 0.5,
        'comfort_band': (23.0, 25.0),  # Narrower band
        'occupancy_schedule': generate_occupancy(start_hour=9, end_hour=17)
    }


def generate_outdoor_temp(base=28, amplitude=6, phase_shift=-8):
    """
    Generate synthetic outdoor temperature for 24 hours.
    
    Parameters:
    -----------
    base : float
        Average temperature (°C)
    amplitude : float
        Temperature variation amplitude (°C)
    phase_shift : float
        Hour offset for temperature peak
    
    Returns:
    --------
    np.ndarray : Outdoor temperature for 144 timesteps
    """
    timesteps = 144
    hours = np.linspace(0, 24, timesteps)
    
    # Sinusoidal pattern: cooler at night, warmer during day
    outdoor_temp = base + amplitude * np.sin(2 * np.pi * (hours + phase_shift) / 24)
    
    return outdoor_temp


def generate_occupancy(start_hour=9, end_hour=17):
    """
    Generate occupancy schedule.
    
    Parameters:
    -----------
    start_hour : int
        Hour when occupancy begins (0-23)
    end_hour : int
        Hour when occupancy ends (1-24)
    
    Returns:
    --------
    np.ndarray : Binary occupancy for 144 timesteps
    """
    timesteps = 144
    occupancy = np.zeros(timesteps, dtype=int)
    
    # Convert hours to timesteps (6 timesteps per hour)
    start_step = start_hour * 6
    end_step = end_hour * 6
    
    occupancy[start_step:end_step] = 1
    
    return occupancy


def list_scenarios():
    """
    List all available scenarios with descriptions.
    
    Returns:
    --------
    dict : Scenario names and descriptions
    """
    scenarios = {
        'baseline': 'Standard classroom conditions with moderate outdoor temperature',
        'hot_day': 'Very hot outdoor conditions requiring more cooling',
        'well_insulated': 'Excellent building insulation minimizes heat transfer',
        'poor_insulation': 'Poor building insulation allows rapid heat transfer',
        'extended_hours': 'Extended occupancy schedule (08:00 - 20:00)',
        'strict_comfort': 'Narrower comfort band requiring precise temperature control'
    }
    return scenarios


# Example usage
if __name__ == "__main__":
    print("=== Available Scenarios ===\n")
    
    scenarios = list_scenarios()
    for name, description in scenarios.items():
        print(f"{name:20s} - {description}")
    
    print("\n=== Baseline Scenario Details ===\n")
    baseline = get_scenario('baseline')
    print(f"Name: {baseline['name']}")
    print(f"Description: {baseline['description']}")
    print(f"Initial indoor temp: {baseline['initial_indoor_temperature']}°C")
    print(f"Insulation factor: {baseline['insulation_factor']}")
    print(f"HVAC cooling rate: {baseline['hvac_cooling_rate']}°C/step")
    print(f"Comfort band: {baseline['comfort_band']}°C")
    print(f"Outdoor temp range: {baseline['outdoor_temperature'].min():.1f}°C - {baseline['outdoor_temperature'].max():.1f}°C")
    print(f"Occupied timesteps: {baseline['occupancy_schedule'].sum()}")