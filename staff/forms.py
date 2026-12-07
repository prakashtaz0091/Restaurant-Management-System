from django import forms
from core.models import MenuItem, Order

INPUT = "w-full rounded border border-gray-300 px-3 py-2 text-sm focus:border-gray-500 focus:outline-none"


class MenuItemForm(forms.ModelForm):
    class Meta:
        model = MenuItem
        fields = ["name", "price", "description", "image", "is_popular"]
        widgets = {
            "name": forms.TextInput(attrs={"class": INPUT, "placeholder": "e.g. Chicken momo"}),
            "price": forms.NumberInput(attrs={"class": INPUT, "step": "0.01", "min": "0"}),
            "description": forms.Textarea(attrs={"class": INPUT, "rows": 3}),
            # Hidden: the upload / camera buttons in the template drive this input
            "image": forms.FileInput(attrs={"class": "hidden", "accept": "image/*"}),
            "is_popular": forms.CheckboxInput(attrs={"class": "h-4 w-4 rounded border-gray-300"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # The model has null=True but not blank=True, so the form would require an image.
        self.fields["image"].required = False
        
        

class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["status"]
        widgets = {"status": forms.RadioSelect()}
 