"""
PWP Schema — Exercise C SOLUTION.

This shows CreateProject converted to OpenIMISMutation with service layer.
Compare with schema.py to see what changed.
"""
import graphene
from graphene_django import DjangoObjectType
from core.schema import OpenIMISMutation
from .models import Project, Worker


class ProjectType(DjangoObjectType):
    class Meta:
        model = Project
        fields = '__all__'


class WorkerType(DjangoObjectType):
    class Meta:
        model = Worker
        fields = '__all__'


# ─── AFTER: OpenIMISMutation ────────────────────────────────────────
class CreateProjectMutation(OpenIMISMutation):
    _mutation_module = "pwp"
    _mutation_class = "CreateProjectMutation"

    class Input(OpenIMISMutation.Input):
        name = graphene.String(required=True)
        district = graphene.String(required=True)
        sector = graphene.String(required=True)
        start_date = graphene.Date(required=True)
        end_date = graphene.Date(required=True)
        daily_wage = graphene.Decimal(required=True)
        target_workers = graphene.Int(required=True)

    @classmethod
    def async_mutate(cls, user, **data):
        from .apps import PwpConfig
        if not user.has_perms(PwpConfig.gql_mutation_create_project_perms):
            raise PermissionError("Unauthorized")
        from .services import ProjectService
        ProjectService(user=user).create_project(**data)
        return None


class Query(graphene.ObjectType):
    projects = graphene.List(ProjectType)
    workers = graphene.List(WorkerType)

    def resolve_projects(self, info):
        from .apps import PwpConfig
        if not info.context.user.has_perms(PwpConfig.gql_query_projects_perms):
            raise PermissionError("Unauthorized")
        return Project.objects.filter(is_deleted=False)

    def resolve_workers(self, info):
        return Worker.objects.filter(is_deleted=False)


class Mutation(graphene.ObjectType):
    create_project = CreateProjectMutation.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
