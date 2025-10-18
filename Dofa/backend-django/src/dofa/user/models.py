from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    
    # Optional profile fields
    username = models.CharField(max_length=150, blank=True, null=True)
    name = models.CharField(max_length=150, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to="profile_images/", blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.username:
            self.username = self.user.username
        if not self.name:
            self.name = self.user.first_name
        if not self.email:
            self.email = self.user.email
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username}'s profile"
    
class RelationshipRequest(models.Model):
    RELATIONSHIP_CHOICES = [
        ("father", "Father"),
        ("mother", "Mother"),
        ("brother", "Brother"),
        ("sister", "Sister"),
        ("spouse", "Spouse"),
        ("son", "Son"),
        ("daughter", "Daughter"),
    ]

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("declined", "Declined"),
    ]

    from_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_relationship_requests",
    )
    to_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_relationship_requests",
    )
    relation_type = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default="pending"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("from_user", "to_user", "relation_type")

    def __str__(self):
        return f"{self.from_user.username} → {self.relation_type} ({self.status}) → {self.to_user.username}"


class Connection(models.Model):
    RELATIONSHIP_CHOICES = [
        ("father", "Father"),
        ("mother", "Mother"),
        ("brother", "Brother"),
        ("sister", "Sister"),
        ("spouse", "Spouse"),
        ("son", "Son"),
        ("daughter", "Daughter"),
    ]

    user1 = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="connections_from"
    )
    user2 = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="connections_to"
    )
    relation_type = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user1", "user2", "relation_type")

    def __str__(self):
        return f"{self.user1.username} ↔ {self.relation_type} ↔ {self.user2.username}"
