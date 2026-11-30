from django.urls import path

from dashboard.views import (
    DashboardSummaryView,
    OccupancyHistoryView,
)

urlpatterns = [
    path(
        "summary/",
        DashboardSummaryView.as_view(),
        name="dashboard-summary",
    ),
    path(
        "history/",
        OccupancyHistoryView.as_view(),
        name="occupancy-history",
    ),
]