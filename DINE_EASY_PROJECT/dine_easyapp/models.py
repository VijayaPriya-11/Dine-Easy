from django.db import models
from django.core.validators import RegexValidator,MinValueValidator,MaxValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.conf import settings

# Create your models here.
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    mobile=models.CharField(max_length=10, unique=True)
    address=models.TextField()
#----------------------------------------------
def validate_future_date(value):
    if value<timezone.now():
        raise ValidationError('Booking time must be in the future.')

class RoomBooking(models.Model):

    ROOM_RATES = {
        'ac': 2000,       # ₹2000 per room per day
        'nonac': 1500     # ₹1500 per room per day
    }
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(validators=[
        RegexValidator(regex='^[A-Za-z  ]', message="Enter only Alphabets and space")
    ])
    alter_mob_no=models.CharField(
        max_length=10,
        validators=[RegexValidator(
            regex=r'^[6-9]\d{9}$',
            message="Enter a valid 10-digit mobile number starting with 6,7,8, or 9")])
    idproof=models.FileField(
        upload_to="idproof/")

    check_in=models.DateTimeField()
    check_out=models.DateTimeField(validators=[validate_future_date])
    no_of_adults=models.PositiveIntegerField()
    no_of_children=models.PositiveIntegerField()
    no_of_rooms=models.PositiveIntegerField()
    ac_type=models.CharField(max_length=20,
                               choices=[('ac','A/C'),
                               ('nonac','Non A/C')])
    bed_preference=models.CharField(max_length=20,
                              choices=[('single','Single Bed'),
                                       ('doublebed','Double Bed'),
                                       ('twinbed','Twin Bed')])
    
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0.00)

    def calculate_total_amount(self):
        """Calculate room cost dynamically."""
        days = (self.check_out.date() - self.check_in.date()).days
        if days <= 0:
            days = 1  # Minimum 1 day charge

        base_rate = self.ROOM_RATES.get(self.ac_type, 1500)
        total = base_rate * self.no_of_rooms * days

        # Optional: Add small charge for adults/children
        total += (self.no_of_adults * 200 + self.no_of_children * 100) * days

        return total


    def cost_breakdown(self):
        days = (self.check_out.date() - self.check_in.date()).days or 1
        base_rate = self.ROOM_RATES.get(self.ac_type, 1500)
        adults_charge = self.no_of_adults * 200 * days
        children_charge = self.no_of_children * 100 * days
        room_cost = base_rate * self.no_of_rooms * days
        total = room_cost + adults_charge + children_charge

        return {
            "room_type": "A/C" if self.ac_type == 'ac' else "Non A/C",
            "rate_per_room": base_rate,
            "days": days,
            "no_of_rooms": self.no_of_rooms,
            "adult_charge": adults_charge,
            "child_charge": children_charge,
            "room_cost": room_cost,
            "total": total
        }

    def save(self, *args, **kwargs):
        self.total_amount = self.calculate_total_amount()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - ₹{self.total_amount}"

    
class TableBooking(models.Model):
    TABLE_RATES = {
        'indoor': 300,    # ₹300 per hour
        'outdoor': 400,   # ₹400 per hour
        'ac': 600,        # ₹600 per hour
        'non_ac': 500,    # ₹500 per hour
    }
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(validators=[
        RegexValidator(regex='^[A-Za-z  ]', message="Enter only Alphabets and space")
    ])
    alter_mob_no=models.CharField(
        max_length=10,
        validators=[RegexValidator(
            regex=r'^[6-9]\d{9}$',
            message="Enter a valid 10-digit mobile number starting with 6,7,8, or 9")])
    booking_start = models.DateTimeField(validators=[validate_future_date],blank=True, null=True)

    booking_end = models.DateTimeField(validators=[validate_future_date],blank=True, null=True)

    number_of_guests = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(20)],
        help_text="Maximum 20 guests per table"
    )

    table_type_choice=[
        ('indoor','Indoor'),
        ('outdoor', 'Outdoor'),
        ('ac', 'AC'),
        ('non_ac', 'Non-AC'),
    ]
    table_type=models.CharField(max_length=20,choices=table_type_choice, default='Indoor')

    total_amount = models.DecimalField(max_digits=10, decimal_places=2, editable=False, default=0.00)

    def calculate_total_amount(self):
        # Calculate number of hours booked
        hours = (self.booking_end - self.booking_start).total_seconds() / 3600
        if hours <= 0:
            hours = 1  # Minimum 1 hour charge

        base_rate = self.TABLE_RATES.get(self.table_type, 300)
        

        total = (base_rate * hours) 
        return total

    def cost_breakdown(self):
        hours = (self.booking_end - self.booking_start).total_seconds() / 3600
        if hours <= 0:
            hours = 1

        base_rate = self.TABLE_RATES.get(self.table_type, 300)
        
        total = (base_rate * hours) 

        return {
            "table_type": self.get_table_type_display(),
            "base_rate": base_rate,
            "hours": round(hours, 1),
            "guests": self.number_of_guests,
            "total": round(total, 2)
        }

    def save(self, *args, **kwargs):
        self.total_amount = self.calculate_total_amount()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - ₹{self.total_amount}"
    
#------------------------------------
class FoodItem(models.Model):
    CATEGORY_CHOICES = (
        ('Veg', 'Veg'),
        ('Non-Veg', 'Non-Veg'),
        ('Starters', 'Starters'),
        ('Beverages', 'Beverages'),
    )
    name = models.CharField(max_length=50)
    price = models.PositiveIntegerField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    image = models.ImageField(upload_to='food_images/')

    def __str__(self):
        return self.name


class Cart(models.Model):
    food=models.ForeignKey(FoodItem,on_delete=models.CASCADE)
    user=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    added_on=models.DateTimeField(auto_now_add=True)
    quantity=models.PositiveIntegerField()

    def __str__(self):
        return f'{self.user.username}- {self.food.name}({self.quantity})'


class Feedback(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    rating = models.IntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comments = models.TextField()
    date_submitted = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.name or 'Anonymous'} - {self.rating}⭐"
    
class Order(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    food = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.food.name}"
