import os
import pandas as pd
import numpy as np
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datasets.models import Dataset
from sklearn.preprocessing import StandardScaler, LabelEncoder
from django.core.files.base import ContentFile
import io

@login_required
def list_processing(request):
    datasets = Dataset.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    dataset_id = request.GET.get('dataset_id')
    selected_dataset = None
    stats = {}
    results = None
    
    if dataset_id:
        selected_dataset = get_object_or_404(Dataset, id=dataset_id, uploaded_by=request.user)
        try:
            if selected_dataset.file.name.endswith('.csv'):
                df = pd.read_csv(selected_dataset.file.path)
            else:
                df = pd.read_excel(selected_dataset.file.path)
            
            stats = {
                'rows': len(df),
                'columns': len(df.columns),
                'missing_values': int(df.isnull().sum().sum()),
                'duplicates': int(df.duplicated().sum()),
                'columns_list': list(df.columns),
            }
            
            # Reconstruct before/after stats if this is a cleaned dataset
            if " (Cleaned)" in selected_dataset.name:
                orig_name = selected_dataset.name.replace(" (Cleaned)", "")
                orig_dataset = datasets.filter(name=orig_name).first()
                if orig_dataset:
                    if orig_dataset.file.name.endswith('.csv'):
                        df_orig = pd.read_csv(orig_dataset.file.path)
                    else:
                        df_orig = pd.read_excel(orig_dataset.file.path)
                        
                    results = {
                        'before': {
                            'rows': len(df_orig),
                            'missing_values': int(df_orig.isnull().sum().sum()),
                            'duplicates': int(df_orig.duplicated().sum()),
                        },
                        'after': {
                            'rows': len(df),
                            'missing_values': int(df.isnull().sum().sum()),
                            'duplicates': int(df.duplicated().sum()),
                        }
                    }
        except Exception as e:
            messages.error(request, f"Error loading dataset: {e}")
            
    return render(request, 'processing/list.html', {
        'datasets': datasets,
        'selected_dataset': selected_dataset,
        'stats': stats,
        'results': results
    })

@login_required
def auto_clean(request):
    if request.method == 'POST':
        dataset_id = request.POST.get('dataset_id')
        if not dataset_id:
            messages.error(request, "No dataset selected.")
            return redirect('processing:list')
        dataset = get_object_or_404(Dataset, id=dataset_id, uploaded_by=request.user)
        try:
            if dataset.file.name.endswith('.csv'):
                df = pd.read_csv(dataset.file.path)
            else:
                df = pd.read_excel(dataset.file.path)
                
            original_duplicates = int(df.duplicated().sum())
            original_missing = int(df.isnull().sum().sum())
                
            # Remove duplicates
            df.drop_duplicates(inplace=True)
            
            # Handle missing values & normalize/encode
            numeric_cols = df.select_dtypes(include=['number']).columns
            categorical_cols = df.select_dtypes(exclude=['number']).columns
            
            for col in numeric_cols:
                # Impute missing values with median
                df[col] = df[col].fillna(df[col].median())
                # Handle outliers (IQR)
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                df[col] = df[col].clip(lower=lower_bound, upper=upper_bound)
                
            for col in categorical_cols:
                # Impute missing with mode
                if not df[col].mode().empty:
                    df[col] = df[col].fillna(df[col].mode()[0])
                # Label encode
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                
            # Normalize numeric
            if len(numeric_cols) > 0:
                scaler = StandardScaler()
                df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
            
            # Save cleaned dataset as a new file
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            
            new_dataset = Dataset(
                name=f"{dataset.name} (Cleaned)",
                description=f"Auto-cleaned version of {dataset.name}",
                uploaded_by=request.user,
                rows=len(df),
                columns=len(df.columns)
            )
            
            # Save the file
            original_ext = dataset.file.name.split('.')[-1]
            new_file_name = f"cleaned_{dataset.id}.csv"
            new_dataset.file.save(new_file_name, ContentFile(csv_buffer.getvalue().encode('utf-8')))
            new_dataset.file_size_bytes = new_dataset.file.size
            new_dataset.save()
            
            messages.success(request, f"Dataset auto-cleaned successfully! Fixed {original_missing} missing values and removed {original_duplicates} duplicates. Data encoded and normalized.")
            return redirect(f'/processing/?dataset_id={new_dataset.id}')
            
        except Exception as e:
            messages.error(request, f"Error during cleaning: {e}")
            return redirect(f'/processing/?dataset_id={dataset.id}')
            
    return redirect('processing:list')
