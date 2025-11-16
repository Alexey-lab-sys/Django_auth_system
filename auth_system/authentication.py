from rest_framework import authentication
from rest_framework import exceptions
from .models import Token

class TokenAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header.startswith('Token '):
            return None
        
        token_key = auth_header[6:]  # Remove 'Token ' prefix
        
        try:
            token = Token.objects.get(key=token_key, is_active=True)
            if token.is_expired():
                token.is_active = False
                token.save()
                raise exceptions.AuthenticationFailed('Token expired')
            
            return (token.user, token)
        except Token.DoesNotExist:
            raise exceptions.AuthenticationFailed('Invalid token')