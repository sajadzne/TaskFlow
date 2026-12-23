from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ("title", "description", "due_date")
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "placeholder": "Enter task title",
                    "maxlength": 200,
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Describe your task...",
                    "rows": 4,
                }
            ),
            "due_date": forms.DateInput(
                attrs={"type": "date"},
                format="%Y-%m-%d",
            ),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()

        if not title:
            raise forms.ValidationError("Task title is required.")

        return title
