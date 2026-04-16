from accounts.models import User

def roles_context(request):
    # Using User Model
    roles = User.ROLE_CHOICES
    return {
        "roles": roles
    }