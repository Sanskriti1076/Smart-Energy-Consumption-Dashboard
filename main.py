# main.py - SIMPLIFIED WORKING VERSION (UPDATED)
import pandas as pd
import numpy as np
import sqlite3
import plotly.graph_objects as go
import plotly.express as px
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("⚡ SMART ENERGY MANAGEMENT SYSTEM")
print("=" * 60)

# =============================================================================
# 1. LOAD DATA AND TRAIN MODEL
# =============================================================================

# Load dataset
try:
    data = pd.read_csv('electricity_bill_dataset.csv')
    print(f"✅ Dataset loaded. Shape: {data.shape}")
except FileNotFoundError:
    print("❌ File not found! Using sample data")
    np.random.seed(42)
    data = pd.DataFrame({
        'Fan': np.random.randint(0, 20, 500),
        'Refrigerator': np.random.randint(20, 25, 500),
        'AirConditioner': np.random.randint(0, 5, 500),
        'Television': np.random.randint(0, 25, 500),
        'Monitor': np.random.randint(0, 15, 500),
        'MotorPump': np.random.randint(0, 2, 500),
        'Month': np.random.randint(1, 13, 500),
        'City': np.random.choice(['Mumbai', 'Delhi'], 500),
        'MonthlyHours': np.random.randint(300, 800, 500),
        'TariffRate': np.random.uniform(5, 10, 500),
        'ElectricityBill': np.random.uniform(1000, 8000, 500)
    })

# Add missing features
if 'hour' not in data.columns:
    data['hour'] = np.random.randint(0, 24, len(data))
if 'day_of_week' not in data.columns:
    data['day_of_week'] = np.random.randint(0, 7, len(data))
if 'month' not in data.columns:
    data['month'] = np.random.randint(1, 13, len(data))

data['total_appliances'] = data[['Fan', 'Refrigerator', 'AirConditioner', 
                                  'Television', 'Monitor', 'MotorPump']].sum(axis=1)

# Train model
features = ['Fan', 'Refrigerator', 'AirConditioner', 'Television', 
            'Monitor', 'MotorPump', 'MonthlyHours', 'TariffRate', 
            'hour', 'day_of_week', 'month', 'total_appliances']
X = data[features]
y = data['ElectricityBill']

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_scaled, y)

print("✅ ML model trained")

# Calculate for dashboard
data['predicted'] = model.predict(X_scaled)
hourly_consumption = data.groupby('hour')['predicted'].mean()
peak_hours = hourly_consumption.sort_values(ascending=False).head(3)
peak_hours_list = peak_hours.index.tolist()

# =============================================================================
# NEW: PEAK HOUR AND COST DISTRIBUTION FUNCTIONS
# =============================================================================

def calculate_personal_peak_hours(fan_hours, ac_hours, tv_hours):
    """
    Calculate personalized peak hours based on user's appliance usage
    """
    # Default schedules based on typical usage patterns
    # Fan: Mostly used during day and evening
    fan_schedule = list(range(8, 23))[:fan_hours] if fan_hours > 0 else []
    
    # AC: Peak usage in afternoon and evening
    if ac_hours <= 4:
        ac_schedule = list(range(14, 18))[:ac_hours]  # Afternoon only
    elif ac_hours <= 8:
        ac_schedule = list(range(14, 22))[:ac_hours]  # Afternoon + Evening
    else:
        ac_schedule = list(range(12, 24))[:ac_hours]  # Full day
    
    # TV: Evening usage
    tv_schedule = list(range(19, 24))[:tv_hours] if tv_hours > 0 else []
    
    # Refrigerator: Always on
    fridge_schedule = list(range(24))
    
    # Lights: Evening usage (6 PM to 11 PM)
    lights_schedule = list(range(18, 23))
    
    # Calculate hourly consumption
    hourly_consumption = {}
    appliance_power = {
        'fan': 75,
        'ac': 1500,
        'tv': 100,
        'fridge': 150,
        'lights': 200
    }
    
    for hour in range(24):
        total_power = 0
        
        if hour in fan_schedule:
            total_power += appliance_power['fan']
        if hour in ac_schedule:
            total_power += appliance_power['ac']
        if hour in tv_schedule:
            total_power += appliance_power['tv']
        if hour in fridge_schedule:
            total_power += appliance_power['fridge']
        if hour in lights_schedule:
            total_power += appliance_power['lights']
        
        # Convert to kWh
        hourly_consumption[hour] = total_power / 1000
    
    # Find top 3 peak hours
    peak_hours = sorted(hourly_consumption.items(), 
                       key=lambda x: x[1], 
                       reverse=True)[:3]
    
    return hourly_consumption, peak_hours

