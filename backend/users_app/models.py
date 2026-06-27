from django.contrib.auth.hashers import make_password
from django.db import models


class CompanyUserManager(models.Manager):
    def create_user(self, email, password, role, company_id):
        user = self.model(
            email=email,
            password=make_password(password),
            role=role,
            company_id=company_id,
        )
        user.save(using=self._db)
        return user


class CompanyUser(models.Model):
    class Role(models.TextChoices):
        OWNER = 'owner', 'Owner'
        USER = 'user', 'User'

    email = models.EmailField()
    password = models.CharField(max_length=128)
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.USER)
    company_id = models.IntegerField()

    objects = CompanyUserManager()

    class Meta:
        db_table = 'company_users'
        constraints = [
            models.UniqueConstraint(
                fields=['email', 'company_id'],
                name='unique_email_per_company',
            ),
        ]

    def __str__(self):
        return self.email
