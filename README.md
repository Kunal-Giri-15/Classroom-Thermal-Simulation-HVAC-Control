# 🌡️ Classroom Thermal Simulation & HVAC Control

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28.0%2B-FF4B4B.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

An interactive, 24-hour thermal dynamics simulator and dashboard built with Streamlit. This application allows users to visualize and explore classroom thermal behaviors, HVAC control strategies, and the trade-offs between occupant comfort and energy consumption.

## 🌟 Features

- **Interactive 24-Hour Simulation:** Model temperature changes throughout a full day based on various parameters.
- **Rule-Based HVAC Control:** Analyze how different HVAC cooling rates and setpoints affect the indoor environment.
- **Comfort vs. Energy Trade-off Mode:** Compare strict versus relaxed comfort bands to evaluate potential energy savings.
- **Scenario Selection:** Choose from predefined scenarios (e.g., Summer Day, Winter Day, High Occupancy) or create your own custom parameters.
- **Customizable Parameters:** Adjust initial indoor temperature, building insulation factor, HVAC cooling rate, and comfort temperature ranges.
- **Rich Visualizations:** Explore dynamic charts built with Plotly, including temperature overlays, energy usage, and comfort metrics.

## 🚀 Getting Started

### Prerequisites

Make sure you have Python 3.8+ installed.

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/vlabs_project.git
   cd vlabs_project
   ```

2. (Optional but recommended) Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 🎮 Usage

Run the Streamlit application using the following command:

```bash
streamlit run main_app.py
```

The application will open automatically in your default web browser (typically at `http://localhost:8501`).

### Alternative App

There is also an alternative application utilizing a VAST model (`app_with_vast_model.py`), which can be run similarly:

```bash
streamlit run app_with_vast_model.py
```

## 📁 Project Structure

- `main_app.py`: The main Streamlit dashboard application.
- `app_with_vast_model.py`: Alternative Streamlit app featuring VAST model integration.
- `simulation.py`: Core logic for the thermal dynamics and HVAC simulation.
- `scenario.py`: Definitions for predefined environmental and occupancy scenarios.
- `requirements.txt`: Python dependencies.

## 🛠️ Built With

- [Streamlit](https://streamlit.io/) - The web framework used for the interactive dashboard.
- [Plotly](https://plotly.com/python/) - Used for creating rich, interactive charts.
- [Pandas](https://pandas.pydata.org/) - Data manipulation and analysis.
- [NumPy](https://numpy.org/) - Numerical computing.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
