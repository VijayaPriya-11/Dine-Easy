from django.shortcuts import render,redirect

# Create your views here.
from django.contrib.auth import login,logout
from dine_easyapp.forms import *
from django.contrib import messages

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required

def signup_view(request):
    form=CustomUserForm()
    if request.method=='POST':
        form=CustomUserForm(request.POST)
        if form.is_valid():
            user=form.save()
            login(request,user)
            return redirect('homepage')
    return render(request,'signup.html',{'form':form})

def home_page(request):
    
    return render(request,'homepage.html')

def RoomBookingView(request):

    form=RoomBookingForm()
    if request.method=='POST':
        form=RoomBookingForm(request.POST, request.FILES)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.save()  # total_amount auto-calculated

            breakdown = booking.cost_breakdown()
            messages.success(request, 
                f"""
                ✅ Room Booking Successful! <br>
                Room Type: {breakdown['room_type']} <br>
                Rate per room/day: ₹{breakdown['rate_per_room']} <br>
                Rooms: {breakdown['num_rooms']} | Days: {breakdown['days']} <br>
                Adult Charge: ₹{breakdown['adult_charge']} <br>
                Child Charge: ₹{breakdown['child_charge']} <br>
                <b>Total Amount: ₹{breakdown['total']}</b>
                """
            )
    
        else:
            messages.error(request,message="Fill all Fields")
    return render(request,'roombooking.html',{'form':form})

def TableBookingView(request):
    form=TableBookingForm
    if request.method=='POST':
        form=TableBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.save()

            breakdown = booking.cost_breakdown()
            messages.success(request, f"""
                ✅ Table Booking Successful! <br>
                Table Type: {breakdown['table_type']} <br>
                Rate per hour: ₹{breakdown['base_rate']} <br>
                Duration: {breakdown['hours']} hours <br>
                Guests: {breakdown['guests']} <br>
                
                <b>Total Amount: ₹{breakdown['total']}</b>
            """)
        else:
            messages.error(request,'Fill all Fields')
    return render(request,'tablebooking.html',{'form':form})

def OrderBookingView(request):
    return render(request,'orderbooking.html')

from django.http import JsonResponse
def order(request):
    return render(request,'order.html')

def order_view(request, category):
    items = FoodItem.objects.filter(category=category)
    return render(request, 'order.html', {'items': items, 'category': category})





@login_required
def add_to_cart(request):
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        quantity = int(request.POST.get('quantity'))

        food_item = get_object_or_404(FoodItem, id=item_id)
        user = request.user

        # check if item already in cart
        cart_item = Cart.objects.get_or_create(food=food_item, user=user, quantity=quantity)
        messages.success(request,f"✅ {food_item.name} added to cart!")
        return redirect('order_view',category=food_item.category)

    return render(request,'order.html',{})
    


@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.food.price * item.quantity for item in cart_items)
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

def cart_item_del_view(request,id):
    del_item=Cart.objects.get(id=id)
    del_item.delete()
    return redirect('cart_view')


def feedback_view(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'feedback_thanks.html')
    else:
        form = FeedbackForm()
    return render(request, 'feedback.html', {'form': form})

def feedback_list(request):
    feedbacks = Feedback.objects.all().order_by('-date_submitted')
    return render(request, 'feedback_list.html', {'feedbacks': feedbacks})



@login_required
def History(request):
    room_bookings = RoomBooking.objects.filter(user=request.user)

    table_bookings = TableBooking.objects.filter(user=request.user)

    orders = Order.objects.filter(user=request.user)
    return render(request, 'history.html', {'room_booking':room_bookings,
                                            'order_booking':orders,
                                            'table_booking':table_bookings})


@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.food.price * item.quantity for item in cart_items)

    # If the user clicks "Confirm Order"
    if request.method == "POST":
        # Move cart items to order table
        for item in cart_items:
            Order.objects.create(
                user=request.user,
                food=item.food,
                quantity=item.quantity,
                total_price=item.food.price * item.quantity
            )
        # Clear the user's cart
        cart_items.delete()
        messages.success(request, "✅ Your order has been confirmed successfully!")
        # return redirect('view_order')  # redirect to view orders page

    return render(request, "cart.html", {"cart_items": cart_items, "total": total})



@login_required
def view_order(request):
    orders = Order.objects.filter(user=request.user).order_by('-ordered_at')
    return render(request, 'view_order.html', {'orders': orders})