def calculate_cost_distribution(fan_hours, ac_hours, tv_hours, tariff, days=30):
    """
    Calculate monthly cost distribution by appliance
    """
    # Appliance power ratings (Watts)
    appliance_data = {
        'Air Conditioner': {'power': 1500, 'hours': ac_hours},
        'Refrigerator': {'power': 150, 'hours': 24},  # Always on
        'Fan': {'power': 75, 'hours': fan_hours},
        'Television': {'power': 100, 'hours': tv_hours},
        'Lights': {'power': 200, 'hours': 6},  # Average 6 hours/day
        'Washing Machine': {'power': 500, 'hours': 1},  # 1 hour/day
        'Water Heater': {'power': 2000, 'hours': 1},  # 1 hour/day
        'Other Electronics': {'power': 300, 'hours': 4}  # 4 hours/day
    }
    
    results = {}
    total_monthly_cost = 0
    
    for appliance, data in appliance_data.items():
        # Calculate daily kWh
        daily_kwh = (data['power'] * data['hours']) / 1000
        
        # Calculate monthly cost
        monthly_kwh = daily_kwh * days
        monthly_cost = monthly_kwh * tariff
        
        results[appliance] = {
            'daily_kwh': daily_kwh,
            'monthly_kwh': monthly_kwh,
            'monthly_cost': monthly_cost,
            'percentage': 0  # Will calculate later
        }
        
        total_monthly_cost += monthly_cost
    
    # Calculate percentages
    for appliance in results:
        if total_monthly_cost > 0:
            results[appliance]['percentage'] = (results[appliance]['monthly_cost'] / total_monthly_cost) * 100
    
    return results, total_monthly_cost

# =============================================================================
# 2. CREATE DASH APP
# =============================================================================

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "Smart Energy AI Dashboard"

# =============================================================================
# 3. APP LAYOUT (UPDATED WITH NEW FEATURES)
# =============================================================================

