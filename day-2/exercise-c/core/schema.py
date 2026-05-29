"""
Minimal OpenIMISMutation stub for training purposes.
In real openIMIS, this lives in the 'core' module's schema.py.
"""
import graphene


class OpenIMISMutation(graphene.Mutation):
    """
    Base mutation class that provides:
    - Automatic permission checking
    - MutationLog creation
    - Signal dispatching
    - Error handling
    """

    class Input:
        client_mutation_id = graphene.String()
        client_mutation_label = graphene.String()

    internal_id = graphene.String()
    client_mutation_id = graphene.String()

    @classmethod
    def async_mutate(cls, user, **data):
        """Override this in your mutation. Return None on success, or error list."""
        raise NotImplementedError("Subclasses must implement async_mutate")

    @classmethod
    def mutate(cls, root, info, **kwargs):
        """Framework entry point — handles auth, logging, then calls async_mutate."""
        user = info.context.user
        if not user or not user.is_authenticated:
            raise PermissionError("Authentication required")

        # Remove framework fields
        client_mutation_id = kwargs.pop('client_mutation_id', None)
        kwargs.pop('client_mutation_label', None)

        # Call the subclass implementation
        errors = cls.async_mutate(user, **kwargs)

        if errors:
            raise Exception(str(errors))

        # In real openIMIS: create MutationLog entry here
        print(f"[MutationLog] {cls.__name__} by {user.username} — OK")

        return cls(internal_id=client_mutation_id, client_mutation_id=client_mutation_id)


class OrderedDjangoFilterConnectionField:
    """Placeholder — in real openIMIS this provides pagination + filtering."""
    pass
