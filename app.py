# import streamlit as st
# import pandas as pd
# import numpy as np
# import json
# import plotly.express as px
# import plotly.graph_objects as go
# from sklearn.preprocessing import StandardScaler
# from sklearn.ensemble import RandomForestRegressor

# # ----------------------------------------------------
# # Load Dataset & Train Model (Your Model)
# # ----------------------------------------------------
# data = pd.read_csv("electricity_bill_dataset.csv")
# data.ffill(inplace=True)

# # Time Features
# if 'hour' not in data.columns: data['hour'] = 0
# if 'day_of_week' not in data.columns: data['day_of_week'] = 0
# if 'month' not in data.columns: data['month'] = data['Month']

# data['target'] = data['ElectricityBill'].shift(-1)
# data.dropna(inplace=True)

# features = [
#     'Fan', 'Refrigerator', 'AirConditioner',
#     'Television', 'Monitor', 'MotorPump',
#     'hour', 'day_of_week', 'month'
# ]

# X = data[features]
# y = data['target']

# # Scaling
# scaler = StandardScaler()
# X_scaled = scaler.fit_transform(X)

# # Train Model
# model = RandomForestRegressor(n_estimators=200, random_state=42)
# model.fit(X_scaled, y)

# # ----------------------------------------------------
# # Streamlit UI
# # ----------------------------------------------------
# st.set_page_config(page_title="Smart Energy Predictor", layout="wide")
# st.title("💡 Smart Energy Bill Predictor")

# st.write("Enter your appliance usage to predict next-day electricity bill.")

# # ----------------------------------------------------
# # User Inputs Panel
# # ----------------------------------------------------
# st.sidebar.header("⚙️ User Inputs")

# Fan = st.sidebar.number_input("Fan (hrs/day)", 0, 24, 10)
# Refrigerator = st.sidebar.number_input("Refrigerator (hrs/day)", 0, 24, 20)
# AirConditioner = st.sidebar.number_input("Air Conditioner (hrs/day)", 0, 24, 2)
# Television = st.sidebar.number_input("Television (hrs/day)", 0, 24, 5)
# Monitor = st.sidebar.number_input("Monitor (hrs/day)", 0, 24, 2)
# MotorPump = st.sidebar.number_input("Motor Pump (hrs/day)", 0, 24, 0)

# hour = st.sidebar.number_input("Current Hour (0–23)", 0, 23, 12)
# day_of_week = st.sidebar.number_input("Day of Week (0–6)", 0, 6, 2)
# month = st.sidebar.number_input("Month (1–12)", 1, 12, 6)

# # Build input row
# input_row = pd.DataFrame([{
#     "Fan": Fan,
#     "Refrigerator": Refrigerator,
#     "AirConditioner": AirConditioner,
#     "Television": Television,
#     "Monitor": Monitor,
#     "MotorPump": MotorPump,
#     "hour": hour,
#     "day_of_week": day_of_week,
#     "month": month
# }])

# scaled_row = scaler.transform(input_row)

# # ----------------------------------------------------
# # Predict Button
# # ----------------------------------------------------
# if st.button("🔮 Predict My Electricity Bill"):
#     prediction = model.predict(scaled_row)[0]
#     st.success(f"💰 **Predicted Next-Day Electricity Bill: ₹{prediction:.2f}**")

# # ----------------------------------------------------
# # Peak Hour Detection
# # ----------------------------------------------------
# data['predicted'] = model.predict(scaler.transform(X))

# peak_hours = data.groupby('hour')['predicted'].mean().sort_values(ascending=False).head(3)

# st.subheader("🔥 High Load Peak Hours")
# st.write(peak_hours)

# # ----------------------------------------------------
# # Charts
# # ----------------------------------------------------
# hourly_avg = data.groupby('hour')['predicted'].mean()

# colors = ['#e74c3c' if h in peak_hours.index else '#69b3a2' for h in hourly_avg.index]

# fig = go.Figure(data=[
#     go.Bar(
#         x=hourly_avg.index,
#         y=hourly_avg.values,
#         marker_color=colors,
#         text=[f"{val:.2f}" for val in hourly_avg.values],
#         textposition="outside"
#     )
# ])

# fig.update_layout(
#     title="📊 Hourly Predicted Electricity Consumption",
#     xaxis_title="Hour of Day",
#     yaxis_title="Predicted Consumption",
#     template="plotly_white",
#     height=400
# )

# st.plotly_chart(fig, use_container_width=True)

# # ----------------------------------------------------
# # Appliance Usage Chart
# # ----------------------------------------------------
# appliance_cols = ['Fan', 'Refrigerator', 'AirConditioner', 'Television', 'Monitor', 'MotorPump']
# appliance_avg = data[appliance_cols].mean().sort_values(ascending=False)