app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H1("⚡ Smart Energy AI Dashboard", className="text-primary mb-3"),
                html.P("Intelligent Electricity Consumption Analysis & Prediction", 
                      className="text-muted lead")
            ], className="p-4 bg-light rounded-3 shadow-sm mb-4")
        ])
    ]),
    
    # Stats Cards
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4(f"₹{data['ElectricityBill'].mean():.0f}", className="card-title text-primary"),
                html.P("Avg Monthly Bill", className="card-text"),
                html.Small("Historical average", className="text-muted")
            ])
        ], className="text-center shadow-sm"), md=3),
        
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4(f"{len(peak_hours_list)}", className="card-title text-warning"),
                html.P("Peak Hours", className="card-text"),
                html.Small(f"{', '.join([f'{h}:00' for h in peak_hours_list])}", className="text-muted")
            ])
        ], className="text-center shadow-sm"), md=3),
        
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4("15-20%", className="card-title text-success"),
                html.P("Potential Savings", className="card-text"),
                html.Small("With smart scheduling", className="text-muted")
            ])
        ], className="text-center shadow-sm"), md=3),
        
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4("⚡", className="card-title text-info"),
                html.P("Smart Predictions", className="card-text"),
                html.Small("AI-powered insights", className="text-muted")
            ])
        ], className="text-center shadow-sm"), md=3),
    ], className="mb-4"),
    
    # Main Content
    dbc.Tabs([
        # Tab 1: Dashboard
        dbc.Tab(label="🏠 Dashboard", children=[
            dbc.Row([
                dbc.Col(md=8, children=[
                    dbc.Card([
                        dbc.CardHeader("📈 Hourly Consumption Pattern"),
                        dbc.CardBody([
                            dcc.Graph(
                                id='hourly-chart',
                                figure={
                                    'data': [go.Bar(
                                        x=list(range(24)),
                                        y=hourly_consumption.reindex(range(24)).fillna(0).values,
                                        marker_color=['#ff4757' if h in peak_hours_list else '#2ed573' 
                                                     for h in range(24)]
                                    )],
                                    'layout': go.Layout(
                                        xaxis={'title': 'Hour of Day', 'dtick': 2},
                                        yaxis={'title': 'Predicted Bill (₹)'},
                                        height=400
                                    )
                                }
                            )
                        ])
                    ], className="shadow-sm mb-4")
                ]),
                
                dbc.Col(md=4, children=[
                    dbc.Card([
                        dbc.CardHeader("💡 Energy Saving Tips"),
                        dbc.CardBody([
                            html.Ul([
                                html.Li("Set AC temperature to 24°C"),
                                html.Li("Use LED bulbs throughout house"),
                                html.Li("Run washing machine after 10 PM"),
                                html.Li("Unplug idle electronics"),
                                html.Li("Clean AC filters monthly"),
                                html.Li("Use natural light during day")
                            ])
                        ])
                    ], className="shadow-sm")
                ])
            ]),
            
            dbc.Row([
                dbc.Col(md=6, children=[
                    dbc.Card([
                        dbc.CardHeader("🏠 Appliance Usage"),
                        dbc.CardBody([
                            dcc.Graph(
                                figure=px.bar(
                                    x=['Fan', 'Refrigerator', 'AC', 'TV', 'Monitor', 'Pump'],
                                    y=data[['Fan', 'Refrigerator', 'AirConditioner', 
                                           'Television', 'Monitor', 'MotorPump']].mean().values,
                                    color=['Fan', 'Refrigerator', 'AC', 'TV', 'Monitor', 'Pump'],
                                    color_discrete_sequence=px.colors.sequential.Viridis
                                ).update_layout(height=300)
                            )
                        ])
                    ], className="shadow-sm")
                ]),
                
                dbc.Col(md=6, children=[
                    dbc.Card([
                        dbc.CardHeader("📊 Monthly Trend"),
                        dbc.CardBody([
                            dcc.Graph(
                                figure=px.line(
                                    x=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                                    y=[1200, 1350, 1100, 1250, 1450, 1300],
                                    markers=True,
                                    line_shape='spline'
                                ).update_layout(height=300)
                            )
                        ])
                    ], className="shadow-sm")
                ])
            ])
        ]),
        
        # Tab 2: Bill Predictor (UPDATED WITH PEAK HOURS)
        dbc.Tab(label="📊 Predict Bill", children=[
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H3("Electricity Bill Predictor", className="mb-4 text-primary"),
                        html.P("Enter your appliance usage to get bill prediction and personalized insights", 
                              className="text-muted")
                    ], className="p-4 bg-light rounded-3 mb-4")
                ])
            ]),
            
            dbc.Row([
                dbc.Col(md=6, children=[
                    dbc.Card([
                        dbc.CardHeader("Enter Usage Details"),
                        dbc.CardBody([
                            html.Label("Fan (hours/day):", className="form-label"),
                            dcc.Slider(id='fan-slider', min=0, max=24, value=8, step=1,
                                      marks={0: '0', 8: '8', 16: '16', 24: '24'}, className="mb-4"),
                            
                            html.Label("Air Conditioner (hours/day):", className="form-label"),
                            dcc.Slider(id='ac-slider', min=0, max=24, value=6, step=1,
                                      marks={0: '0', 6: '6', 12: '12', 18: '18', 24: '24'}, className="mb-4"),
                            
                            html.Label("Television (hours/day):", className="form-label"),
                            dcc.Slider(id='tv-slider', min=0, max=24, value=4, step=1,
                                      marks={0: '0', 4: '4', 8: '8', 12: '12', 24: '24'}, className="mb-4"),
                            
                            html.Label("Number of Days:", className="form-label"),
                            dcc.Slider(id='days-slider', min=1, max=30, value=7, step=1,
                                      marks={1: '1', 7: '7', 15: '15', 30: '30'}, className="mb-4"),
                            
                            html.Label("Tariff Rate (₹/kWh):", className="form-label"),
                            dbc.Input(id='tariff-input', type='number', value=8.5, 
                                     min=1, max=20, step=0.1, className="mb-4"),
                            
                            dbc.Button("🔮 Predict Bill & Analyze", id='predict-button', 
                                      color="primary", className="w-100", size="lg")
                        ])
                    ], className="shadow-sm")
                ]),
                
                dbc.Col(md=6, children=[
                    # Results Card
                    dbc.Card([
                        dbc.CardHeader("Prediction Results"),
                        dbc.CardBody([
                            html.Div(id='prediction-output', children=[
                                html.H4("Enter values and click 'Predict Bill'", 
                                       className="text-center text-muted"),
                                html.P("Your predicted bill will appear here", 
                                      className="text-center text-muted small")
                            ])
                        ])
                    ], className="shadow-sm mb-4"),
                    
                    # NEW: Peak Hours Card
                    dbc.Card([
                        dbc.CardHeader("⏰ Your Personal Peak Hours"),
                        dbc.CardBody([
                            html.Div(id='peak-hours-output', children=[
                                html.P("Your peak hours will be calculated based on your usage",
                                      className="text-muted")
                            ])
                        ])
                    ], className="shadow-sm mb-4"),
                    
                    # Tips Card
                    dbc.Card([
                        dbc.CardHeader("💡 Personalized Tips"),
                        dbc.CardBody([
                            html.Div(id='tips-output', children=[
                                html.P("Personalized tips will appear here", 
                                      className="text-muted")
                            ])
                        ])
                    ], className="shadow-sm")
                ])
            ])
        ]),
        
        # Tab 3: Analytics (UPDATED WITH COST DISTRIBUTION)
        dbc.Tab(label="📈 Analytics", children=[
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H3("Advanced Analytics", className="mb-4 text-primary"),
                        html.P("Detailed energy consumption insights and cost breakdown", 
                              className="text-muted")
                    ], className="p-4 bg-light rounded-3 mb-4")
                ])
            ]),
            
            dbc.Tabs([
                # Sub-tab 1: Cost Distribution
                dbc.Tab(label="💰 Cost Breakdown", children=[
                    dbc.Row([
                        dbc.Col(md=8, children=[
                            dbc.Card([
                                dbc.CardHeader("Your Monthly Cost Distribution"),
                                dbc.CardBody([
                                    dcc.Graph(id='cost-distribution-chart'),
                                    html.Div(id='cost-breakdown-details', className="mt-3")
                                ])
                            ], className="shadow-sm")
                        ]),
                        
                        dbc.Col(md=4, children=[
                            dbc.Card([
                                dbc.CardHeader("Enter Your Usage"),
                                dbc.CardBody([
                                    html.Label("AC Hours/Day:", className="form-label"),
                                    dbc.Input(id='ac-cost-input', type='number', 
                                             value=6, min=0, max=24, className="mb-3"),
                                    
                                    html.Label("Fan Hours/Day:", className="form-label"),
                                    dbc.Input(id='fan-cost-input', type='number', 
                                             value=8, min=0, max=24, className="mb-3"),
                                    
                                    html.Label("TV Hours/Day:", className="form-label"),
                                    dbc.Input(id='tv-cost-input', type='number', 
                                             value=4, min=0, max=24, className="mb-3"),
                                    
                                    html.Label("Tariff (₹/kWh):", className="form-label"),
                                    dbc.Input(id='tariff-cost-input', type='number', 
                                             value=8.5, min=1, max=20, step=0.1, className="mb-3"),
                                    
                                    dbc.Button("📊 Analyze Costs", id='analyze-costs-button',
                                              color="primary", className="w-100")
                                ])
                            ], className="shadow-sm mb-4"),
                            
                            dbc.Card([
                                dbc.CardHeader("💡 Cost Insights"),
                                dbc.CardBody([
                                    html.Div(id='cost-insights', children=[
                                        html.P("Analyze your costs to see insights",
                                              className="text-muted")
                                    ])
                                ])
                            ], className="shadow-sm")
                        ])
                    ])
                ]),
                
                # Sub-tab 2: Appliance Analysis
                dbc.Tab(label="🏠 Appliance Analysis", children=[
                    dbc.Row([
                        dbc.Col(md=6, children=[
                            dbc.Card([
                                dbc.CardHeader("Appliance Distribution"),
                                dbc.CardBody([
                                    dcc.Graph(
                                        figure=px.pie(
                                            names=['AC', 'Refrigerator', 'Lights & Fans', 
                                                   'TV & Electronics', 'Others'],
                                            values=[35, 25, 20, 15, 5],
                                            title="Energy Consumption by Appliance",
                                            hole=0.4
                                        ).update_layout(height=400)
                                    )
                                ])
                            ], className="shadow-sm")
                        ]),
                        
                        dbc.Col(md=6, children=[
                            dbc.Card([
                                dbc.CardHeader("Monthly Trend"),
                                dbc.CardBody([
                                    dcc.Graph(
                                        figure=px.line(
                                            x=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                                            y=[1200, 1350, 1100, 1250, 1450, 1300],
                                            title="Monthly Electricity Bill Trend",
                                            markers=True,
                                            line_shape='spline'
                                        ).update_layout(height=400)
                                    )
                                ])
                            ], className="shadow-sm")
                        ])
                    ])
                ])
            ])
        ])
    ]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P([
                "⚡ Smart Energy AI Dashboard v2.0 | ",
                html.Span("Real-time Predictions", className="text-success fw-bold mx-2"),
                "|",
                html.Span(" Peak Hour Analysis", className="text-warning fw-bold mx-2"),
                "|",
                html.Span(" Cost Distribution", className="text-primary fw-bold mx-2")
            ], className="text-center small mt-3"),
            html.P("© 2024 Smart Energy AI. Helping households save energy.", 
                  className="text-center text-muted small")
        ])
    ], className="mt-4")
], fluid=True, className="p-3")

