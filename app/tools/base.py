def register_tool(name, description):
    def decorator(func):
        from app.tools.registry import TOOLS
        TOOLS[name] = {
            "func": func,
            "description": description,
        }
        return func
    return decorator
