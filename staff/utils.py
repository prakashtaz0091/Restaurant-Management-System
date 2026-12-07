from core.models import Order


def _filters(request):
    """Return the cleaned (status, table) filters from the query string."""
    status = request.GET.get("status", "")
    if status not in [value for value, _ in Order.StatusChoice.choices]:
        status = ""
    table = request.GET.get("table", "")
    if not table.isdigit():
        table = ""
    return status, table