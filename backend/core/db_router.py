from core.thread_local import get_current_db_alias

MAIN_DB_APPS = {'tenants', 'contenttypes', 'auth'}
TENANT_APPS = {'users_app', 'plans', 'subscriptions', 'billing'}


class TenantDBRouter:
    """Route ORM queries to the main or tenant database."""

    def db_for_read(self, model, **hints):
        return self._db_for_model(model)

    def db_for_write(self, model, **hints):
        return self._db_for_model(model)

    def allow_relation(self, obj1, obj2, **hints):
        db1 = self._db_for_model(obj1.__class__)
        db2 = self._db_for_model(obj2.__class__)
        if db1 and db2:
            return db1 == db2
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label in MAIN_DB_APPS:
            return db == 'default'
        if app_label in TENANT_APPS:
            return db != 'default'
        return app_label == 'default' and db == 'default'

    def _db_for_model(self, model):
        app_label = model._meta.app_label
        if app_label in MAIN_DB_APPS:
            return 'default'
        if app_label in TENANT_APPS:
            alias = get_current_db_alias()
            if alias and alias != 'default':
                return alias
        return None
