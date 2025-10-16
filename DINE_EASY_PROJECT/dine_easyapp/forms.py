from django.contrib.auth.forms import UserCreationForm
from dine_easyapp.models import *
from django import forms


class CustomUserForm(UserCreationForm):
    class Meta:
        model=CustomUser
        fields= ['username','email','password1','password2','mobile','address']
#---------------------------------------------------------

class RoomBookingForm(forms.ModelForm):
    class Meta:
        model =RoomBooking
        # fields = '__all__'
        exclude = ['user']
        
        widgets={
            'check_in': forms.DateTimeInput(attrs={'type':'datetime-local'}),
            'check_out': forms.DateTimeInput(attrs={'type':'datetime-local'}),
        }
class TableBookingForm(forms.ModelForm):
    class Meta:
        model=TableBooking
        fields='__all__'

        widgets={
            'booking_start': forms.DateTimeInput(attrs={'type':'datetime-local'}),
            'booking_end': forms.DateTimeInput(attrs={'type':'datetime-local'}),
        }

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['name', 'rating', 'comments']
        widgets = {
            'comments': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Write your feedback here...'}),
        }