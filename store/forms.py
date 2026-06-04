from django import forms
from django.forms import inlineformset_factory, modelformset_factory
from .models import Order, Review, Product, ProductImage, ProductVideo, ProductSpecification


class OrderForm(forms.ModelForm):
    preferred_delivery_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False,
        label="Preferred Delivery Date"
    )

    class Meta:
        model  = Order
        fields = [
            'customer_name', 'customer_email', 'customer_phone',
            'address', 'city', 'state', 'country', 'postal_code',
            'latitude', 'longitude', 'location_label',
            'preferred_delivery_date', 'payment_method', 'notes',
        ]
        widgets = {
            'customer_name':  forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'customer_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'customer_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'address':        forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Street Address'}),
            'city':           forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'state':          forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State / Province'}),
            'country':        forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'}),
            'postal_code':    forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Postal Code'}),
            'latitude':       forms.HiddenInput(),
            'longitude':      forms.HiddenInput(),
            'location_label': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pin your location on map'}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'notes':          forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Special instructions…'}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model  = Review
        fields = ['author_name', 'rating', 'title', 'body', 'review_image', 'review_video']
        widgets = {
            'author_name':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your name'}),
            'rating':        forms.Select(attrs={'class': 'form-select'}),
            'title':         forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Review headline'}),
            'body':          forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Share your experience…'}),
            'review_image':  forms.FileInput(attrs={'class': 'form-control'}),
            'review_video':  forms.FileInput(attrs={'class': 'form-control'}),
        }


class ProductUploadForm(forms.ModelForm):
    class Meta:
        model  = Product
        fields = [
            'category', 'name', 'slug', 'brand', 'model_number',
            'description', 'price', 'discount_price', 'stock',
            'condition', 'is_featured', 'is_active',
        ]
        widgets = {
            'category':      forms.Select(attrs={'class': 'form-select'}),
            'name':          forms.TextInput(attrs={'class': 'form-control'}),
            'slug':          forms.TextInput(attrs={'class': 'form-control'}),
            'brand':         forms.TextInput(attrs={'class': 'form-control'}),
            'model_number':  forms.TextInput(attrs={'class': 'form-control'}),
            'description':   forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'price':         forms.NumberInput(attrs={'class': 'form-control'}),
            'discount_price':forms.NumberInput(attrs={'class': 'form-control'}),
            'stock':         forms.NumberInput(attrs={'class': 'form-control'}),
            'condition':     forms.Select(attrs={'class': 'form-select'}),
        }


class ProductImageForm(forms.ModelForm):
    class Meta:
        model  = ProductImage
        fields = ['image', 'alt_text', 'is_primary']
        widgets = {
            'image':    forms.FileInput(attrs={'class': 'form-control'}),
            'alt_text': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Alt text'}),
        }


class ProductVideoForm(forms.ModelForm):
    class Meta:
        model  = ProductVideo
        fields = ['video', 'title', 'description', 'thumbnail']
        widgets = {
            'video':       forms.FileInput(attrs={'class': 'form-control'}),
            'title':       forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Video title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'thumbnail':   forms.FileInput(attrs={'class': 'form-control'}),
        }


class ProductSpecForm(forms.ModelForm):
    class Meta:
        model  = ProductSpecification
        fields = ['key', 'value']
        widgets = {
            'key':   forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Storage'}),
            'value': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 256GB'}),
        }


ProductImageFormSet = modelformset_factory(
    ProductImage, form=ProductImageForm, extra=4, can_delete=True
)
ProductVideoFormSet = modelformset_factory(
    ProductVideo, form=ProductVideoForm, extra=2, can_delete=True
)
ProductSpecFormSet = modelformset_factory(
    ProductSpecification, form=ProductSpecForm, extra=6, can_delete=True
)