from django.contrib import admin
from .models import UserProfile,RelationshipRequest,Connection

admin.site.register(UserProfile)
admin.site.register(RelationshipRequest)
admin.site.register(Connection)