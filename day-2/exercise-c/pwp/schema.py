"""
PWP Schema — Exercise C starting state.

This file has a PLAIN graphene.Mutation (CreateProject).
Your task: Convert it to OpenIMISMutation with a service layer.
"""
import graphene
from graphene_django import DjangoObjectType
from .models import Project, Worker, Attendance


class ProjectType(DjangoObjectType):
    class Meta:
        model = Project
        fields = '__all__'


class WorkerType(DjangoObjectType):
    class Meta:
        model = Worker
        fields = '__all__'


# ─── BEFORE: Plain graphene.Mutation ────────────────────────────────
class CreateProject(graphene.Mutation):
    """
    Exercise C: Convert this to OpenIMISMutation.
    
    Problems with this approach:
    - No authentication check
    - No permission check
    - No audit log
    - No validation
    - Other modules can't hook in
    """
    class Arguments:
        name = graphene.String(required=True)
        district = graphene.String(required=True)
        sector = graphene.String(required=True)
        start_date = graphene.Date(required=True)
        end_date = graphene.Date(required=True)
        daily_wage = graphene.Decimal(required=True)
        target_workers = graphene.Int(required=True)

    project = graphene.Field(ProjectType)

    @classmethod
    def mutate(cls, root, info, **kwargs):
        project = Project(**kwargs)
        project.save(username="unknown")  # No user tracking!
        return CreateProject(project=project)


class Query(graphene.ObjectType):
    projects = graphene.List(ProjectType)
    workers = graphene.List(WorkerType)

    def resolve_projects(self, info):
        return Project.objects.filter(is_deleted=False)

    def resolve_workers(self, info):
        return Worker.objects.filter(is_deleted=False)


class Mutation(graphene.ObjectType):
    create_project = CreateProject.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
