import os
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from datasets.models import Dataset
import google.generativeai as genai

@login_required
def chat(request):
    datasets = Dataset.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    return render(request, 'ai_insights/chat.html', {'datasets': datasets})

@login_required
def api_chat(request):
    if request.method == 'POST':
        query = request.POST.get('query', '')
        dataset_id = request.POST.get('dataset_id')
        
        # Configure Gemini API if key is present
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            # Fallback mock logic if no API key is provided
            return JsonResponse({'reply': "I am the BDIP AI assistant. I'm currently running in offline mock mode because no `GEMINI_API_KEY` was found in the environment. Please add it to your `.env` file to enable real LLM analysis!"})

        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')
            
            context = "You are the BDIP (Business Decision Intelligence Platform) AI Assistant, an expert data scientist."
            
            if dataset_id:
                dataset = Dataset.objects.get(id=dataset_id, uploaded_by=request.user)
                context += f"\n\nThe user is currently looking at a dataset named '{dataset.name}'. "
                context += f"It has {dataset.rows} rows and {dataset.columns} columns. "
                
                try:
                    import pandas as pd
                    if dataset.file.name.endswith('.csv'):
                        df = pd.read_csv(dataset.file.path, nrows=5)
                    else:
                        df = pd.read_excel(dataset.file.path, nrows=5)
                    
                    columns_info = ", ".join(df.columns.tolist())
                    context += f"The columns in this dataset are: {columns_info}. "
                except Exception:
                    pass
                    
            prompt = f"{context}\n\nUser Question: {query}\n\nPlease provide a helpful, concise response."
            
            response = model.generate_content(prompt)
            return JsonResponse({'reply': response.text})
            
        except Exception as e:
            return JsonResponse({'reply': f"I encountered an error connecting to the LLM: {str(e)}"})
            
    return JsonResponse({'reply': 'Invalid request'}, status=400)
