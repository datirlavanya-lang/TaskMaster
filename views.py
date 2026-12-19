from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from datetime import date
from .models import Task
from .forms import TaskForm


@login_required
def task_list(request):
    search_query = request.GET.get('search', '')
    filter_status = request.GET.get('filter', 'all')
    sort_by = request.GET.get('sort', 'created')
    
    user_tasks = Task.objects.filter(user=request.user)
    tasks = user_tasks
    
    # Search
    if search_query:
        tasks = tasks.filter(title__icontains=search_query)
    
    # Filter
    if filter_status == 'active':
        tasks = tasks.filter(completed=False)
    elif filter_status == 'completed':
        tasks = tasks.filter(completed=True)
    
    # Sort
    if sort_by == 'priority':
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        tasks = sorted(tasks, key=lambda t: priority_order.get(t.priority, 1))
    elif sort_by == 'due_date':
        tasks = tasks.order_by('due_date', 'completed', '-created_at')
    else:  # created
        tasks = tasks.order_by('completed', '-created_at')
    
    # Calculate stats
    total_tasks = user_tasks.count()
    completed_tasks = user_tasks.filter(completed=True).count()
    
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect("task_list")
    else:
        form = TaskForm()
    
    return render(request, "TaskMaster/to.html", {
        "tasks": tasks,
        "form": form,
        "search_query": search_query,
        "filter_status": filter_status,
        "sort_by": sort_by,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "today": date.today(),
    })


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect("task_list")
    else:
        form = TaskForm(instance=task)
    return render(request, "TaskMaster/to2.html", {"form": form, "task": task})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    if request.method == "POST":
        task.delete()
        return redirect("task_list")
    return render(request, "TaskMaster/task_confirm_delete.html", {"task": task})


@login_required
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.completed = not task.completed
    task.save()
    return redirect("task_list")
