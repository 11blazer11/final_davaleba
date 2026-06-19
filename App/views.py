from rest_framework.viewsets import ModelViewSet
from .models import Category, Tag, Product, Order, OrderItem
from django.contrib.auth import get_user_model
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .tasks import send_welcome_email, long_operation
from rest_framework.views import APIView
from rest_framework.renderers import TemplateHTMLRenderer
from rest_framework.response import Response
from django.core.cache import cache
from .serializers import (
    CategorySerializer,
    RegisterSerializer,
    TagSerializer,
    ProductSerializer,
    OrderSerializer,
    OrderItemSerializer
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        send_welcome_email.delay(user.email)

class LongOperationView(APIView):
    renderer_classes = [TemplateHTMLRenderer]
    template_name = "long_task.html"

    def get(self, request):
        return Response({})

    def post(self, request):
        long_operation.delay()
        return Response(
            {"message": "Task Started"},
            template_name="long_task.html"
        )
    

class CategoryViewSet(ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]

class TagViewSet(ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]


class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

    def list(self, request, *args, **kwargs):

        cache_key = f"products_list_{request.user.id if request.user.is_authenticated else 'anon'}"

        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(cached_data)

        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)

        cache.set(
            cache_key,
            serializer.data,
            timeout=60
        )

        return Response(serializer.data)


class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]


class OrderItemViewSet(ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [IsAuthenticated]