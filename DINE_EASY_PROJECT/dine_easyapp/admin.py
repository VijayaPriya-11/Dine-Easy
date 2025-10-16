from django.contrib import admin
from dine_easyapp.models import *

# Register your models here.
from django.contrib.auth.admin import UserAdmin


class CustomerUserAdmin(UserAdmin):
    model=CustomUser
    list_display=('username','email','mobile','address')
    add_fieldsets= UserAdmin.add_fieldsets+(('Extra Fields',{'fields':('mobile','address'),}),)

    fieldsets=UserAdmin.fieldsets+(('Extra Fields',{'fields':('mobile','address'),}),)

admin.site.register(CustomUser,CustomerUserAdmin)
admin.site.register(RoomBooking)
admin.site.register(TableBooking)
admin.site.register(FoodItem)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(Feedback)
