from django.db import models
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import UserProfile,RelationshipRequest,Connection
from .serializers import UserProfileSerializer,UsersListSerializer,RelationshipRequestSerializer,ConnectionSerializer

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """Retrieve the authenticated user's profile"""
        try:
            profile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "Profile not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        """Create or update the authenticated user's profile"""
        created = False  # 👈 We'll track if this is a new profile

        try:
            profile = UserProfile.objects.get(user=request.user)
            serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        except UserProfile.DoesNotExist:
            serializer = UserProfileSerializer(data=request.data)
            created = True  # 👈 Mark as new profile

        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UsersListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profiles = UserProfile.objects.exclude(user=request.user)
        serializer = UsersListSerializer(profiles, many=True)
        return Response(serializer.data, status=200)

class UserDetailView(RetrieveAPIView):
    """
    Retrieve details of another user by their ID.
    Example: GET /api/user-detail/3/
    """
    permission_classes = [IsAuthenticated]
    queryset = UserProfile.objects.all()
    serializer_class = UsersListSerializer
    lookup_field = 'pk'





class RelationshipRequestView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """List all relationship requests for the user (sent + received)."""
        sent_requests = RelationshipRequest.objects.filter(from_user=request.user)
        received_requests = RelationshipRequest.objects.filter(to_user=request.user)

        return Response({
            "sent": RelationshipRequestSerializer(sent_requests, many=True).data,
            "received": RelationshipRequestSerializer(received_requests, many=True).data,
        }, status=status.HTTP_200_OK)

    def post(self, request):
        """Send a relationship request."""
        serializer = RelationshipRequestSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(from_user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class RelationshipActionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        """Accept or decline a relationship request."""
        action = request.data.get("action")  # "accept" or "decline"
        try:
            rel_request = RelationshipRequest.objects.get(id=pk, to_user=request.user)
        except RelationshipRequest.DoesNotExist:
            return Response(
                {"error": "Request not found or unauthorized."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if action == "accept":
            rel_request.status = "accepted"
            rel_request.save()

            # ✅ Create a new connection if not already exists
            connection_exists = Connection.objects.filter(
                user1=rel_request.from_user,
                user2=rel_request.to_user,
                relation_type=rel_request.relation_type
            ).exists()

            if not connection_exists:
                Connection.objects.create(
                    user1=rel_request.from_user,
                    user2=rel_request.to_user,
                    relation_type=rel_request.relation_type
                )

            return Response({"message": "Relationship request accepted."}, status=200)

        elif action == "decline":
            rel_request.status = "declined"
            rel_request.save()
            return Response({"message": "Relationship request declined."}, status=200)

        else:
            return Response({"error": "Invalid action."}, status=400)






class ConnectionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # 🔹 1️⃣ Get direct connections of the user
        direct_conns = Connection.objects.filter(Q(user1=user) | Q(user2=user))

        # 🔹 2️⃣ Find all people directly connected to the user
        direct_users = set()
        for c in direct_conns:
            direct_users.add(c.user1)
            direct_users.add(c.user2)

        # 🔹 3️⃣ Find connections of those direct users (1-level deep)
        indirect_conns = Connection.objects.filter(
            Q(user1__in=direct_users) | Q(user2__in=direct_users)
        ).exclude(Q(user1=user) | Q(user2=user))

        # 🔹 4️⃣ Combine both (remove duplicates)
        all_conns = (direct_conns | indirect_conns).distinct()

        serializer = ConnectionSerializer(all_conns, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


# class ConnectionListView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         """List all accepted connections for the logged-in user."""
#         connections = Connection.objects.filter(
#             models.Q(user1=request.user) | models.Q(user2=request.user)
#         )

#         serializer = ConnectionSerializer(connections, many=True)
#         return Response(serializer.data, status=status.HTTP_200_OK)