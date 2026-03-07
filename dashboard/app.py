import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.graph_objs as go
import pandas as pd
from simulation.grid import GridSimulation

app = dash.Dash(__name__)

# Run an initial simulation to have some data
sim = GridSimulation()
history = sim.run(steps=288) # 24 hours

def get_dataframe():
    data = []
    for s in history:
        data.append({
            "hour": s.hour,
            "total_load": s.total_load_mw,
            "total_generation": s.total_generation_mw,
            "wind": s.wind_output_mw,
            "solar": s.solar_output_mw,
            "thermal": s.thermal_output_mw,
            "hydro": s.hydro_output_mw,
            "frequency": s.frequency_hz,
            "renewable_share": s.renewable_share_pct,
            "mismatch": s.mismatch_mw
        })
    return pd.DataFrame(data)

df = get_dataframe()

latest_explanation = None
latest_event_info = None

if sim.advisor and sim.advisor.explanation_log:
    latest = sim.advisor.explanation_log[-1]
    latest_event_info = f"Hour {latest['hour']:.2f} | {latest['action']}"
    latest_explanation = latest['explanation']

advisor_panel = html.Div([
    html.H3("⚡ GRID ADVISOR — Last Event", style={'color': '#2C3E50', 'borderBottom': '1px solid #ccc', 'paddingBottom': '10px'}),
    html.Div([
        html.Strong(latest_event_info) if latest_event_info else html.Strong("No grid events required agent actions."),
        html.P(latest_explanation if latest_explanation else "No explanations available.", 
               style={'fontStyle': 'italic', 'marginTop': '10px', 'backgroundColor': '#f9f9f9', 
                      'padding': '15px', 'borderLeft': '4px solid #2980b9', 'whiteSpace': 'pre-wrap'})
    ])
], style={'margin': '20px auto', 'width': '96%', 'padding': '20px', 'border': '1px solid #e0e0e0', 
          'borderRadius': '5px', 'backgroundColor': '#ffffff', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'})

app.layout = html.Div([
    html.H1("⚡ Smart Energy Grid Simulation Dashboard", style={'textAlign': 'center', 'color': '#2C3E50', 'fontFamily': 'Arial'}),
    advisor_panel,
    html.Div([
        html.Div([
            html.H3("Supply vs Demand Overview"),
            dcc.Graph(id='supply-demand-graph', figure={
                'data': [
                    go.Scatter(x=df['hour'], y=df['total_load'], mode='lines', name='Total Load', line=dict(color='red', width=2)),
                    go.Scatter(x=df['hour'], y=df['total_generation'], mode='lines', name='Total Generation', line=dict(color='blue', width=2))
                ],
                'layout': go.Layout(xaxis={'title': 'Hour of Day'}, yaxis={'title': 'Power (MW)'}, hovermode='closest')
            })
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("Generation Mix"),
            dcc.Graph(id='generation-mix-graph', figure={
                'data': [
                    go.Scatter(x=df['hour'], y=df['wind'], mode='none', stackgroup='one', name='Wind', fillcolor='#87CEEB'),
                    go.Scatter(x=df['hour'], y=df['solar'], mode='none', stackgroup='one', name='Solar', fillcolor='#FFD700'),
                    go.Scatter(x=df['hour'], y=df['hydro'], mode='none', stackgroup='one', name='Hydro', fillcolor='#4682B4'),
                    go.Scatter(x=df['hour'], y=df['thermal'], mode='none', stackgroup='one', name='Thermal', fillcolor='#8B4513')
                ],
                'layout': go.Layout(xaxis={'title': 'Hour of Day'}, yaxis={'title': 'Power (MW)'}, hovermode='closest')
            })
        ], style={'width': '48%', 'display': 'inline-block'})
    ]),
    
    html.Div([
        html.Div([
            html.H3("Grid Stability (Frequency)"),
            dcc.Graph(id='frequency-graph', figure={
                'data': [
                    go.Scatter(x=df['hour'], y=df['frequency'], mode='lines', name='Frequency (Hz)', line=dict(color='green'))
                ],
                'layout': go.Layout(xaxis={'title': 'Hour of Day'}, yaxis={'title': 'Frequency (Hz)'}, 
                                    shapes=[dict(type='line', y0=50, y1=50, x0=0, x1=24, line=dict(color='gray', dash='dash'))])
            })
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("Renewable Share (%)"),
            dcc.Graph(id='renewable-graph', figure={
                'data': [
                    go.Scatter(x=df['hour'], y=df['renewable_share'], mode='lines', name='Renewable %', line=dict(color='orange'))
                ],
                'layout': go.Layout(xaxis={'title': 'Hour of Day'}, yaxis={'title': 'Percentage (%)', 'range': [0, 100]})
            })
        ], style={'width': '48%', 'display': 'inline-block'})
    ]),
    
    html.Div([
        html.H3("Full Agent Action Log & Explanations", style={'marginTop': '30px', 'borderBottom': '1px solid #ccc', 'paddingBottom': '10px'}),
        dash.dash_table.DataTable(
            id='agent-actions-table',
            columns=[
                {"name": "Hour", "id": "hour", "type": "numeric", "format": dash.dash_table.Format.Format(precision=2, scheme=dash.dash_table.Format.Scheme.fixed)},
                {"name": "Agent Action", "id": "action"},
                {"name": "LLM Insights (ENTSO-E Guidelines)", "id": "explanation"}
            ],
            data=sim.advisor.explanation_log if sim.advisor else [],
            style_table={'overflowX': 'auto', 'minWidth': '100%'},
            style_cell={
                'textAlign': 'left',
                'padding': '12px',
                'fontFamily': 'Arial, sans-serif',
                'whiteSpace': 'normal',
                'height': 'auto',
            },
            style_header={
                'backgroundColor': '#2C3E50',
                'color': 'white',
                'fontWeight': 'bold',
                'textAlign': 'left'
            },
            style_data_conditional=[
                {
                    'if': {'row_index': 'odd'},
                    'backgroundColor': '#f9f9f9'
                }
            ],
            page_size=10,
            sort_action="native",
            filter_action="native",
        )
    ], style={'width': '96%', 'margin': '0 auto', 'paddingBottom': '50px'})
], style={'fontFamily': 'Arial, sans-serif'})

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=8050)
