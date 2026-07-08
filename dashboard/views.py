import pandas as pd
import numpy as np
import json
import io
import base64
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from datasets.models import Dataset
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

def decode_bdata(obj):
    if isinstance(obj, dict):
        if 'bdata' in obj and 'dtype' in obj:
            return np.frombuffer(base64.b64decode(obj['bdata']), dtype=obj['dtype']).tolist()
        return {k: decode_bdata(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [decode_bdata(x) for x in obj]
    return obj

@login_required
def index(request):
    datasets = Dataset.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    dataset_id = request.GET.get('dataset_id')
    selected_dataset = None
    
    kpis = {}
    chart_data = {'labels': [], 'data': [], 'title': 'No Data Available'}
    advanced_charts = {}
    
    if dataset_id:
        selected_dataset = datasets.filter(id=dataset_id).first()
    elif datasets.exists():
        selected_dataset = datasets.first()
        
    if selected_dataset:
        try:
            if selected_dataset.file.name.endswith('.csv'):
                df = pd.read_csv(selected_dataset.file.path)
            else:
                df = pd.read_excel(selected_dataset.file.path)
                
            kpis = {
                'total_rows': len(df),
                'total_columns': len(df.columns),
                'avg_main_metric': 'N/A'
            }
            
            numeric_cols = df.select_dtypes(include=['number']).columns
            cat_cols = df.select_dtypes(exclude=['number']).columns
            
            if len(numeric_cols) > 0:
                kpis['avg_main_metric'] = round(df[numeric_cols[0]].mean(), 2)
            
            if len(cat_cols) > 0 and len(numeric_cols) > 0:
                grouped = df.groupby(cat_cols[0])[numeric_cols[0]].sum().reset_index()
                grouped = grouped.sort_values(by=numeric_cols[0], ascending=False).head(10)
                
                chart_data = {
                    'labels': grouped[cat_cols[0]].astype(str).tolist(),
                    'data': grouped[numeric_cols[0]].tolist(),
                    'title': f'Sum of {numeric_cols[0]} by {cat_cols[0]}'
                }
            elif len(numeric_cols) > 0:
                hist, bins = pd.cut(df[numeric_cols[0]], bins=10, retbins=True)
                counts = df[numeric_cols[0]].value_counts(bins=10).sort_index()
                chart_data = {
                    'labels': [str(i) for i in counts.index],
                    'data': counts.tolist(),
                    'title': f'Distribution of {numeric_cols[0]}'
                }

            # Advanced Plotly Visualizations
            if len(numeric_cols) >= 2:
                # 1. Scatter Plot (first two numeric columns)
                fig_scatter = px.scatter(
                    df.head(1000), 
                    x=numeric_cols[0], 
                    y=numeric_cols[1],
                    title=f"{numeric_cols[1]} vs {numeric_cols[0]}",
                    color_discrete_sequence=['#0ea5e9'],
                    template="plotly_dark"
                )
                fig_scatter.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)'
                )
                advanced_charts['scatter'] = json.dumps(decode_bdata(fig_scatter.to_plotly_json()))
                
                # 2. Correlation Heatmap
                corr = df[numeric_cols].corr()
                fig_heat = go.Figure(data=go.Heatmap(
                    z=corr.values.tolist(),
                    x=corr.columns.tolist(),
                    y=corr.columns.tolist(),
                    colorscale=[[0, '#040814'], [0.5, '#0ea5e9'], [1, '#10b981']]
                ))
                fig_heat.update_layout(
                    title="Correlation Heatmap",
                    template="plotly_dark",
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)'
                )
                advanced_charts['heatmap'] = json.dumps(decode_bdata(fig_heat.to_plotly_json()))

        except Exception as e:
            print("Error generating dashboard:", e)

    return render(request, 'dashboard/index.html', {
        'datasets': datasets,
        'selected_dataset': selected_dataset,
        'kpis': kpis,
        'chart_data': json.dumps(chart_data),
        'advanced_charts': advanced_charts
    })

@login_required
def export_report(request, dataset_id, format_type):
    dataset = get_object_or_404(Dataset, id=dataset_id, uploaded_by=request.user)
    
    if dataset.file.name.endswith('.csv'):
        df = pd.read_csv(dataset.file.path)
    else:
        df = pd.read_excel(dataset.file.path)
        
    if format_type == 'excel':
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.head(1000).to_excel(writer, sheet_name='Data Sample', index=False)
            
            # Summary stats sheet
            summary = df.describe().reset_index()
            summary.to_excel(writer, sheet_name='Summary Statistics', index=False)
            
        output.seek(0)
        response = HttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="{dataset.name}_report.xlsx"'
        return response
        
    elif format_type == 'pdf':
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{dataset.name}_report.pdf"'
        
        p = canvas.Canvas(response, pagesize=letter)
        p.setFont("Helvetica-Bold", 16)
        p.drawString(100, 750, f"BDIP Data Report: {dataset.name}")
        
        p.setFont("Helvetica", 12)
        p.drawString(100, 710, f"Total Rows: {len(df)}")
        p.drawString(100, 690, f"Total Columns: {len(df.columns)}")
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            avg_metric = round(df[numeric_cols[0]].mean(), 2)
            p.drawString(100, 670, f"Average of {numeric_cols[0]}: {avg_metric}")
            
        p.drawString(100, 630, "Column Summary:")
        y = 610
        for col in df.columns[:10]:
            dtype = str(df[col].dtype)
            p.drawString(120, y, f"- {col} ({dtype})")
            y -= 20
            
        p.showPage()
        p.save()
        return response
        
    return HttpResponse("Invalid format", status=400)
