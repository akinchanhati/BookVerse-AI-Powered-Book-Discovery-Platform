class NoCacheMiddleware:
    # It is called only once, when the web server starts
    def __init__(self, get_response):
        print("NoCacheMiddleware initialized")
        self.get_response = get_response

    # It is called on every request
    def __call__(self, request):
        print("NoCacheMiddleware called")
        # Let the request pass through to the view
        response = self.get_response(request)

        # Add cache-control headers after view response
        response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        response['Pragma'] = 'no-cache'         # Cache-Control for HTTP/1.0
        response['Expires'] = '0'

        return response