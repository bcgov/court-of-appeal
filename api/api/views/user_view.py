import mimetypes

from django.http import (
    HttpResponseForbidden
)
from django.middleware.csrf import get_token
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from api.models.user import User
from core.auth import build_get_user_object, user_authorized_for_stats
from django.conf import settings

class UserView(APIView):
    def put(self, request):
        if (not isinstance(request.user, User)):
            return HttpResponseForbidden()
        location = request.data.get("location")
        represented = request.data.get("represented")
        if("location" in request.data):
            request.user.location = location
        if("represented" in request.data):        
            request.user.represented = represented 
        request.user.save()
        return Response(status=204)

    def get(self, request: Request):
        logged_in = isinstance(request.user, User)
        # if settings.PRIVATE_RELEASE=="true" and logged_in and not user_authorized_for_stats(request):
        #     info = build_get_user_object(False, request)
        # else:
        info = build_get_user_object(logged_in, request)

        info["location"] = logged_in and request.user.location
        info["efiling_allowed_mime_types"] = list(dict.fromkeys(
            mime_type for extension in settings.EFILING_ALLOWED_FILE_EXTENSIONS
            for mime_type in [mimetypes.guess_type("file." + extension)[0]]
            if mime_type and (mime_type == "application/pdf" or mime_type.startswith("image/"))
        ))
        info["stats"] = user_authorized_for_stats(request)        
        ret = Response(info)                
        ret.set_cookie("csrftoken", get_token(request))
        return ret