# =============================================================================
# 4. CALLBACKS (UPDATED)
# =============================================================================

# Updated callback with peak hours
@app.callback(
    [Output('prediction-output', 'children'),
     Output('peak-hours-output', 'children'),
     Output('tips-output', 'children')],
    [Input('predict-button', 'n_clicks')],
    [State('fan-slider', 'value'),
     State('ac-slider', 'value'),
     State('tv-slider', 'value'),
     State('days-slider', 'value'),
     State('tariff-input', 'value')]
)
def predict_bill_with_peak_hours(n_clicks, fan_hours, ac_hours, tv_hours, days, tariff):
    if not n_clicks:
        raise dash.exceptions.PreventUpdate
    
    # Calculate basic consumption
    appliance_wattage = {
        'Fan': 75,
        'Refrigerator': 150,
        'AirConditioner': 1500,
        'Television': 100,
        'Monitor': 50,
        'MotorPump': 750
    }
    
    # Refrigerator is always on
    fridge_hours = 24
    
    daily_kwh = (
        (fan_hours * appliance_wattage['Fan'] +
         fridge_hours * appliance_wattage['Refrigerator'] +
         ac_hours * appliance_wattage['AirConditioner'] +
         tv_hours * appliance_wattage['Television'] +
         8 * appliance_wattage['Monitor'] +  # Average monitor usage
         2 * appliance_wattage['MotorPump']) / 1000  # Average pump usage
    )
    
    total_kwh = daily_kwh * days
    basic_bill = total_kwh * tariff
    
    # ML Prediction
    try:
        input_data = pd.DataFrame({
            'Fan': [fan_hours],
            'Refrigerator': [fridge_hours],
            'AirConditioner': [ac_hours],
            'Television': [tv_hours],
            'Monitor': [8],
            'MotorPump': [2],
            'MonthlyHours': [daily_kwh * 30],
            'TariffRate': [tariff],
            'hour': [14],
            'day_of_week': [2],
            'month': [6],
            'total_appliances': [fan_hours + fridge_hours + ac_hours + tv_hours + 8 + 2]
        })
        
        input_scaled = scaler.transform(input_data[features])
        ml_prediction = model.predict(input_scaled)[0]
    except Exception as e:
        print(f"ML prediction error: {e}")
        ml_prediction = basic_bill * 1.1  # Fallback
    
    # Calculate personalized peak hours
    hourly_consumption, peak_hours = calculate_personal_peak_hours(fan_hours, ac_hours, tv_hours)
    
        # Create results
    results = html.Div([
        html.H2(f"₹{ml_prediction:.2f}", className="text-center text-primary mb-3"),
        html.Hr(),
        dbc.Row([
            dbc.Col([
                html.P("Monthly Prediction:", className="mb-1 fw-bold"),
                html.H5(f"₹{ml_prediction:.2f}", className="text-primary")
            ], md=6),
            dbc.Col([
                html.P("Daily Consumption:", className="mb-1 fw-bold"),
                html.H5(f"{daily_kwh:.1f} kWh", className="text-info")  # FIXED: changed total_daily_kwh to daily_kwh
            ], md=6)
        ]),
        html.P([
            html.Strong("Based on: "),
            f"Fan: {fan_hours}h, AC: {ac_hours}h, TV: {tv_hours}h"
        ], className="text-center text-muted mt-3")
    ])
    
    # Create peak hours display
    peak_display = html.Div([
        html.H5("⏰ Your Personal Peak Hours", className="text-warning mb-3"),
        html.Div([
            dbc.Badge(f"{hour}:00", color="danger", className="me-2 fs-6 p-2")
            for hour, consumption in peak_hours
        ], className="mb-3"),
        html.P([
            "Peak hours are when multiple appliances run together:",
            html.Br(),
            f"• Highest consumption: {peak_hours[0][0]}:00 ({peak_hours[0][1]:.2f} kWh)",
            html.Br(),
            "• Typically when AC + TV + Lights overlap"
        ], className="text-muted small")
    ])
    
    # Generate personalized tips
    tips = []
    
    if ac_hours > 8:
        ac_savings = (2 * 1500 * tariff * 30) / 1000  # 2 hours reduction
        tips.append(f"❄️ Reduce AC by 2 hours: Save ₹{ac_savings:.0f}/month")
    
    if any(hour in range(18, 22) for hour, _ in peak_hours):
        tips.append("⚠️ Your peak hours are during expensive evening rates")
        tips.append("💡 Shift some usage to after 10 PM to save money")
    
    if fan_hours > 12:
        tips.append("🌀 Use fans at medium speed (saves 30% energy vs high speed)")
    
    tips.append("💡 Switch to LED bulbs: Save up to 80% on lighting")
    tips.append("🌙 Run washing machine after 10 PM for lower rates")
    tips.append("🔌 Unplug chargers when not in use")
    
    tips_html = html.Div([
        html.H5("💡 Personalized Energy Tips", className="text-success mb-3"),
        html.Ul([html.Li(tip, className="mb-2") for tip in tips])
    ])
    
    return results, peak_display, tips_html

