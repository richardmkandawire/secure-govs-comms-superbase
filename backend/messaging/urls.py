from django.urls import path

from .views import (
    AttachmentDownloadView,
    ConversationDetailView,
    ConversationListCreateView,
    MessageDeleteView,
    MessageEditView,
    MessageForwardView,
    MessageListCreateView,
    MessagePinView,
    MessageReactionView,
    MessageSearchView,
    MessageStarView,
    OfficialRecordListView,
)
from .notification_views import NotificationListView, NotificationMarkReadView

urlpatterns = [
    path("conversations/", ConversationListCreateView.as_view()),
    path("conversations/<int:pk>/", ConversationDetailView.as_view()),
    path("conversations/<int:pk>/messages/", MessageListCreateView.as_view()),
    path("messages/<int:message_id>/react/", MessageReactionView.as_view()),
    path("messages/<int:message_id>/edit/", MessageEditView.as_view()),
    path("messages/<int:message_id>/delete/", MessageDeleteView.as_view()),
    path("messages/<int:message_id>/forward/", MessageForwardView.as_view()),
    path("messages/<int:message_id>/star/", MessageStarView.as_view()),
    path("messages/<int:message_id>/pin/", MessagePinView.as_view()),
    path("attachments/<int:attachment_id>/", AttachmentDownloadView.as_view()),
    path("search/", MessageSearchView.as_view()),
    path("records/", OfficialRecordListView.as_view()),
    path("notifications/", NotificationListView.as_view()),
    path("notifications/read/", NotificationMarkReadView.as_view()),
]