from django.urls import path

from api.views import ChaosBatchTestView, ChaosTestView

urlpatterns = [
    path("test/", ChaosTestView.as_view(), name="chaos-test"),
    path("test/config/", ChaosBatchTestView.as_view(), name="chaos-test-config"),
]
