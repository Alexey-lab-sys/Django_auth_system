from django.utils.deprecation import MiddlewareMixin
from .models import Token

class TokenAuthMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Не перезаписываем пользователя если он уже аутентифицирован
        if hasattr(request, 'user') and request.user.is_authenticated:
            return
        
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if auth_header.startswith('Token '):
            token_key = auth_header[6:]
            try:
                token = Token.objects.get(key=token_key, is_active=True)
                if not token.is_expired():
                    request.user = token.user
                    request.token = token
                else:
                    token.is_active = False
                    token.save()
            except Token.DoesNotExist:
                pass