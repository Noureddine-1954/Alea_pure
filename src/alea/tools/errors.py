"""Tool errors: returned to the model with is_error set, never raised past the registry."""


class ToolError(ValueError):
    pass
