from django.urls import path
from .import views
urlpatterns = [
    path('deliverylog',views.deliverylog,name="deliverylog"),
    path('deliveryreg',views.deliveryreg,name="deliveryreg"),
    path('deliveryhome',views.deliveryhome,name="deliveryhome"),
    path('about',views.about,name="about"),
    path('profile2',views.profile2,name="profile2"), 
    path('editdprofile',views.editdprofile,name="editdprofile"),
    path('deditprof2/<int:dpid>',views.deditprof2,name="deditprof2"),
    path("toggle-availability/", views.toggle_availability, name="toggle_availability"),
]