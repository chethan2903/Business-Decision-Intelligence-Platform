import pandas as pd
import numpy as np
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datasets.models import Dataset

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, classification_report
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, IsolationForest
from sklearn.cluster import KMeans
from xgboost import XGBRegressor, XGBClassifier
import json

@login_required
def list_models(request):
    datasets = Dataset.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    
    results = None
    selected_dataset_id = None
    
    if request.method == 'POST':
        dataset_id = request.POST.get('dataset_id')
        target_col = request.POST.get('target_col')
        task_type = request.POST.get('task_type')
        
        selected_dataset_id = int(dataset_id)
        
        dataset = get_object_or_404(Dataset, id=dataset_id, uploaded_by=request.user)
        try:
            if dataset.file.name.endswith('.csv'):
                df = pd.read_csv(dataset.file.path)
            else:
                df = pd.read_excel(dataset.file.path)
                
            # Fill missing values for basic processing
            df = df.dropna()
            
            # Identify X and y
            if task_type in ['regression', 'classification'] and not target_col:
                messages.error(request, "Target column is required for regression and classification tasks.")
                return render(request, 'ml_engine/list.html', {'datasets': datasets})
                
            if task_type in ['regression', 'classification']:
                y = df[target_col]
                X = df.drop(columns=[target_col])
                X = pd.get_dummies(X, drop_first=True) # encode cats
                
                X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
                
                if task_type == 'regression':
                    model = XGBRegressor(n_estimators=100, random_state=42)
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)
                    
                    mse = mean_squared_error(y_test, y_pred)
                    r2 = r2_score(y_test, y_pred)
                    
                    feat_imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False).head(10)
                    
                    results = {
                        'task': 'Regression (Sales Forecasting)',
                        'metrics': {'MSE': round(mse, 2), 'R2 Score': round(r2, 2)},
                        'feature_importance': {
                            'labels': feat_imp.index.tolist(),
                            'data': feat_imp.values.tolist()
                        }
                    }
                    
                elif task_type == 'classification':
                    # label encode y if it's categorical
                    from sklearn.preprocessing import LabelEncoder
                    le = LabelEncoder()
                    y_train_enc = le.fit_transform(y_train)
                    y_test_enc = le.transform(y_test)
                    
                    model = XGBClassifier(n_estimators=100, random_state=42, use_label_encoder=False, eval_metric='logloss')
                    model.fit(X_train, y_train_enc)
                    y_pred = model.predict(X_test)
                    
                    acc = accuracy_score(y_test_enc, y_pred)
                    
                    feat_imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False).head(10)
                    
                    results = {
                        'task': 'Classification (Churn Prediction)',
                        'metrics': {'Accuracy': f"{round(acc * 100, 2)}%"},
                        'feature_importance': {
                            'labels': feat_imp.index.tolist(),
                            'data': feat_imp.values.astype(float).tolist()
                        }
                    }
                    
            elif task_type == 'clustering':
                X = pd.get_dummies(df, drop_first=True)
                kmeans = KMeans(n_clusters=3, random_state=42)
                df['Cluster'] = kmeans.fit_predict(X)
                
                cluster_counts = df['Cluster'].value_counts()
                
                results = {
                    'task': 'Clustering (Customer Segmentation)',
                    'metrics': {'Num Clusters': 3, 'Inertia': round(kmeans.inertia_, 2)},
                    'feature_importance': {
                        'labels': [f"Cluster {i}" for i in cluster_counts.index],
                        'data': cluster_counts.values.tolist()
                    }
                }
                
            elif task_type == 'anomaly':
                X = pd.get_dummies(df, drop_first=True)
                iso = IsolationForest(contamination=0.05, random_state=42)
                preds = iso.fit_predict(X)
                
                anomalies = (preds == -1).sum()
                normal = (preds == 1).sum()
                
                results = {
                    'task': 'Anomaly Detection (Isolation Forest)',
                    'metrics': {'Anomalies Detected': anomalies, 'Normal Records': normal},
                    'feature_importance': {
                        'labels': ['Normal', 'Anomaly'],
                        'data': [int(normal), int(anomalies)]
                    }
                }
                
            messages.success(request, f"Model executed successfully!")
        except Exception as e:
            messages.error(request, f"Error running model: {e}")
            
    # For JS visualization
    if results and 'feature_importance' in results:
        results['feature_importance_json'] = json.dumps(results['feature_importance'])
            
    return render(request, 'ml_engine/list.html', {
        'datasets': datasets,
        'results': results,
        'selected_dataset_id': selected_dataset_id
    })

def get_columns(request, dataset_id):
    from django.http import JsonResponse
    dataset = get_object_or_404(Dataset, id=dataset_id, uploaded_by=request.user)
    try:
        if dataset.file.name.endswith('.csv'):
            df = pd.read_csv(dataset.file.path, nrows=1)
        else:
            df = pd.read_excel(dataset.file.path, nrows=1)
        return JsonResponse({'columns': list(df.columns)})
    except Exception:
        return JsonResponse({'columns': []})
