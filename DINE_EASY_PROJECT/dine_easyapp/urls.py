from  django.urls import path
from  dine_easyapp.views import *
from django.contrib.auth import views as auth_views

urlpatterns=[
    path('signup/',signup_view,name="signup"),
    path('homepage/',home_page,name='homepage'),
    path("login/",auth_views.LoginView.as_view(template_name="login.html"),name="login"),
    path("logout/",auth_views.LogoutView.as_view(),name="logout"),


    path('roombooking/',RoomBookingView,name='roombooking'),
    path('tablebooking/',TableBookingView,name='tablebooking'),
    path('orderbooking/',OrderBookingView,name='orderbooking'),

    path('order/',order,name='orderbooking'),
    path('order/<str:category>/',order_view, name='order_view'),
    path('add_to_cart/', add_to_cart, name='add_to_cart'),
    path('cart/', cart_view, name='cart_view'),
    path('cart_item_del/<int:id>',cart_item_del_view,name='cart_item_del_page'),

    path('feedback/', feedback_view, name='feedback'),
    path('feedback_list/',feedback_list,name='feedback_list'),

    path('history/', History, name='history'),
  
    path('view-order/', view_order, name='view_order'),


]  