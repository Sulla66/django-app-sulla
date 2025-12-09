from django.http import HttpRequest, JsonResponse
from datetime import datetime, timedelta
from collections import defaultdict



def set_useragent_on_request_middleware(get_response):
    print("initial call")

    def middleware(request: HttpRequest):
        print("before get response")
        request.user_agent = request.META["HTTP_USER_AGENT"]
        response = get_response(request)
        print("after get response")
        return response

    return middleware


class CountRequestsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.requests_count = 0
        self.responses_count = 0
        self.exceptions_count = 0

    def __call__(self, request: HttpRequest):
        self.requests_count += 1
        print("requests count", self.requests_count)
        response = self.get_response(request)
        self.responses_count += 1
        print("responses count", self.responses_count)
        return response

    def process_exception(self, request: HttpRequest, exception: Exception):
        self.exceptions_count += 1
        print("got", self.exceptions_count, "exceptions so far")

class ThrottlingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.request_log = defaultdict(list)
        self.time_window = 60
        self.max_requests = 10

    def __call__(self, request):
        ip_address = self.get_client_ip(request)
        current_time = datetime.now()

        self.request_log[ip_address] = [
            time for time in self.request_log[ip_address]
            if
            current_time - time < timedelta(seconds=self.time_window)
        ]

        if len(self.request_log[ip_address]) >= self.max_requests:
            return JsonResponse(
                {
                    'error': 'Слишком много запросов',
                    'message': 'Пожалуйста, подождите немного перед следующим запросом',
                    'status_code': 429
                },
                status=429
            )

        self.request_log[ip_address].append(current_time)

        return self.get_response(request)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
