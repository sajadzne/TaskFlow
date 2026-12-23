from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.core.paginator import Paginator
from django.db.models import F
from django.db import models
from django.utils import timezone

from .forms import TaskForm
from .models import Task


@login_required
def task_list_view(request):
    all_tasks = Task.objects.filter(user=request.user)

    # Search
    search_query = request.GET.get("q", "").strip()

    if search_query:
        all_tasks = all_tasks.filter(
            models.Q(title__icontains=search_query)
            | models.Q(description__icontains=search_query)
        )

    # Status filter
    status = request.GET.get("status", "all")

    if status == "completed":
        all_tasks = all_tasks.filter(is_completed=True)
    elif status == "pending":
        all_tasks = all_tasks.filter(is_completed=False)
    else:
        status = "all"

    # Sorting
    sort_by = request.GET.get("sort", "newest")

    if sort_by == "oldest":
        all_tasks = all_tasks.order_by("created_at")
    elif sort_by == "due_soon":
        all_tasks = all_tasks.order_by(
            F("due_date").asc(nulls_last=True),
            "-created_at",
        )
    elif sort_by == "due_latest":
        all_tasks = all_tasks.order_by(
            F("due_date").desc(nulls_last=True),
            "-created_at",
        )
    else:
        sort_by = "newest"
        all_tasks = all_tasks.order_by("-created_at")

    # Statistics
    user_tasks = Task.objects.filter(user=request.user)

    today = timezone.localdate()

    overdue_count = user_tasks.filter(
        is_completed=False,
        due_date__lt=today,
    ).count()

    # Pagination
    paginator = Paginator(all_tasks, 8)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "tasks": page_obj,
        "page_obj": page_obj,
        "status": status,
        "search_query": search_query,
        "sort_by": sort_by,
        "total_count": user_tasks.count(),
        "completed_count": user_tasks.filter(is_completed=True).count(),
        "pending_count": user_tasks.filter(is_completed=False).count(),
        "today": today,
        "overdue_count": overdue_count,
    }

    return render(request, "tasks/task_list.html", context)


@login_required
def task_create_view(request):
    if request.method == "POST":
        form = TaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()

            messages.success(request, "Task created successfully.")
            return redirect("tasks:task_list")
    else:
        form = TaskForm()

    return render(
        request,
        "tasks/task_form.html",
        {"form": form},
    )


@login_required
def task_update_view(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()

            messages.success(request, "Task updated successfully.")
            return redirect("tasks:task_list")
    else:
        form = TaskForm(instance=task)

    return render(
        request,
        "tasks/task_form.html",
        {"form": form, "task": task},
    )


@login_required
def task_toggle_view(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.is_completed = not task.is_completed
    task.save(update_fields=["is_completed", "updated_at"])

    messages.success(request, "Task status updated.")
    return redirect("tasks:task_list")


@login_required
def task_delete_view(request, pk):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.delete()

    messages.success(request, "Task deleted successfully.")
    return redirect("tasks:task_list")