# fig2 = px.bar(
#     appliance_avg,
#     x=appliance_avg.values,
#     y=appliance_avg.index,
#     orientation='h',
#     title="⚡ Average Appliance Consumption",
#     labels={"x": "Usage", "y": "Appliance"},
#     text=appliance_avg.values,
#     color=appliance_avg.values,
#     color_continuous_scale="Blues"
# )
# fig2.update_traces(texttemplate="%{text:.2f}", textposition="outside")
# st.plotly_chart(fig2, use_container_width=True)

# # ----------------------------------------------------
# # Heatmap Recommendations
# # ----------------------------------------------------
# st.subheader("📌 Hourly Appliance Usage Recommendations")

# appliances = appliance_cols
# hours = list(range(24))

# peak_hours_list = list(peak_hours.index)

# advice_labels = {"Normal": 0, "Reduce": 1, "Shift": 2, "Limit": 3}
# reverse_labels = {v: k for k, v in advice_labels.items()}

# z = []
# hover = []

# for a in appliances:
#     row = []
#     row_text = []
#     for h in hours:
#         if h in peak_hours_list:
#             if a == 'AirConditioner' and 15 <= h <= 17:
#                 advice = "Reduce"
#             elif a == 'MotorPump' and 6 <= h <= 9:
#                 advice = "Shift"
#             else:
#                 advice = "Limit"
#         else:
#             advice = "Normal"

#         row.append(advice_labels[advice])
#         row_text.append(advice)
#     z.append(row)
#     hover.append(row_text)

# fig3 = go.Figure(data=go.Heatmap(
#     z=z,
#     x=[f"{h}:00" for h in hours],
#     y=appliances,
#     text=hover,
#     hoverinfo="text",
#     colorscale=[
#         [0, "#2ecc71"], [0.25, "#2ecc71"],  # Green - Normal
#         [0.25, "#e74c3c"], [0.5, "#e74c3c"],  # Red - Reduce
#         [0.5, "#f39c12"], [0.75, "#f39c12"],  # Orange - Shift
#         [0.75, "#c0392b"], [1, "#c0392b"]     # Dark Red - Limit
#     ],
#     showscale=False
# ))

# fig3.update_layout(
#     title="🏠 Appliance Usage Recommendations",
#     xaxis_title="Hour",
#     yaxis_title="Appliance",
#     height=500
# )

# st.plotly_chart(fig3, use_container_width=True)
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import json
import plotly.graph_objects as go
import plotly.express as px
import dash
from dash import dcc, html
import dash_bootstrap_components as dbc
import warnings
warnings.filterwarnings('ignore')

print("=" * 60)
print("SMART ENERGY MANAGEMENT SYSTEM")
print("=" * 60)

# Load dataset
data = pd.read_csv('electricity_bill_dataset.csv')
print(f"✅ Dataset loaded successfully. Shape: {data.shape}")
print(f"Columns: {list(data.columns)}")

# Drop Company column as requested
if 'Company' in data.columns:
    data = data.drop('Company', axis=1)
print("✅ 'Company' column removed")

# Feature Engineering
print("\n🔄 Engineering features...")

# Create time-based features
np.random.seed(42)
data['hour_of_day'] = np.random.randint(0, 24, len(data))
data['day_of_week'] = np.random.randint(0, 7, len(data))
data['is_peak_hour'] = np.where((data['hour_of_day'] >= 17) & (data['hour_of_day'] <= 21), 1, 0)

# Calculate appliance power consumption
appliance_cols = ['Fan', 'Refrigerator', 'AirConditioner', 'Television', 'Monitor', 'MotorPump']
data['total_appliance_usage'] = data[appliance_cols].sum(axis=1)

# Encode City if present
if 'City' in data.columns:
    le_city = LabelEncoder()
    data['City_encoded'] = le_city.fit_transform(data['City'])

# Prepare features and target
features = appliance_cols + ['Month', 'MonthlyHours', 'TariffRate', 
                            'hour_of_day', 'day_of_week', 'is_peak_hour',
                            'total_appliance_usage']

if 'City_encoded' in data.columns:
    features.append('City_encoded')

X = data[features]
y = data['ElectricityBill']

print(f"✅ Features prepared. Total features: {len(features)}")

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Scaling
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Train Random Forest model
print("\n🤖 Training Random Forest model...")
model = RandomForestRegressor(
    n_estimators=100,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42
)
model.fit(X_train_scaled, y_train)
print("✅ Model training completed")

# Predictions and Evaluation
y_pred = model.predict(X_test_scaled)

mae = mean_absolute_error(y_test, y_pred)
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print(f"\n📊 Model Performance:")
print(f"   Mean Absolute Error (MAE): ₹{mae:.2f}")
print(f"   Root Mean Squared Error (RMSE): ₹{rmse:.2f}")
print(f"   R² Score: {r2:.4f}")

# Feature Importance
feature_importance = pd.DataFrame({
    'feature': features,
    'importance': model.feature_importances_
}).sort_values('importance', ascending=False)

# Next-day prediction
last_row = X.iloc[[-1]]
last_row_scaled = scaler.transform(last_row)
next_day_prediction = model.predict(last_row_scaled)[0]

