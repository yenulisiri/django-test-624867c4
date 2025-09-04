from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculationListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = CalculationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Calculation.objects.filter(user=self.request.user).order_by('-timestamp')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class CalculationRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = CalculationSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Calculation.objects.all()

    def get_queryset(self):
         return Calculation.objects.filter(user=self.request.user) # only allow access if it is the users calculation