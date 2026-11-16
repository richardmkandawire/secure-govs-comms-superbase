from django.contrib import admin
from .models import MessageReaction, StarredMessage

admin.site.register(MessageReaction)
admin.site.register(StarredMessage)
