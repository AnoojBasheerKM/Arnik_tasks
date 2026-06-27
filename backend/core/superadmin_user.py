class SuperAdminUser:
    def __init__(self, username):
        self.username = username
        self.is_authenticated = True
        self.is_active = True
        self.is_superuser = True
        self.is_anonymous = False
