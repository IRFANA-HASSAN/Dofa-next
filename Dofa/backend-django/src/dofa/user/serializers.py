from rest_framework import serializers
from .models import UserProfile,RelationshipRequest,Connection

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'username',
            'email',
            'name',
            'phone',
            'bio',
            'address',
            'profile_image'
        ]
        read_only_fields = ['id', 'username', 'email', 'name']


class UsersListSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'username',
            'email',
            'name',
            'phone',
            'bio',
            'address',
            'profile_image'
        ]


class RelationshipRequestSerializer(serializers.ModelSerializer):
    from_user_username = serializers.CharField(source="from_user.username", read_only=True)
    to_user_username = serializers.CharField(source="to_user.username", read_only=True)
    to_user_profile_id = serializers.SerializerMethodField()
    from_user_profile_id = serializers.SerializerMethodField()

    # Accept a UserProfile ID from frontend
    to_user = serializers.PrimaryKeyRelatedField(
        queryset=UserProfile.objects.all(),
        write_only=True
    )

    class Meta:
        model = RelationshipRequest
        fields = [
            "id",
            "from_user",
            "from_user_profile_id",
            "from_user_username",
            "to_user",
            "to_user_profile_id",
            "to_user_username",
            "relation_type",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "status", "created_at", "updated_at", "from_user"]

    def get_to_user_profile_id(self, obj):
        try:
            return obj.to_user.profile.id
        except UserProfile.DoesNotExist:
            return None

    def get_from_user_profile_id(self, obj):
        try:
            return obj.from_user.profile.id
        except UserProfile.DoesNotExist:
            return None

    def create(self, validated_data):
        profile = validated_data.pop("to_user")  # UserProfile instance
        validated_data["to_user"] = profile.user
        return super().create(validated_data)


class ConnectionSerializer(serializers.ModelSerializer):
    user1_username = serializers.CharField(source="user1.username", read_only=True)
    user2_username = serializers.CharField(source="user2.username", read_only=True)
    user1_profile_id = serializers.SerializerMethodField()
    user2_profile_id = serializers.SerializerMethodField()

    class Meta:
        model = Connection
        fields = [
            "id",
            "user1",
            "user1_username",
            "user1_profile_id",
            "user2",
            "user2_username",
            "user2_profile_id",
            "relation_type",
            "created_at",
        ]

    def get_user1_profile_id(self, obj):
        return getattr(obj.user1.profile, "id", None)

    def get_user2_profile_id(self, obj):
        return getattr(obj.user2.profile, "id", None)