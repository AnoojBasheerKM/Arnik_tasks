class TenantUser:
    """Lightweight user object backed by JWT claims and tenant DB lookup."""

    def __init__(self, user_id, email, role, company_id):
        self.id = user_id
        self.pk = user_id
        self.email = email
        self.role = role
        self.company_id = company_id
        self.is_authenticated = True
        self.is_active = True
        self.is_anonymous = False

    @property
    def is_owner(self):
        return self.role == 'owner'

    def __str__(self):
        return self.email
