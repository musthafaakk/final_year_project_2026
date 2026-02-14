from django.urls import path
from .import views
urlpatterns = [
path('',views.index,name="index"),
path('userlog',views.userlog,name="userlog"),
path('userreg',views.userreg,name="userreg"),
path('userhome',views.userhome,name="userhome"),
path('plist',views.plist,name="plist"),
path('recipee' ,views.recepie,name="recipee"),
path('pdetails<int:eid>',views.pdetails,name="pdetails"),
path('bdetails',views.bdetails,name="bdetails"),
path('profile1',views.profile1,name="profile1"),
path('cartviews',views.cartviews,name="cartviews"),
path('about',views.about,name="about"),
path('editprofile',views.editprofile,name="editprofile"),
path('deditprof<int:pid>',views.deditprof,name="deditprof"),
path('cartdel<int:kid>',views.cartdel,name="cartdel"),
path('bookingpay',views.bookingpay,name="bookingpay"),

# ***************************employee***********************
path('emplog',views.emplog,name="emplog"),
path('empreg',views.empreg,name="empreg"),
path('empadpage',views.empadpage,name="empadpage"),
path('emphome',views.emphome,name="emphome"),
path('empprofile',views.empprofile,name="empprofile"),
path('editprofile2',views.editprofile2,name="editprofile2"),
path('eeditprof<int:eeid>',views.eeditprof,name="eeditprof"),
path('update-availability/', views.update_availability, name='update_availability'),
path('ass_deliveryman<int:aid>',views.ass_deliveryman,name="ass_deliveryman"),

]