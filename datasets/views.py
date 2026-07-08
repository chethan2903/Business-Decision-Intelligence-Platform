from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Dataset
from .forms import DatasetForm
import pandas as pd
import os

@login_required
def list_datasets(request):
    datasets = Dataset.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    return render(request, 'datasets/list.html', {'datasets': datasets})

@login_required
def upload_dataset(request):
    if request.method == 'POST':
        form = DatasetForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save(commit=False)
            dataset.uploaded_by = request.user
            dataset.file_size_bytes = request.FILES['file'].size
            dataset.save()
            
            # Extract metadata
            try:
                file_path = dataset.file.path
                if file_path.endswith('.csv'):
                    df = pd.read_csv(file_path)
                else:
                    df = pd.read_excel(file_path)
                
                dataset.rows = len(df)
                dataset.columns = len(df.columns)
                dataset.save()
                messages.success(request, 'Dataset uploaded successfully!')
                return redirect('datasets:list')
            except Exception as e:
                messages.warning(request, f'Dataset uploaded, but metadata extraction failed: {str(e)}')
                return redirect('datasets:list')
    else:
        form = DatasetForm()
    return render(request, 'datasets/upload.html', {'form': form})

@login_required
def delete_dataset(request, pk):
    dataset = get_object_or_404(Dataset, pk=pk, uploaded_by=request.user)
    if request.method == 'POST':
        if dataset.file:
            if os.path.isfile(dataset.file.path):
                os.remove(dataset.file.path)
        dataset.delete()
        messages.success(request, 'Dataset deleted successfully!')
        return redirect('datasets:list')
    return render(request, 'datasets/delete_confirm.html', {'dataset': dataset})
