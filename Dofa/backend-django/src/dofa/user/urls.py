from django.urls import path
from .views import UserProfileView,UsersListView,UserDetailView,RelationshipActionView,RelationshipRequestView,ConnectionListView

urlpatterns = [
    path('user-profile/', UserProfileView.as_view(), name='user-profile'),
    path("users-list/", UsersListView.as_view(), name="users-list"),
    path("user-detail/<int:pk>/", UserDetailView.as_view(), name="user-detail"), 
    path("relationships/", RelationshipRequestView.as_view(), name="relationships"),
    path("relationships/<int:pk>/action/", RelationshipActionView.as_view(), name="relationship-action"),
    path("connections/", ConnectionListView.as_view(), name="connections"),
]
