"""
PWP Module Configuration — Exercise C.
Demonstrates the openIMIS pattern for module-level configuration.
"""
from django.apps import AppConfig

MODULE_NAME = "pwp"

DEFAULT_CFG = {
    "gql_query_projects_perms": ["990001"],
    "gql_query_workers_perms": ["990002"],
    "gql_mutation_create_project_perms": ["990003"],
    "gql_mutation_update_project_perms": ["990004"],
    "gql_mutation_delete_project_perms": ["990005"],
}


class PwpConfig(AppConfig):
    name = MODULE_NAME
    default_auto_field = 'django.db.models.BigAutoField'
    verbose_name = 'Public Works Program'

    # Permission arrays — loaded from config at ready()
    gql_query_projects_perms = []
    gql_query_workers_perms = []
    gql_mutation_create_project_perms = []
    gql_mutation_update_project_perms = []
    gql_mutation_delete_project_perms = []

    def ready(self):
        # In real openIMIS: load from ModuleConfiguration table
        # For training: just use defaults
        for field, value in DEFAULT_CFG.items():
            setattr(PwpConfig, field, value)