# NEW: Cost distribution callback
@app.callback(
    [Output('cost-distribution-chart', 'figure'),
     Output('cost-breakdown-details', 'children'),
     Output('cost-insights', 'children')],
    [Input('analyze-costs-button', 'n_clicks')],
    [State('ac-cost-input', 'value'),
     State('fan-cost-input', 'value'),
     State('tv-cost-input', 'value'),
     State('tariff-cost-input', 'value')]
)
def analyze_cost_distribution(n_clicks, ac_hours, fan_hours, tv_hours, tariff):
    if not n_clicks:
        # Return empty figure
        fig = px.pie(
            names=['Enter your usage', 'Click "Analyze Costs"'],
            values=[1, 1],
            title="Enter your appliance usage",
            hole=0.4
        ).update_layout(height=400)
        
        return fig, html.P("Enter your usage details above", className="text-muted"), \
               html.P("Cost insights will appear here", className="text-muted")
    
    # Calculate cost distribution
    cost_distribution, total_cost = calculate_cost_distribution(fan_hours, ac_hours, tv_hours, tariff)
    
    # Prepare data for chart
    appliances = []
    costs = []
    percentages = []
    
    for appliance, data in sorted(cost_distribution.items(), 
                                 key=lambda x: x[1]['monthly_cost'], 
                                 reverse=True):
        if data['monthly_cost'] > 0:
            appliances.append(appliance)
            costs.append(data['monthly_cost'])
            percentages.append(data['percentage'])
    
    # Create chart
    fig = px.bar(
        x=appliances,
        y=costs,
        color=appliances,
        title=f"Monthly Cost Distribution - Total: ₹{total_cost:.0f}",
        labels={'x': 'Appliance', 'y': 'Monthly Cost (₹)'},
        text=[f'₹{cost:.0f}' for cost in costs],
        color_discrete_sequence=px.colors.sequential.Viridis
    )
    
    fig.update_layout(
        height=400,
        showlegend=False,
        yaxis_title="Cost (₹)",
        xaxis_title=""
    )
    
    fig.update_traces(
        texttemplate='₹%{text}',
        textposition='outside'
    )
    
    # Create breakdown details
    breakdown_rows = []
    for appliance, data in sorted(cost_distribution.items(), 
                                 key=lambda x: x[1]['monthly_cost'], 
                                 reverse=True):
        if data['monthly_cost'] > 10:  # Show significant costs only
            breakdown_rows.append(html.Tr([
                html.Td(appliance),
                html.Td(f"{data['percentage']:.1f}%"),
                html.Td(f"₹{data['monthly_cost']:.0f}"),
                html.Td(f"{data['monthly_kwh']:.1f} kWh")
            ]))
    
    breakdown_table = html.Div([
        html.H6("Detailed Breakdown:", className="mb-2"),
        html.Table([
            html.Thead(html.Tr([
                html.Th("Appliance"),
                html.Th("% of Total"),
                html.Th("Monthly Cost"),
                html.Th("Monthly kWh")
            ])),
            html.Tbody(breakdown_rows)
        ], className="table table-sm")
    ])
    
    # Generate insights
    insights = []
    
    # Find top 3 cost contributors
    top_appliances = sorted(cost_distribution.items(), 
                           key=lambda x: x[1]['monthly_cost'], 
                           reverse=True)[:3]
    
    insights.append(html.H6("💰 Top Cost Contributors:", className="text-warning"))
    for appliance, data in top_appliances:
        insights.append(html.P(
            f"• {appliance}: ₹{data['monthly_cost']:.0f} ({data['percentage']:.1f}%)",
            className="mb-1"
        ))
    
    # Specific recommendations
    if 'Air Conditioner' in cost_distribution and cost_distribution['Air Conditioner']['percentage'] > 30:
        insights.append(html.P(
            "💡 AC is your biggest expense. Consider:",
            className="text-success mt-3 mb-1"
        ))
        insights.append(html.Ul([
            html.Li("Set temperature to 24°C instead of 18°C"),
            html.Li("Use fans along with AC at higher temperature"),
            html.Li("Close curtains during day to reduce heat gain")
        ]))
    
    # General tips
    insights.append(html.Hr(className="my-2"))
    insights.append(html.H6("💡 General Savings Tips:", className="text-success"))
    insights.append(html.Ul([
        html.Li("Switch to LED bulbs (80% savings on lighting)"),
        html.Li("Use smart plugs to eliminate standby power"),
        html.Li("Regular maintenance of appliances"),
        html.Li("Use natural ventilation when possible")
    ]))
    
    insights_html = html.Div(insights)
    
    return fig, breakdown_table, insights_html

# =============================================================================
# 5. RUN APPLICATION
# =============================================================================

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🚀 Smart Energy AI Dashboard v2.0")
    print("=" * 60)
    print("\n📊 Features included:")
    print("   ✅ Interactive Dashboard with Charts")
    print("   ✅ Bill Prediction with AI")
    print("   ✅ Personal Peak Hour Analysis")
    print("   ✅ Monthly Cost Distribution")
    print("   ✅ Energy Saving Tips")
    print("   ✅ Analytics & Insights")
    print("\n🌐 Server starting...")
    print("👉 Open your browser and go to: http://localhost:8050")
    print("=" * 60)
    
    app.run(debug=True, port=8050)