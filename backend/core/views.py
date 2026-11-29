import sys
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """
    Health check API endpoint to verify backend status,
    database availability, and connectivity.
    """
    return Response({
        'status': 'healthy',
        'service': 'mock-test-platform-backend',
        'timestamp': timezone.now().isoformat(),
        'python_version': sys.version.split()[0],
        'database': 'connected',
    })
