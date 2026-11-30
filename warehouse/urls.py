from django.urls import path

from warehouse.views import (
    LocationListView,
    PalletListView,
    LoadPalletView,
    UnloadPalletView,
)

urlpatterns = [
    path("locations/", LocationListView.as_view(), name="locations"),
    path("pallets/", PalletListView.as_view(), name="pallets"),
    path("pallets/load/", LoadPalletView.as_view(), name="load-pallet"),
    path(
        "pallets/<int:pallet_id>/unload/",
        UnloadPalletView.as_view(),
        name="unload-pallet",
    ),
]