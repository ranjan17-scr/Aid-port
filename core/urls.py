from django.urls import path
from django.contrib.auth import views as av
from . import views as v
urlpatterns = [
 path("", v.seek, name="seek"),
 path("rpf/", v.dashboard, name="dashboard"),
 path("rpf/login/", av.LoginView.as_view(template_name="core/login.html"), name="login"),
 path("rpf/logout/", av.LogoutView.as_view(next_page="/"), name="logout"),
 path("rpf/signup/", v.signup, name="signup"),
 path("rpf/duty/", v.toggle_duty, name="duty"),
 path("rpf/zone/<int:q>/<int:r>/", v.zone, name="zone"),
 path("rpf/people/<int:pk>/", v.set_people, name="set_people"),
 path("rpf/resolve/<int:pk>/", v.resolve, name="resolve"),
]
