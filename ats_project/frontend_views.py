from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard_page(request):
    return render(request, 'dashboard.html')


@login_required
def jobs_page(request):
    return render(request, 'jobs.html')


@login_required
def candidates_page(request):
    job_id = request.GET.get('job', '')
    return render(request, 'candidates.html', {'job_id': job_id})


@login_required
def notifications_page(request):
    return render(request, 'notifications.html')