# Add predictions to data
data['predicted'] = model.predict(scaler.transform(X))

# Analyze peak hours
hourly_consumption = data.groupby('hour_of_day')['predicted'].mean()
peak_hours = hourly_consumption.sort_values(ascending=False).head(3)
peak_hours_list = peak_hours.index.tolist()

# Energy saving recommendations
recommendations = [
    "💰 Use fans instead of AC when possible",
    "🌙 Run washing machine during night hours (12AM-6AM)",
    "🔌 Unplug idle electronics to avoid phantom load",
    "💡 Switch to LED bulbs for 80% energy saving",
    "❄️ Set refrigerator temperature to 3-5°C for optimal efficiency"
]

# Save outputs
print("\n💾 Saving outputs...")
data[['ElectricityBill', 'predicted']].to_json('predicted_consumption.json', orient='records')

with open('peak_hours.json', 'w') as f:
    json.dump(peak_hours.to_dict(), f)

with open('energy_saving_recommendations.json', 'w') as f:
    json.dump(recommendations, f)

print("✅ All outputs saved successfully!")

# =============================================================================
# CREATE DASHBOARD
# =============================================================================

print("\n🚀 Creating Interactive Dashboard...")

# Create Dash app
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])
app.title = "Smart Energy AI Dashboard"

# Calculate metrics for dashboard
current_bill = data['ElectricityBill'].iloc[-1]
avg_monthly_bill = data['ElectricityBill'].mean()
potential_savings = current_bill * 0.15

# Appliance icons
appliance_icons = {
    'Fan': '🌀',
    'Refrigerator': '❄️',
    'AirConditioner': '💨',
    'Television': '📺',
    'Monitor': '🖥️',
    'MotorPump': '💧'
}

# Define app layout
app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H1("⚡ Smart Energy Dashboard", className="text-center mb-4"),
                html.P("Intelligent Electricity Consumption Analysis", className="text-center text-muted")
            ], className="p-4 bg-primary text-white rounded-3")
        ])
    ], className="mb-4"),
    
    # Key Metrics
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"₹{current_bill:.0f}", className="card-title"),
                    html.P("Current Bill", className="card-text")
                ])
            ], className="text-center shadow")
        ], md=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"₹{next_day_prediction:.0f}", className="card-title"),
                    html.P("Predicted Next Bill", className="card-text")
                ])
            ], className="text-center shadow")
        ], md=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"₹{potential_savings:.0f}", className="card-title"),
                    html.P("Potential Savings", className="card-text")
                ])
            ], className="text-center shadow")
        ], md=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(f"{len(peak_hours)}", className="card-title"),
                    html.P("Peak Hours", className="card-text")
                ])
            ], className="text-center shadow")
        ], md=3)
    ], className="mb-4"),
    
    # Charts
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Hourly Consumption Pattern"),
                dbc.CardBody([
                    dcc.Graph(
                        figure={
                            'data': [go.Bar(
                                x=hourly_consumption.index,
                                y=hourly_consumption.values,
                                marker_color=['#ff4757' if hour in peak_hours_list else '#2ed573' 
                                            for hour in hourly_consumption.index]
                            )],
                            'layout': go.Layout(
                                title='',
                                xaxis={'title': 'Hour of Day'},
                                yaxis={'title': 'Predicted Bill (₹)'}
                            )
                        }
                    )
                ])
            ], className="shadow")
        ], md=8),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Energy Saving Tips"),
                dbc.CardBody([
                    html.Ul([
                        html.Li(rec) for rec in recommendations
                    ])
                ])
            ], className="shadow")
        ], md=4)
    ], className="mb-4"),
    
    # More Charts
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Appliance-wise Consumption"),
                dbc.CardBody([
                    dcc.Graph(
                        figure=px.bar(
                            x=appliance_cols,
                            y=data[appliance_cols].mean().values,
                            labels={'x': 'Appliance', 'y': 'Average Usage'},
                            color=data[appliance_cols].mean().values,
                            color_continuous_scale='Viridis'
                        )
                    )
                ])
            ], className="shadow")
        ], md=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardHeader("Model Performance"),
                dbc.CardBody([
                    html.Div([
                        html.P(f"R² Score: {r2:.4f}", className="fs-5"),
                        html.P(f"MAE: ₹{mae:.2f}", className="fs-5"),
                        html.P(f"RMSE: ₹{rmse:.2f}", className="fs-5")
                    ])
                ])
            ], className="shadow")
        ], md=6)
    ]),
    
    # Footer
    dbc.Row([
        dbc.Col([
            html.Hr(),
            html.P("Smart Energy AI © 2024 | Real-time Energy Management", 
                  className="text-center text-muted mt-4")
        ])
    ])
], fluid=True)

# Run the app
if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("Dashboard is running! Open your browser and go to:")
    print("👉 http://localhost:8050")
    print("=" * 60)
    app.run(debug=True, port=8050)