"""Extension hooks for narrowing Core AsyncJob visibility."""


_async_job_visibility_filters = {}


def register_async_job_visibility_filter(callback, dispatch_uid=None):
    """Register one idempotent AsyncJob queryset-narrowing callback.

    Callbacks receive the queryset already restricted by Core and the GraphQL
    ``info`` object. Their result is intersected with that queryset, so an
    extension cannot broaden Core's ownership or permission boundary.
    """
    uid = dispatch_uid or f"{callback.__module__}.{callback.__qualname__}"
    _async_job_visibility_filters[uid] = callback
    return uid


def unregister_async_job_visibility_filter(dispatch_uid):
    """Remove a registered callback. Primarily useful for isolated tests."""
    _async_job_visibility_filters.pop(dispatch_uid, None)


def apply_async_job_visibility_filters(queryset, info):
    """Apply registered filters without allowing them to widen visibility."""
    for callback in tuple(_async_job_visibility_filters.values()):
        filtered_queryset = callback(queryset, info)
        if filtered_queryset is queryset:
            continue
        if (
            filtered_queryset is None
            or getattr(filtered_queryset, "model", None) is not queryset.model
        ):
            raise TypeError(
                "AsyncJob visibility filters must return an AsyncJob queryset."
            )
        queryset = queryset.filter(pk__in=filtered_queryset.values("pk"))
    return queryset
