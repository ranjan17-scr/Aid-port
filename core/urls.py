from django.urls import path
from django.contrib.auth import views as av
from . import views as v
urlpatterns = [
 path("", v.seek, name="seek"),
 path("api/report/", v.api_report, name="api_report"),
 path("sw.js", v.service_worker, name="sw"),
 path("ndrf/", v.dashboard, name="dashboard"),
 path("ndrf/login/", av.LoginView.as_view(template_name="core/login.html"), name="login"),
 path("ndrf/logout/", av.LogoutView.as_view(next_page="/"), name="logout"),
 path("ndrf/signup/", v.signup, name="signup"),
 path("ndrf/duty/", v.toggle_duty, name="duty"),
 path("ndrf/zone/<int:q>/<int:r>/", v.zone, name="zone"),
 path("ndrf/people/<int:pk>/", v.set_people, name="set_people"),
 path("ndrf/resolve/<int:pk>/", v.resolve, name="resolve"),
]
