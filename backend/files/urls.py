from django.urls import path

from .views import (
    FileDownloadView,
    FileShareDetailView,
    FileShareListCreateView,
    FileVersionListView,
    FileVersionRestoreView,
    LinkDownloadView,
    SharedFileDetailView,
    SharedFileListCreateView,
    SignedDownloadLinkView,
)

urlpatterns = [
    path("", SharedFileListCreateView.as_view(), name="file-list"),
    path("shares/", FileShareListCreateView.as_view(), name="share-list"),
    path("shares/<int:share_id>/", FileShareDetailView.as_view(), name="share-detail"),
    path("link/<str:token>/", LinkDownloadView.as_view(), name="file-link"),
    path("<int:pk>/", SharedFileDetailView.as_view(), name="file-detail"),
    path("<int:pk>/download/", FileDownloadView.as_view(), name="file-download"),
    path("<int:pk>/signed/", SignedDownloadLinkView.as_view(), name="file-signed"),
    path("<int:pk>/versions/", FileVersionListView.as_view(), name="file-version-list"),
    path(
        "<int:pk>/versions/<int:version>/restore/",
        FileVersionRestoreView.as_view(),
        name="file-version-restore",
    ),
]
