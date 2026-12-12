from django import forms
from .models import Order

INPUT = "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"


class OrderCreateForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "email", "phone", "address", "payment_method"]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": INPUT}),
            "email": forms.EmailInput(attrs={"class": INPUT}),
            "phone": forms.TextInput(attrs={"class": INPUT}),
            "address": forms.Textarea(attrs={"rows": 3, "class": INPUT}),
            "payment_method": forms.RadioSelect(),
        }
